"""Self-propelled particles: does the guided rule still win when swimmers block each other?"""

import os
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

from analysis import full_exit_escape_time, mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_checks import RULES, SINGLE, WIDTH, disk_step, escape_times, turn_from
from cases.self_propelled import random_headings
from simulation import WALL_X, X_MAX, Y_MAX, Y_MIN, step_dt, swim

SPEED = 0.08
AREA = (X_MAX - WALL_X) * (Y_MAX - Y_MIN)
RADIUS = 0.1
COVERAGES = (0.0, 0.05, 0.1, 0.2, 0.35, 0.5)  # share of the chamber's area; 0 means swimmers that don't meet
GUIDED = "Guided (leave others at 45 degrees)"
# Run lengths to try. With perfect walls, push and the guided rules were best at the first and last of these.
RUN_LENGTHS = {rule: (25.0, 100.0) if "Guided" in rule else (4.0, 10.0) if rule == "Push" else (4.0, 25.0) for rule in RULES}
SIZES = (0.07, 0.1, 0.13, 0.16, 0.18)  # radii of the swimmers; the exit is 0.4 wide
SIZE_COVERAGE = 0.35
SIZE_RUNS = {"Push": 4.0, GUIDED: 100.0}
SETTLE = 0.2  # share of each run that is left out while the crowd settles
BLOCKS = 10
SWEEPS = 8
LEFT_OVER = 0.005  # overlap that is ignored, as a share of the diameter


def push_apart(positions, pairs, radius, sweeps=SWEEPS, period=np.inf):
    """Move overlapping disks apart, half the overlap each, and repeat because this can make new overlaps.

    With a period, the disks are on a ring of this length along x.
    """
    x, y = positions.T
    i, j = pairs
    dx, dy = x[i] - x[j], y[i] - y[j]
    around = period * np.round(dx / period) if np.isfinite(period) else np.zeros(len(dx))
    dx = dx - around
    near = np.flatnonzero(dx * dx + dy * dy < (2.6 * radius) ** 2)
    i, j, dx, dy, around = i[near], j[near], dx[near], dy[near], around[near]
    for _ in range(sweeps):
        distance = np.sqrt(dx * dx + dy * dy)
        hit = np.flatnonzero(distance < 2 * radius)
        if not len(hit) or distance[hit].min() > 2 * radius * (1 - LEFT_OVER):
            break
        part = radius / distance[hit] - 0.5
        move_x, move_y = part * dx[hit], part * dy[hit]
        a, b = i[hit], j[hit]
        x = x + np.bincount(a, move_x, len(x)) - np.bincount(b, move_x, len(x))
        y = y + np.bincount(a, move_y, len(y)) - np.bincount(b, move_y, len(y))
        dx, dy = x[i] - x[j] - around, y[i] - y[j]
    return np.column_stack((x, y))


def stop_at_ridges(before, positions, heading, ridge, radius, rule):
    """Turn back swimmers that crossed a ridge on the exit wall away from the exit.

    The ridges are this far from each other, and before is the height at the start of the step.
    Returns the new positions and headings.
    """
    side = np.sign(positions[:, 1])
    stopped = (positions[:, 0] < WALL_X + 2 * radius) & (side * positions[:, 1] > ridge / 2) & (side * before <= ridge / 2)
    y = np.where(stopped, side * ridge - positions[:, 1], positions[:, 1])
    heading = turn_from(heading, np.column_stack((np.zeros(len(side)), -side * stopped)), rule)
    return np.column_stack((positions[:, 0], y)), heading


def crowded_escapes(rule, coverage, radius, run_length, distance, sigma, swimmers, diffusion, seed, aimed=False, guide=np.inf, ridge=np.inf, watch=None):
    """Simulate chambers with a constant number of swimmers, and return the escapes and the last positions.

    A swimmer that leaves is put back at a random free place with a random heading. Several
    chambers with at least this many swimmers in all are run together, for the time in which each swims this distance.
    Aimed swimmers always head straight for the exit, whatever the rule. The rule of the exit wall holds only
    within a length guide centred on the exit, and that of the other walls beyond it. Ridges across the exit wall,
    this far from each other and as high as a swimmer, turn back those that move away from the exit, by the rule of
    the other walls. Swimmers can pass them towards the exit.
    After each step, watch is called with the positions before and after it, the headings, and the numbers of
    those that left, before they are put back.
    Returns the number of swimmers per chamber, the escapes in each step, the share of
    swimmers that touch the exit wall, and the positions in the first chamber.
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    exit_rule, other_rule = RULES[rule]
    number = max(1, round(coverage * AREA / (np.pi * radius**2)))
    chambers = -(-swimmers // number)
    pairs = np.triu_indices(number, 1)
    pairs = [(k + number * np.arange(chambers)[:, None]).ravel() for k in pairs]
    low, high = (WALL_X + radius, Y_MIN + radius), (X_MAX - radius, Y_MAX - radius)
    positions = rng.uniform(low, high, size=(number * chambers, 2))
    for _ in range(300):
        positions = np.clip(push_apart(positions, pairs, radius, 1), low, high)
    heading = random_headings(len(positions), rng)
    steps = round(distance / (SPEED * dt))
    escapes, at_wall = np.zeros(steps), []
    for k in range(steps):
        if aimed:
            # Head for the nearest point through which the whole disk fits.
            reach = WIDTH / 2 - radius
            heading = np.arctan2(np.clip(positions[:, 1], -reach, reach) - positions[:, 1], WALL_X - radius / 2 - positions[:, 0])
            move = SPEED * dt * np.column_stack((np.cos(heading), np.sin(heading)))
        else:
            move, heading = swim(heading, SPEED, SPEED / run_length, dt, rng)
        wanted = push_apart(positions + move + rng.normal(scale=sigma, size=positions.shape), pairs, radius)
        before = positions
        positions, exit_wall, others = disk_step(positions, wanted - positions, radius, (-WIDTH / 2, WIDTH / 2))
        if np.isfinite(ridge):
            positions, heading = stop_at_ridges(before[:, 1], positions, heading, ridge, radius, other_rule)
        near = np.abs(positions[:, 1:]) <= guide / 2
        heading = turn_from(heading, exit_wall * near, exit_rule)
        heading = turn_from(heading, exit_wall * ~near, other_rule)
        for axis in np.eye(2):
            heading = turn_from(heading, others * axis, other_rule)
        left = np.flatnonzero(positions[:, 0] < WALL_X)
        escapes[k] = len(left)
        if watch:
            watch(before, positions, heading, left)
        for out in left:
            first = out // number * number
            rest = np.delete(positions[first:first + number], out - first, axis=0)
            places = rng.uniform(low, high, size=(400, 2))
            room = ((places[:, None] - rest) ** 2).sum(axis=2).min(axis=1, initial=np.inf)
            free = np.flatnonzero(room > 4 * radius**2)
            positions[out] = places[free[0] if len(free) else room.argmax()]
        heading[left] = random_headings(len(left), rng)
        if k % 20 == 0:
            at_wall.append(np.mean(positions[:, 0] < WALL_X + 1.5 * radius))
    at_wall = np.mean(at_wall[int(SETTLE * len(at_wall)):])
    return number, escapes[int(SETTLE * steps):] / (number * chambers * dt), at_wall, positions[:number]


def crowded_time(rule, coverage, radius, run_length, distance, sigma, swimmers, diffusion, seed, aimed=False):
    """Return speed times the mean time to escape, its standard error, and the share at the exit wall.

    At a constant number of swimmers, the mean time is one over the rate at which each escapes.
    """
    sigma = sigma * radius
    if not coverage:
        times = escape_times(rule, run_length, SPEED, radius, 0.0, False, sigma, 4 * swimmers, diffusion, seed)
        return *(SPEED * np.array(mean_and_error(times))), np.nan
    _, rate, at_wall, _ = crowded_escapes(rule, coverage, radius, run_length, distance, sigma, swimmers, diffusion, seed, aimed)
    # The rates of blocks of time are nearly independent.
    rate, error = mean_and_error([block.mean() for block in np.array_split(rate, BLOCKS)])
    return SPEED / rate, SPEED / rate * error / rate, at_wall


def main():
    parser = make_parser(__doc__, particles=150)
    parser.add_argument("--sigma", type=positive(float), default=0.175, help="standard deviation of a diffusive step / radius of the swimmers")
    parser.add_argument("--distance", type=positive(float), default=100.0, help="distance that each swimmer swims in a run")
    args = parser.parse_args()
    if args.sigma > 0.35:
        parser.error("--sigma must be at most 0.35")
    if args.particles < 100 or args.distance < 20:
        parser.error("--particles must be at least 100 and --distance at least 20")

    def distance(rule):
        return args.distance if "Guided" in rule else 2 * args.distance  # single rules have fewer escapes to count

    work = partial(crowded_time, sigma=args.sigma, swimmers=args.particles, diffusion=args.diffusion)
    options = [(rule, c) for c in COVERAGES for rule in RULES]
    search = [(rule, c, length) for rule, c in options for length in RUN_LENGTHS[rule]]
    sizes = [(rule, c, r) for r in SIZES for c in (0.0, SIZE_COVERAGE) for rule in SIZE_RUNS]
    # Each run has its own random stream. The chosen run lengths are run again with new
    # random numbers, because the smallest of several noisy times is too small on average.
    seeds = iter(np.random.SeedSequence(args.seed).spawn(len(search) + len(options) + len(sizes) + 1 + len(COVERAGES[1:])))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        # Runs with many small swimmers take longest and start first.
        size_jobs = {
            (rule, c, r): pool.submit(work, rule, c, r, SIZE_RUNS[rule], distance(rule), seed=next(seeds))
            for rule, c, r in sizes
        }
        jobs = {(rule, c, length): pool.submit(work, rule, c, RADIUS, length, distance(rule) / 3, seed=next(seeds)) for rule, c, length in search}
        found = {k: job.result()[0] for k, job in jobs.items()}
        chosen = {(rule, c): min(RUN_LENGTHS[rule], key=lambda length: found[rule, c, length]) for rule, c in options}
        jobs = {k: pool.submit(work, *k, RADIUS, chosen[k], distance(k[0]), seed=next(seeds)) for k in options}
        times = {k: job.result() for k, job in jobs.items()}
        size_times = {k: job.result() for k, job in size_jobs.items()}
        picture_seed = next(seeds)
        jobs = {c: pool.submit(work, GUIDED, c, RADIUS, 100.0, args.distance, seed=next(seeds), aimed=True) for c in COVERAGES[1:]}
        aimed = {c: job.result()[:2] for c, job in jobs.items()}
    picture = crowded_escapes(GUIDED, SIZE_COVERAGE, RADIUS, 100.0, 40.0, args.sigma * RADIUS, 1, args.diffusion, picture_seed)[3]

    names = list(RULES)
    gains = {}
    print("Speed x mean escape time at the best run length (in brackets), and share at the exit wall")
    for c in COVERAGES:
        best = min((times[rule, c] for rule in names[:SINGLE]), key=lambda found: found[0])
        print(f"coverage {c:g}, exit packed full: {full_exit_escape_time(c, AREA, WIDTH):.1f}")
        for rule in names:
            m, e, wall = times[rule, c]
            gains[rule, c] = (best[0] / m, best[0] / m * np.hypot(best[1] / best[0], e / m))
            print(f"  {rule:36} {m:5.1f} +/- {e:.1f} ({chosen[rule, c]:g})  at exit wall {wall:.2f}  gain {gains[rule, c][0]:.2f} +/- {gains[rule, c][1]:.2f}")
        if c:
            print(f"  {'Heading straight for the exit':36} {aimed[c][0]:5.1f} +/- {aimed[c][1]:.1f}")
    print(f"Larger swimmers, alone and at coverage {SIZE_COVERAGE:g}")
    for r in SIZES:
        cells = "".join(f"   {rule}: {size_times[rule, 0.0, r][0]:.1f} +/- {size_times[rule, 0.0, r][1]:.1f}, {size_times[rule, SIZE_COVERAGE, r][0]:.1f} +/- "
                        f"{size_times[rule, SIZE_COVERAGE, r][1]:.1f}" for rule in SIZE_RUNS)
        print(f"  radius {r:g}{cells}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {
        "swimmers (at least)": args.particles, "D": args.diffusion, "speed": SPEED, "sigma / radius": args.sigma, "distance swum": args.distance,
        "seed": args.seed, "exit width": WIDTH, "rules": ", ".join(f"{i} = {rule.lower()}" for i, rule in enumerate(names)),
    }
    rows = np.array([(names.index(rule), c, chosen[rule, c], *times[rule, c], *gains[rule, c]) for rule, c in options])
    write_csv(
        args.output_dir / "crowded_swimmers.csv", shared | {"radius": RADIUS},
        dict(zip(("rule", "coverage", "run_length", "speed_x_escape_time", "error", "share_at_exit_wall", "gain", "gain_error"), rows.T)),
    )
    write_csv(
        args.output_dir / "crowded_swimmers_aimed.csv",
        {k: v for k, v in shared.items() if k != "rules"} | {"radius": RADIUS, "swimmers": "always head straight for the exit"},
        {"coverage": COVERAGES[1:], "speed_x_escape_time": [aimed[c][0] for c in COVERAGES[1:]], "error": [aimed[c][1] for c in COVERAGES[1:]]},
    )
    rows = np.array([(names.index(rule), c, r, SIZE_RUNS[rule], *size_times[rule, c, r]) for rule, c, r in sizes])
    write_csv(
        args.output_dir / "crowded_swimmers_sizes.csv", shared,
        dict(zip(("rule", "coverage", "radius", "run_length", "speed_x_escape_time", "error", "share_at_exit_wall"), rows.T)),
    )

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    x = 100 * np.array(COVERAGES)
    for rule, color, marker in zip(RULES, (BLUE, ORANGE, INK, AQUA, AQUA), "osD^v"):
        style = {"fmt": marker + "-", "color": color, "linewidth": 1.2, "markerfacecolor": "white" if marker == "v" else color}
        a.errorbar(x, *np.array([times[rule, k][:2] for k in COVERAGES]).T, **style, label=rule)
        if "Guided" in rule:
            b.errorbar(x, *np.array([gains[rule, k] for k in COVERAGES]).T, **style, label=rule)
    a.errorbar(x[1:], *np.array([aimed[k] for k in COVERAGES[1:]]).T, fmt="x--", color=MUTED, linewidth=1.2, label="Heading straight for the exit")
    a.set_yscale("log")
    a.set_yticks((2, 5, 10, 20, 50, 100, 200), ("2", "5", "10", "20", "50", "100", "200"))
    a.yaxis.minorticks_off()
    a.set_ylim(2, 500)
    a.set(xlabel="Share of the floor that swimmers cover (%)", ylabel="Speed x mean escape time (log scale)", title="Each rule at its best run length")
    a.legend(fontsize=8, ncols=2, loc="upper center")
    b.axhline(1, color=INK, linewidth=1, linestyle="--")
    b.set_ylim(0, None)
    b.set(xlabel="Share of the floor that swimmers cover (%)", ylabel="Times faster than the best single rule", title="Gain of the guided rules")
    b.legend()
    for rule, color, marker in zip(SIZE_RUNS, (BLUE, AQUA), "ov"):
        for coverage, line, name in ((0.0, "--", "alone"), (SIZE_COVERAGE, "-", f"{SIZE_COVERAGE:.0%} covered")):
            c.errorbar(SIZES, *np.array([size_times[rule, coverage, r][:2] for r in SIZES]).T, fmt=marker + line, color=color, linewidth=1.2,
                       markerfacecolor=color if coverage else "white", label=f"{rule.split(' (')[0]}, {name}")
    c.set_yscale("log")
    c.set_yticks((5, 10, 20, 50, 100, 200), ("5", "10", "20", "50", "100", "200"))
    c.yaxis.minorticks_off()
    c.set_ylim(5, 300)
    c.set(xlabel="Radius of the swimmers (the exit is 0.4 wide)", ylabel="Speed x mean escape time (log scale)", title="Swimmers that barely fit through")
    c.legend(ncols=2)
    for centre in picture:
        d.add_patch(plt.Circle(centre, RADIUS, facecolor=AQUA, edgecolor="white", linewidth=0.5))
    d.plot([WALL_X, X_MAX, X_MAX, WALL_X], [Y_MIN, Y_MIN, Y_MAX, Y_MAX], color=INK)
    d.plot([WALL_X, WALL_X, np.nan, WALL_X, WALL_X], [Y_MIN, -WIDTH / 2, np.nan, WIDTH / 2, Y_MAX], color=INK)
    d.set_aspect("equal")
    d.set_axis_off()
    d.set_title(f"Guided swimmers covering {SIZE_COVERAGE:.0%}, exit on the left")
    save_figure(fig, args.output_dir / "crowded_swimmers.png")


if __name__ == "__main__":
    main()
