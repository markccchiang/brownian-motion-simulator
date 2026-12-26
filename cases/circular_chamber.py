"""Self-propelled particles in a circular chamber: published results, and a guiding arc."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import bouncing_escape_time, disk_escape_time, mean_and_error, slow_disk_escape_time, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.self_propelled import random_headings
from cases.turning_rate import fastest_turning
from simulation import disk_step, step_sigma, swim

# Lengths are in units of the chamber's radius, and the speed is 1.
SPEED = 1.0
FULL = 2 * np.pi
LENGTHS = (100.0, 30.0, 10.0, 4.0, 2.8, 2.0, 1.4, 1.0, 0.5, 0.2, 0.1)  # persistence length, speed / turning rate
GUIDES = (0.0, 0.1, 0.2, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, FULL)  # angle of the guiding arc
GUIDE_LENGTHS = (2.0, 10.0, 100.0)


def disk_escapes(guide, speed, turning, opening, dt, particles, diffusion, seed, spread=False, angle=None, circling=0.0):
    """Return each swimmer's escape time from a disk of radius 1.

    Swimmers push against the wall within an arc of angle guide centred on the
    opening, and bounce off the rest of it: 0 means bounce, and 2 pi push. With an
    angle, they leave the rest at that angle to the wall instead of the mirrored one.
    They start at the centre, or spread evenly over the disk, and turn steadily at the rate circling.
    """
    rng = np.random.default_rng(seed)
    sigma = step_sigma(diffusion, dt)
    positions = np.zeros((particles, 2))
    if spread:
        radius, angle = np.sqrt(rng.random(particles)), random_headings(particles, rng)
        positions = radius[:, None] * np.column_stack((np.cos(angle), np.sin(angle)))
    heading = random_headings(particles, rng)
    times = []
    i = 0
    while len(positions):
        i += 1
        move, heading = swim(heading, speed, turning, dt, rng, circling)
        positions, left, hit = disk_step(positions, sigma, rng, opening, move)
        if hit.any() and guide < 2 * np.pi:
            wall = np.arctan2(positions[hit, 1], positions[hit, 0])
            heading[hit] = bounce(heading[hit], wall, guide, angle)
        if left.any():
            times.extend([i * dt] * np.count_nonzero(left))
            positions, heading = positions[~left], heading[~left]
    return np.array(times)


def bounce(heading, wall, guide, angle=None):
    """Turn headings that point out of the disk, at wall angles outside the guiding arc.

    They are mirrored, or leave at the given angle from the wall, in radians.
    """
    turn = (np.abs(wall) > guide / 2) & (np.cos(heading - wall) > 0)
    if angle is None:
        return np.where(turn, np.pi + 2 * wall - heading, heading)
    # The direction along the wall is kept.
    return np.where(turn, wall + np.copysign(np.pi / 2 + angle, np.sin(heading - wall)), heading)


def step_time(length, dt):
    """Return the time step for a persistence length, reduced for fast turners."""
    return min(dt, 0.025 * length / SPEED)


def mean_escape(guide, length, opening, dt, particles, diffusion, seed):
    """Return the mean escape time from the centre, and its standard error."""
    return mean_and_error(
        disk_escapes(guide, SPEED, SPEED / length, opening, step_time(length, dt), particles, diffusion, seed)
    )


def main():
    parser = make_parser(__doc__, particles=2000)
    parser.set_defaults(diffusion=1e-4)
    parser.add_argument("--opening", type=positive(float), default=0.05, help="angle of the opening, in radians")
    parser.add_argument("--dt", type=positive(float), default=0.005, help="largest time step")
    args = parser.parse_args()
    if args.opening > 1 or args.dt > 0.02 or step_sigma(args.diffusion, args.dt) > 0.05:
        parser.error("--opening must be at most 1 and --dt at most 0.02, with small diffusive steps")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    # Each run has its own random stream, so results don't depend on scheduling.
    runs = list(dict.fromkeys(
        [(g, length) for g in (FULL, 0.0) for length in LENGTHS] + [(g, length) for length in GUIDE_LENGTHS for g in GUIDES]
    ))
    *seeds, fit_seed = np.random.SeedSequence(args.seed).spawn(len(runs) + 1)
    seeds = dict(zip(runs, seeds))
    # Start the runs with the most steps first.
    order = sorted(runs, key=lambda run: (step_time(run[1], args.dt), run[0] not in (0.0, FULL), -run[1]))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = {k: pool.submit(mean_escape, *k, args.opening, args.dt, args.particles, args.diffusion, seeds[k]) for k in order}
        found = {k: job.result() for k, job in jobs.items()}

    lengths = np.array(LENGTHS)
    push, bounced = (np.array([found[g, length] for length in LENGTHS]) for g in (FULL, 0.0))
    published = slow_disk_escape_time(args.opening, SPEED, SPEED / lengths, lag=False)
    lagging = slow_disk_escape_time(args.opening, SPEED, SPEED / lengths)
    spreading = disk_escape_time(args.opening, args.diffusion + SPEED * lengths / 2, "centre")
    chance = bouncing_escape_time(args.opening, np.pi, SPEED)

    print("Mean escape time from the centre")
    print("persistence length  push             slow turners: published, with lag  fast turners  bounce")
    for length, p, slow, lag, fast, b in zip(LENGTHS, push, published, lagging, spreading, bounced):
        print(f"{length:18g}  {p[0]:6.1f} +/- {p[1]:4.1f}  {slow:23.1f}  {lag:8.1f}  {fast:12.1f}  {b[0]:6.1f} +/- {b[1]:4.1f}")
    print(f"Bounce, estimate without turning or diffusion: {chance:.1f}")
    best = fastest_turning(SPEED / lengths, *push.T, np.random.default_rng(fit_seed))
    if best is None:
        print("Push: no clear best persistence length")
    else:
        middle, high, low = SPEED / best
        print(f"Push: escape is fastest at persistence length {middle:.2f} ({low:.2f} to {high:.2f}); published estimate 2")
    print("Mean escape time against the angle of the guiding arc")
    print("  arc  " + "  ".join(f"{f'length {length:g}':>15}" for length in GUIDE_LENGTHS))
    for g in GUIDES:
        print(f"{g:5.2f}  " + "  ".join("{:6.1f} +/- {:4.1f}".format(*found[g, length]) for length in GUIDE_LENGTHS))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = np.array([(g, length, step_time(length, args.dt), *found[g, length]) for g, length in runs])
    write_csv(
        args.output_dir / "circular_chamber.csv",
        {
            "particles": args.particles, "D": args.diffusion, "speed": SPEED, "radius": 1, "opening": args.opening, "seed": args.seed,
            "guide": "angle of the arc around the opening where walls do not turn swimmers: 0 = bounce, 2 pi = push",
        },
        dict(zip(("guide", "persistence_length", "dt", "escape_time", "escape_time_error"), rows.T)),
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
    s = np.geomspace(3, LENGTHS[0], 100)
    left.plot(s, slow_disk_escape_time(args.opening, SPEED, SPEED / s, lag=False), ":", color=MUTED, label="Slow turners, published")
    left.plot(s, slow_disk_escape_time(args.opening, SPEED, SPEED / s), color=INK, linewidth=1.2, label="Slow turners, with lag")
    left.errorbar(lengths, *push.T, fmt="o", color=BLUE, label="Push")
    left.errorbar(lengths, *bounced.T, fmt="s", color=ORANGE, label="Bounce")
    left.axhline(chance, color=ORANGE, linewidth=1, linestyle="--", label="Bounce, estimate")
    left.axvline(2, color=MUTED, linewidth=1, linestyle="--")
    left.annotate("Diameter", (2, 0.95), xycoords=("data", "axes fraction"), xytext=(4, 0), textcoords="offset points", color=MUTED)
    left.set_xscale("log")
    left.set(xlabel="Persistence length / radius (log scale)", title="One rule for the whole wall")
    for length, color, marker in zip(GUIDE_LENGTHS, (BLUE, AQUA, INK), "o^D"):
        times = np.array([found[g, length] for g in GUIDES])
        right.errorbar(GUIDES, *times.T, fmt=marker + "-", color=color, linewidth=1.2, label=f"{length:g}")
    right.set_xticks((0, np.pi / 2, np.pi, 3 * np.pi / 2, FULL), ("0\nbounce", "90", "180", "270", "360\npush"))
    right.set(xlabel="Angle of the guiding arc (degrees)", title="Push near the opening, bounce elsewhere")
    right.legend(title="Persistence length / radius")
    for ax in (left, right):
        ax.set_yscale("log")
        ax.set_yticks((10, 20, 50, 100, 200, 400), ("10", "20", "50", "100", "200", "400"))
        ax.yaxis.minorticks_off()
        ax.set_ylabel("Mean escape time x speed / radius (log scale)")
    left.legend(fontsize=8, loc="lower right")
    save_figure(fig, args.output_dir / "circular_chamber.png")


if __name__ == "__main__":
    main()
