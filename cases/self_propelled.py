"""Self-propelled (active Brownian) particles: free motion, and escape through the gate."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import active_diffusion, active_msd, escape_time, free_msd, mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.gate_width import HEIGHT, LENGTH
from simulation import GATE, WALL_X, step_dt, step_sigma, step_with_contacts, swim, turn_away, uniform_right

SPEEDS = (0.0, 0.01, 0.02, 0.04, 0.08)
TURNINGS = (0.1, 0.01)
ESCAPE_SIGMA = 0.025


def random_headings(particles, rng):
    return rng.uniform(0, 2 * np.pi, size=particles)


def run_free(particles, steps, dt, speed, turning, diffusion, seed, samples=40):
    """Return times and squared displacements, shape (time, particle), without walls."""
    rng = np.random.default_rng(seed)
    sigma = step_sigma(diffusion, dt)
    wanted = np.unique(np.geomspace(1, steps, samples).round().astype(int))
    keep = set(wanted.tolist())
    positions = np.zeros((particles, 2))
    heading = random_headings(particles, rng)
    squared = []
    for i in range(1, steps + 1):
        move, heading = swim(heading, speed, turning, dt, rng)
        positions = positions + move + rng.normal(scale=sigma, size=positions.shape)
        if i in keep:
            squared.append((positions**2).sum(axis=1))
    return dt * wanted, np.array(squared)


def escape_times(speed, turning, sigma, particles, diffusion, seed, bounce=False):
    """Return the time each swimmer takes to leave the right chamber through the gate.

    By default walls stop particles but don't turn them, so swimmers push against a
    wall until their heading has drifted away from it. With bounce, a swimmer that
    hits a wall is turned to head away from it, at the mirrored angle.
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    positions = uniform_right(particles, rng)
    heading = random_headings(particles, rng)
    times = []
    i = 0
    while len(positions):
        i += 1
        move, heading = swim(heading, speed, turning, dt, rng)
        positions, away = step_with_contacts(positions, sigma, rng, GATE, move)
        if bounce:
            heading = turn_away(heading, away)
        inside = positions[:, 0] >= WALL_X
        if not inside.all():
            times.extend([i * dt] * np.count_nonzero(~inside))
            positions, heading = positions[inside], heading[inside]
    return np.array(times)


def main():
    parser = make_parser(__doc__, particles=4000)
    parser.add_argument("--speed", type=positive(float), default=0.1, help="swimming speed in the free-motion part")
    parser.add_argument(
        "--turning", type=positive(float), default=0.01, help="rotational diffusion constant in the free-motion part"
    )
    parser.add_argument("--steps", type=positive(int), default=12000, help="number of time steps in the free-motion part")
    parser.add_argument("--dt", type=positive(float), default=0.25, help="time step in the free-motion part")
    args = parser.parse_args()
    n, diffusion = args.particles, args.diffusion
    escape_dt = step_dt(diffusion, ESCAPE_SIGMA)
    if args.turning * args.dt > 0.2:
        parser.error("--turning times --dt must be at most 0.2 to resolve the turning")
    if max(TURNINGS) * escape_dt > 0.2 or max(SPEEDS) * escape_dt > ESCAPE_SIGMA:
        parser.error("--diffusion is too small for the swimming speeds in the escape part")
    if n < 2:
        parser.error("--particles must be at least 2")

    # Each run has its own random stream, so results don't depend on scheduling.
    pairs = [(turning, speed) for turning in TURNINGS for speed in SPEEDS]
    *seeds, free_seed = np.random.SeedSequence(args.seed).spawn(len(pairs) + 1)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        # Slow swimmers take longest, so start them first.
        order = sorted(range(len(pairs)), key=lambda k: pairs[k][1])
        jobs = {
            k: pool.submit(escape_times, pairs[k][1], pairs[k][0], ESCAPE_SIGMA, n, diffusion, seeds[k]) for k in order
        }
        free_job = pool.submit(run_free, n, args.steps, args.dt, args.speed, args.turning, diffusion, free_seed)
        means, errors = np.array([mean_and_error(jobs[k].result()) for k in range(len(pairs))]).T
        t, squared = free_job.result()

    msd, msd_error = mean_and_error(squared, axis=1)
    msd_theory = active_msd(t, args.speed, args.turning, diffusion)
    print(f"Free motion: MSD at t = {t[-1]:g}: {msd[-1]:.4g} +/- {msd_error[-1]:.2g} (theory {msd_theory[-1]:.4g})")

    turnings, speeds = np.array(pairs).T
    width = GATE[1] - GATE[0]
    effective = escape_time(width, LENGTH, HEIGHT, active_diffusion(speeds, turnings, diffusion))
    print("turning  speed  run length  escape time        effective diffusion")
    for turning, speed, m, e, eff in zip(turnings, speeds, means, errors, effective):
        print(f"{turning:7g}  {speed:5g}  {speed / turning:10g}  {m:7.1f} +/- {e:5.1f}  {eff:7.1f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    parameters = {"particles": n, "D": diffusion, "seed": args.seed}
    write_csv(
        args.output_dir / "self_propelled_msd.csv",
        parameters | {"speed": args.speed, "turning": args.turning, "dt": args.dt, "steps": args.steps},
        {"t": t, "msd": msd, "msd_error": msd_error, "msd_theory": msd_theory},
    )
    write_csv(
        args.output_dir / "self_propelled_escape.csv",
        parameters | {"gate width": f"{width:g}", "sigma": ESCAPE_SIGMA, "dt": escape_dt},
        {
            "turning": turnings,
            "speed": speeds,
            "escape_time": means,
            "escape_time_error": errors,
            "effective_diffusion_theory": effective,
        },
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    left.plot(t, free_msd(t, diffusion), "--", color=ORANGE, label="No swimming, 4Dt")
    left.plot(
        t, free_msd(t, active_diffusion(args.speed, args.turning, diffusion)), ":", color=AQUA, label="Long times, 4D't"
    )
    left.plot(t, msd_theory, color=INK, label="Theory")
    left.errorbar(t[::2], msd[::2], msd_error[::2], fmt="o", color=BLUE, label="Simulation")
    left.set_xscale("log")
    left.set_yscale("log")
    left.set(
        xlabel="Time t (log scale)",
        ylabel="Mean squared displacement (log scale)",
        ylim=(msd_theory[0] / 2, msd_theory[-1] * 3),
        title="Free swimmers: diffusive, ballistic, diffusive",
    )
    left.legend()

    fine = np.linspace(0, SPEEDS[-1], 200)
    for turning, color, marker, line in zip(TURNINGS, (BLUE, ORANGE), "os", ("-", "--")):
        pick = turnings == turning
        theory = escape_time(width, LENGTH, HEIGHT, active_diffusion(fine, turning, diffusion))
        right.plot(fine, theory, line, color=color, label=f"Effective diffusion, turning {turning:g}")
        right.errorbar(
            speeds[pick], means[pick], errors[pick], fmt=marker, color=color, label=f"Simulation, turning {turning:g}"
        )
    right.set(xlabel="Swimming speed", ylabel="Mean escape time", ylim=(0, None), title=f"Escape through the gate (width {width:g})")
    right.legend()
    save_figure(fig, args.output_dir / "self_propelled.png")


if __name__ == "__main__":
    main()
