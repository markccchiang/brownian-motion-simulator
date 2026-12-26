"""Barrier crossing with inertia: particles cross fastest at medium friction."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import (
    crossing_time, double_well_potential, energy_loss, inertial_crossing_factor, mean_and_error, spatial_factor, turnover_factor, write_csv,
)
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from simulation import inertial_double_well_step

A = 1.0  # position of the wells
BARRIER = 5.0  # in kT
FRICTIONS = (0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0)  # friction rate over the frequency in a well
PATHS = (0.01, 0.3, 3.0)
BARRIERS = (3.0, 5.0, 8.0, 12.0)
GROUPS = 10
RUNS = 2  # for each friction, with half of the particles each


def well_frequency(barrier, diffusion):
    """Return the angular frequency at the bottom of a well, for which this is the diffusion constant at a friction of 1."""
    return 8 * barrier * diffusion / A**2


def transition_state_rate(barrier, frequency):
    """Return the crossing rate if every particle that reaches the top going outwards crosses, and the well stays in equilibrium."""
    return frequency / (2 * np.pi) * np.exp(-barrier)


def time_step(friction, resolution, frequency):
    """Return a time step that is short against a swing in a well.

    It is also short against the damping: steps of dt make a free particle diffuse too fast by a share (friction dt)^2 / 12.
    """
    return resolution / frequency * min(1.0, 3 / friction)


def start(barrier, particles, frequency, rng):
    """Return positions and velocities in equilibrium, and the thermal speed."""
    x = np.linspace(-3 * A, 3 * A, 20001)
    chance = np.cumsum(np.exp(-double_well_potential(x, barrier, A)))
    thermal_speed = frequency * A / np.sqrt(8 * barrier)
    return np.interp(rng.random(particles), chance / chance[-1], x), rng.normal(scale=thermal_speed, size=particles), thermal_speed


def crossing_factor(barrier, friction, resolution, crossings, particles, diffusion, seed):
    """Return the crossing rate over that of transition-state theory, and its standard error.

    In equilibrium, the chance to be still in the same well tends to a half as exp(-2 k t), where k is the rate of crossing.
    This is measured between two times, after the first fast changes. Each particle crosses about this many times.
    """
    rng = np.random.default_rng(seed)
    frequency = well_frequency(barrier, diffusion)
    base = transition_state_rate(barrier, frequency)
    guess = base * turnover_factor(barrier, friction)
    dt = time_step(friction, resolution, frequency)
    settle = 5 * (friction + 1 / friction) / frequency  # the energy, or the position, forgets its start
    every = max(1, round(0.05 / guess / dt))
    first = int(np.ceil(settle / (every * dt)))
    last = first + 10
    frames = last + int(np.ceil(crossings / guess / (every * dt)))
    x, v, thermal_speed = start(barrier, particles, frequency, rng)
    side = np.empty((frames, particles), dtype=np.int8)
    for i in range(frames):
        side[i] = np.where(x > 0, 1, -1)
        for _ in range(every):
            x, v = inertial_double_well_step(x, v, barrier, A, friction * frequency, thermal_speed, dt, rng)
    same = np.array([[(side[lag:, group] * side[: frames - lag, group]).mean() for group in np.array_split(np.arange(particles), GROUPS)] for lag in (first, last)])
    rate, error = mean_and_error(np.log(same[0] / same[1]) / (2 * (last - first) * every * dt))
    return rate / base, error / base


def path(barrier, friction, resolution, duration, diffusion, seed):
    """Return times in swings (periods at the bottom of a well) and positions of one particle."""
    rng = np.random.default_rng(seed)
    frequency = well_frequency(barrier, diffusion)
    dt = time_step(friction, resolution, frequency)
    x, v, thermal_speed = start(barrier, 1, frequency, rng)
    saved = []
    for _ in range(round(duration * 2 * np.pi / (dt * frequency))):
        saved.append(x[0])
        x, v = inertial_double_well_step(x, v, barrier, A, friction * frequency, thermal_speed, dt, rng)
    return np.arange(len(saved)) * dt * frequency / (2 * np.pi), np.array(saved)


def main():
    parser = make_parser(__doc__, particles=4000)
    parser.add_argument("--resolution", type=positive(float), default=0.1, help="time step x angular frequency in a well; smaller at high friction")
    parser.add_argument("--crossings", type=positive(float), default=3.0, help="mean number of crossings of each particle")
    args = parser.parse_args()
    if args.resolution > 0.3:
        parser.error("--resolution must be at most 0.3")
    if args.particles < 50 * GROUPS * RUNS:
        parser.error(f"--particles must be at least {50 * GROUPS * RUNS}")

    seeds = np.random.SeedSequence(args.seed).spawn(RUNS * len(FRICTIONS) + len(PATHS))
    fine = np.geomspace(0.01, 10, 25)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        # High friction needs the most steps and starts first.
        jobs = {
            (g, k): pool.submit(crossing_factor, BARRIER, g, args.resolution, args.crossings, args.particles // RUNS, args.diffusion, seeds[RUNS * i + k])
            for i, g in reversed(list(enumerate(FRICTIONS))) for k in range(RUNS)
        }
        paths = [pool.submit(path, BARRIER, g, args.resolution, 2000, args.diffusion, seed) for g, seed in zip(PATHS, seeds[RUNS * len(FRICTIONS):])]
        exact = pool.map(inertial_crossing_factor, [BARRIER] * len(FRICTIONS), FRICTIONS)
        curves = {b: pool.map(inertial_crossing_factor, [b] * len(fine), fine) for b in BARRIERS}
        runs = np.array([[jobs[g, k].result() for k in range(RUNS)] for g in FRICTIONS])
        found = np.column_stack((runs[:, :, 0].mean(axis=1), np.sqrt((runs[:, :, 1] ** 2).sum(axis=1)) / RUNS))
        exact = np.array(list(exact))
        paths = [job.result() for job in paths]
        curves = {b: np.array(list(values)) for b, values in curves.items()}

    theory = np.array([turnover_factor(BARRIER, g) for g in FRICTIONS])
    frequency = well_frequency(BARRIER, args.diffusion)
    base = transition_state_rate(BARRIER, frequency)
    # Without inertia, the diffusion constant is thermal speed^2 / friction.
    overdamped = np.array([1 / crossing_time(BARRIER, A, frequency * A**2 / (8 * BARRIER * g)) for g in FRICTIONS]) / base
    print(f"Barrier {BARRIER:g} kT: crossing rate over that of transition-state theory, {base:.4g}")
    for g, (rate, error), e, t, o in zip(FRICTIONS, found, exact, theory, overdamped):
        print(f"  friction {g:5g}: {rate:.4f} +/- {error:.4f}  numerical solution {e:.4f}  Mel'nikov and Meshkov {t:.4f}  without inertia {o:.4f}")
    for b in BARRIERS:
        best = curves[b].argmax()
        print(f"  barrier {b:4g}: fastest near friction {fine[best]:.2f}, factor {curves[b][best]:.3f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {"D at friction 1": args.diffusion, "a": A, "units": "friction over the angular frequency in a well; rates over that of transition-state theory"}
    write_csv(
        args.output_dir / "kramers_turnover.csv",
        shared | {"particles": args.particles, "barrier": BARRIER, "resolution": args.resolution, "crossings": args.crossings, "seed": args.seed},
        {"friction": FRICTIONS, "rate": found[:, 0], "error": found[:, 1], "numerical_solution": exact, "melnikov_meshkov": theory, "without_inertia": overdamped},
    )
    write_csv(args.output_dir / "kramers_turnover_barriers.csv", shared, {"friction": fine} | {f"barrier_{b:g}": curves[b] for b in BARRIERS})

    fig, (a, b, c) = plt.subplots(1, 3, figsize=(16, 5), layout="constrained")
    a.plot(fine, curves[BARRIER], color=INK, label="Numerical solution")
    a.plot(fine, [turnover_factor(BARRIER, g) for g in fine], "--", color=ORANGE, linewidth=1.5, label="Mel'nikov and Meshkov")
    a.plot(fine, energy_loss(BARRIER, fine) / 2, ":", color=AQUA, linewidth=1.5, label="Low friction: energy supply")
    a.plot(fine, spatial_factor(fine), ":", color=MUTED, linewidth=1.5, label="High friction: Kramers")
    a.errorbar(FRICTIONS, *found.T, fmt="o", color=BLUE, label="Simulation")
    a.set_xscale("log")
    a.set_yscale("log")
    a.set_ylim(0.04, 1.6)
    a.set(xlabel="Friction / frequency in a well (log scale)", ylabel="Crossing rate / transition-state rate (log scale)", title=f"Barrier of {BARRIER:g} kT: fastest at medium friction")
    a.legend(fontsize=8)
    for i, (g, (t, x), color) in enumerate(zip(PATHS, paths, (AQUA, BLUE, MUTED))):
        b.plot(t, x - 4 * i, color=color, linewidth=0.4)
        b.text(0, 1.75 - 4 * i, f"Friction {g:g}", fontsize=9)
    b.set_ylim(None, 2.4)
    b.set_yticks([level - 4 * i for i in range(3) for level in (-1, 1)], ["-a", "a"] * 3)
    b.set(xlabel="Time in swings", ylabel="Position", title="One particle at low, medium and high friction")
    for height, color, marker in zip(BARRIERS, (BLUE, INK, ORANGE, AQUA), "oDs^"):
        c.plot(fine, [turnover_factor(height, g) for g in fine] / curves[height], marker + "-", color=color, linewidth=1.2, markersize=4, label=f"Barrier of {height:g} kT")
    c.axhline(1, color=MUTED, linewidth=1.2, linestyle="--")
    c.set_xscale("log")
    c.set(xlabel="Friction / frequency in a well (log scale)", ylabel="Formula / numerical solution", title="How good the formula of Mel'nikov and Meshkov is")
    c.legend(fontsize=8)
    save_figure(fig, args.output_dir / "kramers_turnover.png")


if __name__ == "__main__":
    main()
