"""Sorting swimmers by the direction they turn, in a sorter that runs all the time, when they block each other."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.crowded_swimmers import AREA, RADIUS, push_apart
from cases.guided_checks import RULES, WIDTH, disk_step, turn_from
from cases.self_propelled import random_headings
from cases.sorting_chain import CORNER, DEPTH
from cases.sorting_swimmers import GUIDED, SPEED
from simulation import WALL_X, X_MAX, Y_MAX, Y_MIN, step_dt, swim

HEIGHT = Y_MAX - Y_MIN
BOXES = 3
BLOCKS = 20
SETTLE = 0.4  # share of each run that is left out while the boxes fill
ALL, OWN, OTHER, NONE = "all", "own kind", "other kind", "none"  # whom swimmers collide with
OPTIONS = ((GUIDED, CORNER, 1.0), (GUIDED, 1.0, 1.0), ("Push", 1.0, 2.5))  # rule, height of the exits, circle radius
COVERAGES = (0.1, 0.2, 0.3, 0.4, 0.5)  # share of the floor of the first box
DENSE = COVERAGES[-1]
# Settings are an option, a coverage and whom swimmers collide with. Without collisions the coverage makes no difference.
ALONE = {o: (o, COVERAGES[0], NONE) for o in OPTIONS}
CAUSES = ((OPTIONS[0], DENSE, ALL), (OPTIONS[0], DENSE, OWN), (OPTIONS[0], DENSE, OTHER), (OPTIONS[0], DENSE / 2, ALL))
CIRCLES = tuple(((GUIDED, CORNER, a), DENSE, ALL) for a in (0.5, 1.0, 2.0))
PARTS = 2  # runs per setting


def close_pairs(positions, room, reach):
    """Return the pairs of swimmers in the same room that are within reach, and some that are a little farther apart."""
    rows = int(HEIGHT / reach) + 4  # with empty cells around each room
    columns = int(DEPTH / reach) + 4
    column, row = (np.floor((positions - (WALL_X, Y_MIN)) / reach).astype(int) + 1).T
    cell = (room * columns + column) * rows + row
    order = np.argsort(cell)
    cell = cell[order]
    here = np.arange(len(cell))
    first, second = [], []
    # The rest of the same cell and the one above it, then the three cells in the next column.
    for start, end in ((here + 1, np.searchsorted(cell, cell + 1, "right")),
                       (np.searchsorted(cell, cell + rows - 1), np.searchsorted(cell, cell + rows + 1, "right"))):
        count = end - start
        first.append(np.repeat(here, count))
        second.append(np.arange(count.sum()) + np.repeat(start - np.cumsum(count) + count, count))
    return order[np.concatenate(first)], order[np.concatenate(second)]


def sorter(rule, centre, circle, coverage, meet, boxes, run_length, distance, sigma, swimmers, diffusion, seed, radius=RADIUS, spread=0.0):
    """Run sorters with two exits per box, and count which swimmers leave where.

    The first box of each sorter holds a constant even mixture that covers this share of its floor: a swimmer that leaves is
    replaced by one of the same kind at a random free place. The radii of the circles have the median circle, and their
    logarithms the standard deviation spread. Each exit of the first box leads to its own row of boxes. A swimmer
    goes on along the row as long as it takes the same exit again, and is taken out if it takes the other one.
    Several sorters, with at least this many swimmers in all in their first boxes, run for the time in which each swims this distance.

    Returns the counts, the mean number of swimmers in a box of each stage, and the time counted times the number of sorters.
    The counts have the axes block of time, stage, kind (0 if it turns counterclockwise at the upper exit or
    clockwise at the lower one, by the row or, in the first box, by the exit; 1 for the others), and exit (0 for the row's, 1 for the other).
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    exit_rule, other_rule = RULES[rule]
    number = 2 * max(1, round(coverage * AREA / (np.pi * RADIUS**2) / 2))
    sorters = -(-swimmers // number)
    low, high = np.array((WALL_X + radius, Y_MIN + radius)), np.array((X_MAX - radius, Y_MAX - radius))
    rooms = 2 * boxes - 1
    reach = 2.6 * RADIUS

    positions = rng.uniform(low, high, size=(number * sorters, 2))
    turn = np.tile((1, -1), len(positions) // 2)
    circles = circle * np.ones(len(positions))
    if spread:
        circles *= np.exp(rng.normal(scale=spread, size=len(positions)))
    unit = np.repeat(np.arange(sorters), number)
    stage = np.zeros(len(positions), dtype=int)
    row = np.zeros(len(positions), dtype=int)  # 1 and -1 behind the upper and the lower exit of the first box
    heading = random_headings(len(positions), rng)

    def apart(positions, sweeps=8):
        if meet == NONE:
            return positions
        i, j = close_pairs(positions, unit * rooms + np.where(stage, 2 * stage - (row > 0), 0), reach)
        if meet != ALL:
            wanted = (turn[i] == turn[j]) == (meet == OWN)
            i, j = i[wanted], j[wanted]
        return push_apart(positions, (i, j), radius, sweeps)

    for _ in range(300):
        positions = np.clip(apart(positions, 1), low, high)
    steps = round(distance / (SPEED * dt))
    settle = round(SETTLE * steps)
    counts = np.zeros((BLOCKS, boxes, 2, 2), dtype=int)
    inside = np.zeros(boxes)
    for k in range(steps):
        move, heading = swim(heading, SPEED, SPEED / run_length, dt, rng, turn * SPEED / circles)
        wanted = apart(positions + move + rng.normal(scale=sigma, size=positions.shape))
        # The lower half of the box is the mirror image of the upper one, so one exit is enough.
        mirror = np.ones_like(positions)
        mirror[positions[:, 1] < 0, 1] = -1
        moved = disk_step(positions * mirror, (wanted - positions) * mirror, radius, (centre - WIDTH / 2, centre + WIDTH / 2))
        positions, exit_wall, others = (part * mirror for part in moved)
        heading = turn_from(heading, exit_wall, exit_rule)
        for axis in np.eye(2):
            heading = turn_from(heading, others * axis, other_rule)
        if k >= settle:
            inside += np.bincount(stage, minlength=boxes)
        out = np.flatnonzero(positions[:, 0] < WALL_X)
        if not len(out):
            continue
        side = mirror[out, 1].astype(int)
        along = np.where(stage[out] == 0, side, row[out])  # the row that it is in, or now enters
        if k >= settle:
            np.add.at(counts, ((k - settle) * BLOCKS // (steps - settle), stage[out], (turn[out] != along).astype(int), (side != along).astype(int)), 1)
        on = out[(side == along) & (stage[out] < boxes - 1)]
        onward = positions[on] + (DEPTH, 0)
        onward[:, 0] = np.minimum(onward[:, 0], high[0])
        new = (onward, heading[on], turn[on], circles[on], unit[on], stage[on] + 1, along[(side == along) & (stage[out] < boxes - 1)])
        for i in out[stage[out] == 0]:
            mates = positions[(unit == unit[i]) & (stage == 0) & (positions[:, 0] >= WALL_X)]
            places = rng.uniform(low, high, size=(200, 2))
            room = ((places[:, None] - mates) ** 2).sum(axis=2).min(axis=1, initial=np.inf)
            free = np.flatnonzero(room > 4 * radius**2)
            positions[i] = places[free[0] if len(free) else room.argmax()]
            heading[i] = random_headings(1, rng)[0]
            if spread:
                circles[i] = circle * np.exp(rng.normal(scale=spread))
        stay = np.ones(len(positions), dtype=bool)
        stay[out[stage[out] > 0]] = False
        positions, heading, turn, circles, unit, stage, row = (np.concatenate((old[stay], more)) for old, more in zip((positions, heading, turn, circles, unit, stage, row), new))
    inside /= (steps - settle) * sorters * np.array([1] + [2] * (boxes - 1))
    return counts, inside, (steps - settle) * dt * sorters


def share(part, whole):
    """Return the ratio of two sums over blocks of time, and its standard error."""
    ratio = part.sum() / whole.sum()
    return ratio, np.sqrt(((part - ratio * whole) ** 2).sum() * len(part) / (len(part) - 1)) / whole.sum()


def summary(counts, inside, time):
    """Return a row for each stage: the shares of a kind that got through on the right side and on the wrong side, the purity,
    each with its error, the share of the floor covered, and the flow.

    The flow is the number of swimmers sorted right that come out of a sorter while one swims a distance of 1.
    """
    right = int(counts[:, 0, 1, 0].sum() > counts[:, 0, 0, 0].sum())
    fed = counts[:, 0].sum(axis=(1, 2))
    rows = []
    for stage in range(counts.shape[1]):
        good, bad = counts[:, stage, right, 0], counts[:, stage, 1 - right, 0]
        rows.append((*share(good, fed), *share(bad, fed), *share(good, good + bad), inside[stage] * np.pi * RADIUS**2 / AREA, good.sum() / (time * SPEED)))
    return np.array(rows)


def main():
    parser = make_parser(__doc__, particles=300)
    parser.add_argument("--sigma", type=positive(float), default=0.175, help="standard deviation of a diffusive step / radius of the swimmers")
    parser.add_argument("--distance", type=positive(float), default=250.0, help="distance that each swimmer swims in a run")
    parser.add_argument("--run-length", type=positive(float), default=25.0, help="speed / turning rate")
    args = parser.parse_args()
    if args.sigma > 0.35:
        parser.error("--sigma must be at most 0.35")
    if args.particles < 100 or args.distance < 100:
        parser.error("--particles and --distance must be at least 100")

    settings = list(dict.fromkeys([(o, c, ALL) for c in COVERAGES[::-1] for o in OPTIONS] + [*CAUSES, *CIRCLES, *ALONE.values()]))
    seeds = iter(np.random.SeedSequence(args.seed).spawn(PARTS * len(settings)))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        # Runs without collisions are quick, so they can be larger.
        jobs = {(o, c, meet): [pool.submit(sorter, *o, c, meet, BOXES, args.run_length, args.distance, args.sigma * RADIUS,
                                           args.particles * (3 if meet == NONE else 1), args.diffusion, next(seeds)) for _ in range(PARTS)]
                for o, c, meet in settings}
        runs = {k: [job.result() for job in parts] for k, parts in jobs.items()}
    table = {k: summary(np.concatenate([r[0] for r in parts]), np.mean([r[1] for r in parts], axis=0), sum(r[2] for r in parts)) for k, parts in runs.items()}

    rows = []
    for (option, coverage, meet), found in table.items():
        print(f"{option[0]}, exits at {option[1]:g}, circle {option[2]:g}, {coverage:.0%} covered, collisions: {meet}")
        for boxes, row in enumerate(found, start=1):
            rows.append((list(RULES).index(option[0]), *option[1:], coverage, (ALL, OWN, OTHER, NONE).index(meet), boxes, *row))
            print(f"  boxes {boxes}: kept {row[0]:6.1%} +/- {row[1]:.1%}  other kind {row[2]:7.3%}  pure {row[4]:7.2%} +/- {row[5]:.2%}"
                  f"  floor covered {row[6]:5.1%}  flow {row[7]:.2f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(
        args.output_dir / "sorting_crowd.csv",
        {"swimmers in first boxes": f"{PARTS} x {args.particles}", "distance": args.distance, "D": args.diffusion, "speed": SPEED,
         "run length": args.run_length, "radius": RADIUS, "sigma / radius": args.sigma, "seed": args.seed,
         "rules": ", ".join(f"{i} = {rule.lower()}" for i, rule in enumerate(RULES)),
         "collisions": f"0 = {ALL}, 1 = {OWN}, 2 = {OTHER}, 3 = {NONE}"},
        dict(zip(("rule", "exit_height", "circle_radius", "coverage", "collisions", "boxes", "kept", "kept_error", "other_kind", "other_kind_error",
                  "purity", "purity_error", "coverage_of_box", "flow"), np.array(rows).T)),
    )

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    lines = {o: np.array([table[ALONE[o]]] + [table[o, c, ALL] for c in COVERAGES]) for o in OPTIONS}
    x = 100 * np.array((0.0, *COVERAGES))
    for boxes, color, marker in zip((1, 2, 3), (INK, ORANGE, BLUE), "Dso"):
        part = lines[OPTIONS[0]][:, boxes - 1]
        seen = part[:, 2] > 0
        a.errorbar(x[seen], 100 * (1 - part[seen, 4]), 100 * part[seen, 5], fmt=marker + "-", color=color, linewidth=1.2, label=f"{boxes} box" + "es" * (boxes > 1))
    a.set(title="Guided, exits in the corners")
    names = ("Guided, exits in the corners", "Guided, exits at 1", "Push, exits at 1")
    for o, name, color, marker in zip(OPTIONS, names, (AQUA, ORANGE, BLUE), "^so"):
        part = lines[o][:, 1]
        b.errorbar(x, 100 * (1 - part[:, 4]), 100 * part[:, 5], fmt=marker + "-", color=color, linewidth=1.2, label=name)
        c.errorbar(x, 100 * part[:, 0], 100 * part[:, 1], fmt=marker + "-", color=color, linewidth=1.2, label=name)
        d.plot(x[1:], part[1:, 7], marker + "-", color=color, linewidth=1.2, label=name)
    b.set(title="Two boxes")
    for ax in (a, b):
        ax.set_yscale("log")
        ax.set_ylim(0.01, 60)
        ax.set_yticks((0.01, 0.1, 1, 10, 50), ("0.01", "0.1", "1", "10", "50"))
        ax.yaxis.minorticks_off()
        ax.set(ylabel="Wrong kind among those through (%, log scale)")
    c.set(ylabel="Kept (%)", ylim=(0, 100), title="Two boxes: share that took the right exit twice")
    d.set(ylabel="Swimmers sorted per distance of 1 swum", title="Two boxes: how much a sorter delivers")
    d.set_ylim(bottom=0)
    for ax in (a, b, c, d):
        ax.set_xlabel("Floor of the first box covered (%)")
        ax.legend(fontsize=8)
    save_figure(fig, args.output_dir / "sorting_crowd.png")


if __name__ == "__main__":
    main()
