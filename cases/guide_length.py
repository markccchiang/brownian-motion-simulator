"""Self-propelled particles: how long the guiding wall has to be, alone and in a crowd, and ridges that help."""

import os
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

from analysis import mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.crowded_swimmers import BLOCKS, GUIDED, RADIUS, SPEED, crowded_escapes
from cases.guided_checks import WIDTH
from simulation import WALL_X, X_MAX, Y_MAX, Y_MIN

RUN_LENGTH = 100.0
WALL = Y_MAX - Y_MIN
LENGTHS = (0.4, 0.8, 1.2, 2.0, 3.0, WALL)  # of the part of the exit wall that holds swimmers
RIDGES = (0.6, 0.8, 1.2, 2.0, 3.0)  # distance between the two ridges
COVERAGES = (0.0, 0.2, 0.5)
# Pairs of the length of the guiding wall and the distance between the ridges.
SETS = {
    "short": [(g, np.inf) for g in LENGTHS],
    "short with ridges": [(g, g) for g in LENGTHS[1:-1]],
    "full with ridges": [(WALL, r) for r in RIDGES],
}


def guided_time(guide, ridge, coverage, distance, sigma, swimmers, diffusion, seed):
    """Return speed times the mean escape time of guided swimmers, and its standard error.

    Without a crowd, each swimmer has a chamber of its own.
    """
    number = swimmers if coverage else 4 * swimmers
    _, rate, _, _ = crowded_escapes(GUIDED, coverage, RADIUS, RUN_LENGTH, distance, sigma * RADIUS, number, diffusion, seed, guide=guide, ridge=ridge)
    rate, error = mean_and_error([block.mean() for block in np.array_split(rate, BLOCKS)])
    return SPEED / rate, SPEED / rate * error / rate


def main():
    parser = make_parser(__doc__, particles=150)
    parser.add_argument("--sigma", type=positive(float), default=0.175, help="standard deviation of a diffusive step / radius of the swimmers")
    parser.add_argument("--distance", type=positive(float), default=100.0, help="distance that each swimmer swims in a run")
    args = parser.parse_args()
    if args.sigma > 0.35:
        parser.error("--sigma must be at most 0.35")
    if args.particles < 100 or args.distance < 20:
        parser.error("--particles must be at least 100 and --distance at least 20")

    work = partial(guided_time, distance=args.distance, sigma=args.sigma, swimmers=args.particles, diffusion=args.diffusion)
    walls = [wall for group in SETS.values() for wall in group]
    # Crowds take longest and start first.
    runs = [(*wall, c) for c in reversed(COVERAGES) for wall in walls]
    seeds = np.random.SeedSequence(args.seed).spawn(len(runs) + 1)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = {run: pool.submit(work, *run, seed=seed) for run, seed in zip(runs, seeds)}
        times = {run: job.result() for run, job in jobs.items()}
    picture = crowded_escapes(GUIDED, 0.2, RADIUS, RUN_LENGTH, 40.0, args.sigma * RADIUS, 1, args.diffusion, seeds[-1], ridge=1.2)[3]

    print("Speed x mean escape time, at coverages of " + ", ".join(f"{c:g}" for c in COVERAGES))
    for name, group in SETS.items():
        for wall in group:
            size = wall[1] if name == "full with ridges" else wall[0]
            print(f"  {name:18} {size:4g}" + "".join(f"  {times[*wall, c][0]:6.1f} +/- {times[*wall, c][1]:.1f}" for c in COVERAGES))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(
        args.output_dir / "guide_length.csv",
        {
            "swimmers (at least)": args.particles, "D": args.diffusion, "speed": SPEED, "radius": RADIUS, "run length": RUN_LENGTH,
            "sigma / radius": args.sigma, "distance swum": args.distance, "seed": args.seed, "exit width": WIDTH,
            "guide": f"length of the exit wall that holds swimmers, of {WALL:g} in all", "ridge": "distance between the ridges, inf = none",
        },
        dict(zip(("guide", "ridge", "coverage", "speed_x_escape_time", "error"), np.array([(*run, *times[run]) for run in sorted(runs)]).T)),
    )

    fig, (a, b, c) = plt.subplots(1, 3, figsize=(16, 5), layout="constrained", width_ratios=(1, 1, 0.7))
    for coverage, color, marker in zip(COVERAGES, (BLUE, AQUA, ORANGE), "o^s"):
        label = f"{coverage:.0%} covered" if coverage else "Alone"
        a.errorbar(LENGTHS, *np.array([times[g, np.inf, coverage] for g in LENGTHS]).T, fmt=marker + "-", color=color, linewidth=1.2, label=label)
        ends = [g for g, _ in SETS["short with ridges"]]
        a.errorbar(ends, *np.array([times[g, g, coverage] for g in ends]).T, fmt=marker + "--", color=color, markerfacecolor="white", linewidth=1.2)
        b.errorbar(RIDGES, *np.array([times[WALL, r, coverage] for r in RIDGES]).T, fmt=marker + "-", color=color, linewidth=1.2, label=label)
        b.axhline(times[WALL, np.inf, coverage][0], color=color, linewidth=1, linestyle=":")
    a.plot([], [], "--", color=INK, linewidth=1.2, label="With ridges at the ends")
    a.set_yscale("log")
    a.set_yticks((5, 10, 20, 50, 100), ("5", "10", "20", "50", "100"))
    a.yaxis.minorticks_off()
    a.set(xlabel="Length of the guiding wall (the exit wall is 4 long)", ylabel="Speed x mean escape time (log scale)", title="A shorter guiding wall is slower")
    a.legend()
    b.plot([], [], ":", color=INK, linewidth=1, label="Without ridges")
    b.set_ylim(0, None)
    b.set(xlabel="Distance between the ridges", ylabel="Speed x mean escape time", title="Full guiding wall with one-way ridges")
    b.legend(ncols=2, loc="lower right")
    for centre in picture:
        c.add_patch(plt.Circle(centre, RADIUS, facecolor=AQUA, edgecolor="white", linewidth=0.5))
    c.plot([WALL_X, X_MAX, X_MAX, WALL_X], [Y_MIN, Y_MIN, Y_MAX, Y_MAX], color=MUTED)
    c.plot([WALL_X, WALL_X, np.nan, WALL_X, WALL_X], [Y_MIN, -WIDTH / 2, np.nan, WIDTH / 2, Y_MAX], color=INK)
    for y in (-0.6, 0.6):
        c.plot([WALL_X, WALL_X + 2 * RADIUS], [y, y], color=ORANGE, linewidth=3)
    c.set_aspect("equal")
    c.set_axis_off()
    c.set_title("Ridges 1.2 apart, 20% covered")
    save_figure(fig, args.output_dir / "guide_length.png")


if __name__ == "__main__":
    main()
