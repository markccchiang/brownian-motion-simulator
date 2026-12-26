"""Self-propelled particles: where guided swimmers lose time in a crowd, and which abilities would help."""

import os
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

from analysis import mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.crowded_swimmers import GUIDED, RADIUS, SETTLE, SPEED, crowded_escapes
from cases.guided_checks import WIDTH
from simulation import WALL_X, X_MAX, step_dt

RUN_LENGTH = 100.0
COVERAGES = (0.0, 0.1, 0.2, 0.35, 0.5)
# Whether swimmers know the way to the exit wall, and slide along it only towards the exit.
SKILLS = {
    "Guided": (False, False),
    "Slides the right way": (False, True),
    "Knows the way to the wall": (True, False),
    "Both": (True, True),
}
AIMED = "Heading straight for the exit"
PARTS = ("moving, before the wall", "blocked, before the wall", "away from the wall again", "along the wall", "at the exit")
AT_EXIT = 0.4  # distance from the middle of the exit
BINS = np.linspace(0, X_MAX - WALL_X, 7)
REPEATS = 4


class Watch:
    """Record where swimmers spend their time, and give them skills by turning their headings.

    A swimmer has reached the exit wall once its centre is within one diameter of it.
    """

    def __init__(self, skip, dt, knows_way=False, right_way=False):
        self.skip, self.dt, self.knows_way, self.right_way = skip, dt, knows_way, right_way
        self.calls, self.total = 0, 0
        self.reached = None
        self.parts, self.blocked = np.zeros(len(PARTS)), np.zeros(len(BINS) - 1)

    def __call__(self, before, positions, heading, left):
        if self.reached is None:
            self.reached = np.zeros(len(positions), dtype=bool)
        x, y = positions[:, 0] - WALL_X, positions[:, 1]
        at_wall = x < 2 * RADIUS
        self.reached |= at_wall
        self.calls += 1
        if self.calls > self.skip:
            at_exit = np.hypot(x, y) < AT_EXIT
            early = ~self.reached & ~at_exit
            # A free swimmer advances by speed x dt along its heading. The rest of the time it is blocked.
            step = (positions - before)[early]
            advance = (step[:, 0] * np.cos(heading[early]) + step[:, 1] * np.sin(heading[early])) / (SPEED * self.dt)
            self.parts += (
                advance.sum(), (1 - advance).sum(), np.count_nonzero(self.reached & ~at_wall & ~at_exit),
                np.count_nonzero(at_wall & ~at_exit), np.count_nonzero(at_exit),
            )
            self.blocked += np.histogram(x[early], BINS, weights=1 - advance)[0]
            self.total += len(positions)
        if self.right_way:
            away = at_wall & (np.sin(heading) * y > 0)
            heading[away] *= -1
        if self.knows_way:
            heading[~self.reached] = np.pi
        self.reached[left] = False


def split_time(skill, coverage, distance, sigma, swimmers, diffusion, seed):
    """Return speed times the mean escape time, its parts, and the time blocked before the wall by distance from it.

    The mean time spent somewhere is the share of swimmers there times the mean escape time.
    """
    dt = step_dt(diffusion, sigma * RADIUS)
    watch = Watch(int(SETTLE * round(distance / (SPEED * dt))), dt, *SKILLS.get(skill, ()))
    number = swimmers if coverage else 4 * swimmers
    _, rate, _, _ = crowded_escapes(
        GUIDED, coverage, RADIUS, RUN_LENGTH, distance, sigma * RADIUS, number, diffusion, seed, aimed=skill == AIMED, watch=watch,
    )
    time = SPEED / rate.mean()
    return np.array([time, *time * watch.parts / watch.total, *time * watch.blocked / watch.total])


def main():
    parser = make_parser(__doc__, particles=150)
    parser.add_argument("--sigma", type=positive(float), default=0.175, help="standard deviation of a diffusive step / radius of the swimmers")
    parser.add_argument("--distance", type=positive(float), default=60.0, help=f"distance that each swimmer swims in each of {REPEATS} runs")
    args = parser.parse_args()
    if args.sigma > 0.35:
        parser.error("--sigma must be at most 0.35")
    if args.particles < 100 or args.distance < 20:
        parser.error("--particles must be at least 100 and --distance at least 20")

    names = (*SKILLS, AIMED)
    work = partial(split_time, distance=args.distance, sigma=args.sigma, swimmers=args.particles, diffusion=args.diffusion)
    # Crowds take longest and start first.
    runs = [(name, c, k) for c in reversed(COVERAGES) for name in names for k in range(REPEATS)]
    seeds = np.random.SeedSequence(args.seed).spawn(len(runs))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = {run: pool.submit(work, *run[:2], seed=seed) for run, seed in zip(runs, seeds)}
        found = {run: job.result() for run, job in jobs.items()}
    # Averages and errors over independent runs.
    result = {(name, c): np.array(mean_and_error(np.array([found[name, c, k] for k in range(REPEATS)]), axis=0)) for name in names for c in COVERAGES}

    print("Speed x mean escape time, and its parts: " + "; ".join(PARTS))
    for c in COVERAGES:
        print(f"coverage {c:g}")
        for name in names:
            (time, *parts), error = result[name, c][0, : 1 + len(PARTS)], result[name, c][1, 0]
            print(f"  {name:30} {time:5.2f} +/- {error:.2f}  " + "".join(f"{part:7.2f}" for part in parts))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    columns = ["speed_x_escape_time", *(part.replace(", ", "_").replace(" ", "_") for part in PARTS)]
    columns += [f"blocked_{low:g}_to_{high:g}" for low, high in zip(BINS, BINS[1:])]
    rows = np.array([(names.index(name), c, result[name, c][1, 0], *result[name, c][0]) for name in names for c in COVERAGES])
    write_csv(
        args.output_dir / "crowd_delays.csv",
        {
            "swimmers (at least)": args.particles, "runs": REPEATS, "D": args.diffusion, "speed": SPEED, "radius": RADIUS, "run length": RUN_LENGTH,
            "sigma / radius": args.sigma, "distance swum in each run": args.distance, "seed": args.seed, "exit width": WIDTH,
            "skills": ", ".join(f"{i} = {name.lower()}" for i, name in enumerate(names)),
            "blocked": "part of the time blocked before the wall, by distance from the exit wall",
        },
        dict(zip(("skill", "coverage", "error", *columns), rows.T)),
    )

    fig, (a, b, c) = plt.subplots(1, 3, figsize=(16, 5), layout="constrained")
    places = np.arange(len(COVERAGES))
    base = np.zeros(len(COVERAGES))
    for i, (part, color) in enumerate(zip(PARTS, (BLUE, ORANGE, "#c9c8c0", AQUA, INK))):
        height = np.array([result["Guided", k][0, 1 + i] for k in COVERAGES])
        a.bar(places, height, 0.65, bottom=base, color=color, edgecolor="white", label=part.capitalize())
        base += height
    a.set_xticks(places, [f"{k:.0%}" if k else "Alone" for k in COVERAGES])
    a.set_ylim(0, 1.45 * base.max())
    a.set(xlabel="Share of the floor that swimmers cover", ylabel="Speed x mean time", title="Where guided swimmers spend their time")
    handles, labels = a.get_legend_handles_labels()
    a.legend(handles[::-1], labels[::-1], loc="upper left", fontsize=9)
    x = 100 * np.array(COVERAGES)
    for name, color, marker in zip(names, (AQUA, ORANGE, BLUE, INK, MUTED), "v^osx"):
        times = np.array([result[name, k][:, 0] for k in COVERAGES]).T
        b.errorbar(x, *times, fmt=marker + ("--" if name == AIMED else "-"), color=color, linewidth=1.2, label=name)
    b.set_ylim(0, 19)
    b.set(xlabel="Share of the floor that swimmers cover (%)", ylabel="Speed x mean escape time", title="What would help guided swimmers")
    b.legend(loc="upper left", fontsize=9)
    for k, color, marker in zip((0.2, 0.35, 0.5), (AQUA, INK, ORANGE), "^Ds"):
        lost = result["Guided", k][:, 1 + len(PARTS):]
        c.errorbar((BINS[1:] + BINS[:-1]) / 2, *lost, fmt=marker + "-", color=color, linewidth=1.2, label=f"{k:.0%} covered")
    c.set_ylim(0, None)
    c.set(xlabel="Distance from the exit wall", ylabel="Speed x time blocked, for each 0.5", title="Where they are blocked before reaching the wall")
    c.legend()
    save_figure(fig, args.output_dir / "crowd_delays.png")


if __name__ == "__main__":
    main()
