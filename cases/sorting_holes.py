"""Sorting swimmers by the direction they turn, in a closed device of three boxes joined by plain holes, when they block each other."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import sorted_bits, write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.crowded_swimmers import AREA, RADIUS, push_apart
from cases.guided_checks import RULES, WIDTH, disk_step, turn_from
from cases.self_propelled import random_headings
from cases.sorting_chain import CORNER, DEPTH
from cases.sorting_crowd import ALL, NONE, OTHER, OWN, close_pairs
from cases.sorting_leaks import own_side, switching
from cases.sorting_swimmers import GUIDED, SPEED
from simulation import WALL_X, Y_MAX, Y_MIN, step_dt, swim

APART = "not through holes"  # all collide, but not with those on the other side of a hole
MEETINGS = (ALL, OWN, OTHER, NONE, APART)
PUSH, CORNERS, BOUNCE = ("Push", 1.0, 2.5), (GUIDED, CORNER, 1.0), ("Bounce", 1.0, 2.5)  # rule, height of the holes, circle radius
COVERAGES = (0.1, 0.2, 0.3, 0.4, 0.5)  # share of the floor of all three boxes
DENSE = COVERAGES[-1]
# Settings are an option, a coverage, whom swimmers collide with, and the width of the holes.
MAIN = tuple((PUSH, c, ALL, WIDTH) for c in COVERAGES)
CAUSES = tuple((PUSH, DENSE, meet, WIDTH) for meet in (OWN, OTHER, APART))
WIDTHS = tuple((PUSH, 0.3, ALL, w) for w in (0.25, 0.6))
OTHERS = tuple((o, c, ALL, WIDTH) for o in (CORNERS, BOUNCE) for c in (0.3, 0.5))
ALONE = tuple((o, COVERAGES[0], NONE, WIDTH) for o in (PUSH, CORNERS, BOUNCE))
LOOK = 25.0  # distance swum between two looks at the swimmers
LONG = 4  # runs with the guided rule are this many times as long, because they settle slowly
LAST = 0.4  # share of each run, at its end, over which results are averaged


def mirror_apart(positions, pairs, radius):
    """Move overlapping disks as far apart as they overlapped, as if they had bounced off each other, and then remove what is left.

    With the same step size, the error is smaller than if they are only moved until they touch.
    """
    i, j = pairs
    apart = positions[i] - positions[j]
    distance = np.sqrt((apart**2).sum(axis=1))
    hit = distance < 2 * radius
    move = (2 * radius / distance[hit] - 1)[:, None] * apart[hit]
    moved = np.column_stack([positions[:, k] + np.bincount(i[hit], move[:, k], len(positions)) - np.bincount(j[hit], move[:, k], len(positions)) for k in (0, 1)])
    return push_apart(moved, pairs, radius)


def meeting_pairs(positions, box, unit, radius, centre, width):
    """Return the pairs of swimmers that can collide: those close to each other in the same box, or on the two sides of the same hole.

    Those on two sides of a hole can collide if the line between them goes through it. With a width of 0 they never do.
    x is measured from the wall with the holes. The middle box, 0, is at x > 0. The boxes 1 and -1, behind the upper and
    the lower hole, are at x < 0 and don't touch each other.
    """
    reach, origin = 2.6 * radius, (WALL_X, 0.0)
    pairs = close_pairs(np.abs(positions * (1, 0)) + positions * (0, 1) + origin, unit * 3 + box + 1, reach)
    near = np.flatnonzero((np.abs(positions[:, 0]) < reach) & ((box == 0) | (np.sign(positions[:, 1]) == box)))
    i, j = (near[k] for k in close_pairs(positions[near] + origin, unit[near] * 2 + (positions[near, 1] > 0), reach))
    x, y = np.abs(positions[:, 0]), np.abs(positions[:, 1])
    height = y[i] + (y[j] - y[i]) * x[i] / np.maximum(x[i] + x[j], 1e-12)
    across = (box[i] != box[j]) & (np.abs(height - centre) < width / 2)
    return np.concatenate((pairs[0], i[across])), np.concatenate((pairs[1], j[across]))


def device(rule, centre, circle, coverage, meet, width, start, run_length, distance, sigma, swimmers, diffusion, seed, radius=RADIUS, collecting=None, watch=None):
    """Run closed devices in which each of two holes, at the heights centre and -centre, joins the middle box to a collecting box.

    Swimmers of both kinds in equal numbers cover this share of the floor of all three boxes. With start 0 they begin mixed and spread evenly.
    With 1 or -1, counterclockwise swimmers begin in the box behind the upper or the lower hole and the others opposite, apart from a third in the middle.
    Several devices, with at least this many swimmers in all, run for the time in which each swims this distance.

    The collecting boxes can have their own rules, one for the wall opposite the hole and one for the other walls.
    After each step, watch is called with the positions, the boxes and the ways the swimmers turn.

    Returns the box of each swimmer at each look, the way it turns, and its last position.
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    middle = RULES[rule]
    collecting = collecting or middle
    number = 2 * max(1, round(3 * coverage * AREA / (np.pi * RADIUS**2) / 2))
    devices = -(-swimmers // number)
    unit = np.repeat(np.arange(devices), number)
    turn = np.tile((1, -1), len(unit) // 2)
    third = rng.permuted(np.tile(np.arange(number) % 3 - 1, (devices, 1)), axis=1).ravel()
    box = np.where(third, start * turn, 0) if start else third
    low, high = np.array((radius, Y_MIN + radius)), np.array((DEPTH - radius, Y_MAX - radius))
    positions = rng.uniform(low, high, size=(len(unit), 2))
    outside = np.column_stack((np.where(box, -1, 1), np.ones(len(unit))))
    positions *= outside
    heading = random_headings(len(unit), rng)

    def pairs(positions, box):
        i, j = meeting_pairs(positions, box, unit, radius, centre, 0.0 if meet == APART else width)
        if meet in (OWN, OTHER):
            wanted = (turn[i] == turn[j]) == (meet == OWN)
            i, j = i[wanted], j[wanted]
        return i, j

    if meet != NONE:
        for _ in range(400):
            positions = np.clip(push_apart(positions, pairs(positions, box), radius, 1) * outside, low, high) * outside
    steps = round(distance / (SPEED * dt))
    looks = round(distance / LOOK)
    boxes = []
    for k in range(steps):
        move, heading = swim(heading, SPEED, SPEED / run_length, dt, rng, turn * SPEED / circle)
        wanted = positions + move + rng.normal(scale=sigma, size=positions.shape)
        if meet != NONE:
            wanted = mirror_apart(wanted, pairs(wanted, box), radius)
        # Turn each box so that its hole is in the upper half of its left wall.
        flip = np.column_stack((np.where(box, -1, 1), np.where(box, box, np.where(positions[:, 1] < 0, -1, 1))))
        moved = disk_step(positions * flip + (WALL_X, 0), (wanted - positions) * flip, radius, (centre - width / 2, centre + width / 2))
        positions, holes, others = (moved[0] - (WALL_X, 0)) * flip, moved[1] * flip, moved[2] * flip
        # The first rule holds for the wall with the holes in the middle box, and for the wall opposite the hole in the others.
        far, ends = others * (1, 0), others * (0, 1)
        outer = (box != 0)[:, None]
        for inside, (first_rule, other_rule) in ((~outer, middle), (outer, collecting)):
            heading = turn_from(heading, inside * np.where(outer, far, holes), first_rule)
            for normal in (np.where(outer, holes, far), ends):
                heading = turn_from(heading, inside * normal, other_rule)
        through = positions[:, 0] * flip[:, 0] < 0
        box = np.where(through, np.where(box, 0, flip[:, 1]), box)
        if watch:
            watch(positions, box, turn)
        if (k + 1) * looks // steps > k * looks // steps:
            boxes.append(box)
    return np.array(boxes), turn, positions


def own_boxes(rule, boxes, turn):
    """Return for each look and swimmer 1 in the collecting box of its kind, -1 in the other one, and 0 in the middle."""
    return boxes * turn * -own_side(rule)


def purity(own):
    """Return the shares in the right and in the wrong collecting box, and the purity, for each look."""
    right, wrong = np.mean(own == 1, axis=1), np.mean(own == -1, axis=1)
    return right, wrong, right / np.maximum(right + wrong, 1e-9)


def result(runs):
    """Return the shares in the right and in the wrong collecting box, the purity with its error, and its values from each start.

    Results are averaged over the last looks of the runs. For the error, each swimmer in a collecting box counts once.
    """
    ends = [np.array(purity(own[-round(LAST * len(own)):])).mean(axis=1) for own in runs]
    right, wrong = np.mean([e[:2] for e in ends], axis=0)
    pure = right / (right + wrong)
    return right, wrong, pure, np.sqrt(pure * (1 - pure) / ((right + wrong) * sum(own.shape[1] for own in runs))), ends[0][2], ends[1][2]


def draw(table, pure, path):
    """Draw the figure from the results of each setting, and the purity at each look from each start."""
    fig, ((a, g, b), (c, e, d)) = plt.subplots(2, 3, figsize=(17, 9), layout="constrained")
    for coverage, color, marker in zip((0.1, 0.3, 0.5), (BLUE, AQUA, ORANGE), "o^s"):
        for start, line in enumerate(pure[PUSH, coverage, ALL, WIDTH]):
            a.plot(LOOK * np.arange(1, len(line) + 1), 100 * np.array(line), marker + ("-" if start else "--"), color=color, linewidth=1.2, markersize=4,
                   label=f"{coverage:.0%} covered, from {'sorted' if start else 'mixed'}")
    a.set(xlabel="Distance swum", ylabel="Purity of the collected swimmers (%)", title="Push: mixed and sorted swimmers end up alike")
    for option, name, color, marker in zip((PUSH, BOUNCE), ("Push", "Bounce"), (BLUE, ORANGE), "os"):
        mine = [(0.0, *table[option, COVERAGES[0], NONE, WIDTH][2:4])] + [(s[1], *found[2:4]) for s, found in table.items() if s[0] == option and s[2] == ALL and s[3] == WIDTH]
        b.errorbar(*(100 * np.array(mine).T), fmt=marker + "-", color=color, linewidth=1.2, label=name)
    # The guided rule had not settled, so show how far apart the runs from the two starts still were.
    mine = [(0.0, *table[ALONE[1]][4:6])] + [(s[1], *table[s][4:6]) for s in OTHERS if s[0] == CORNERS]
    b.vlines(*(100 * np.array(mine).T), color=AQUA, linewidth=6, alpha=0.6, label="Guided, not settled: from mixed (low end) to sorted (high end)")
    b.set(xlabel="Floor covered (%), 0 for swimmers that don't meet", ylabel="Purity at the end (%)", title="Push sorts less well in a crowd", ylim=(28, 101))
    for setting, name, color, marker in ((ALONE[1], "don't meet", BLUE, "o"), (OTHERS[0], "30% covered", AQUA, "^"), (OTHERS[1], "50% covered", ORANGE, "s")):
        for start, line in enumerate(pure[setting]):
            g.plot(LOOK * np.arange(4, len(line) + 1, 4), 100 * np.array(line[3::4]), marker + ("-" if start else "--"), color=color, linewidth=1.2, markersize=4,
                   label=f"{name}, from {'sorted' if start else 'mixed'}")
    g.set(xlabel="Distance swum", ylabel="Purity of the collected swimmers (%)", title="Guided: slow, but a crowd helps")
    g.set_ylim(44, 101)
    g.legend(fontsize=8, loc="lower right", ncols=2)
    for column, name, color, marker in ((7, "Mistakes corrected (wrong box to right box)", BLUE, "o"), (6, "Mistakes made (right box to wrong box)", ORANGE, "s")):
        e.plot([0] + [100 * s[1] for s in MAIN], [1000 * table[s][column] for s in (ALONE[0], *MAIN)], marker + "-", color=color, linewidth=1.2, label=name)
    e.set_yscale("log")
    e.set(xlabel="Floor covered (%), 0 for swimmers that don't meet", ylabel="Switches per swimmer and distance of 1000 (log scale)", title="Push: a crowd slows the corrections")
    e.set_yticks((0.2, 0.5, 1, 2, 5, 10, 20), ("0.2", "0.5", "1", "2", "5", "10", "20"))
    e.yaxis.minorticks_off()
    e.legend(fontsize=8)
    bars = [("All collide", MAIN[-1]), ("Not through\nholes", CAUSES[2]), ("Only own\nkind", CAUSES[0]), ("Only other\nkind", CAUSES[1]), ("Don't meet", ALONE[0])]
    c.bar(range(len(bars)), [100 * table[s][2] for _, s in bars], yerr=[100 * table[s][3] for _, s in bars], color=BLUE, ecolor=INK, width=0.6)
    c.set_xticks(range(len(bars)), [name for name, _ in bars])
    c.set(ylabel="Purity at the end (%), 50 is unsorted", ylim=(50, 101), title=f"Push, {DENSE:.0%} covered: which collisions matter")
    d.plot([100 * s[1] for s in MAIN], [table[s][-1] for s in MAIN], "o-", color=BLUE, linewidth=1.2)
    d.set(xlabel="Floor covered (%)", ylabel="Bits of sorting held by a device", title="Push: how much one device sorts", ylim=(0, None))
    a.legend(fontsize=8)
    b.legend(fontsize=8, loc="lower left")
    save_figure(fig, path)


def main():
    parser = make_parser(__doc__, particles=340)
    parser.add_argument("--sigma", type=positive(float), default=0.175, help="standard deviation of a diffusive step / radius of the swimmers")
    parser.add_argument("--distance", type=positive(float), default=600.0, help="distance that each swimmer swims in a run, 4 times as long with the guided rule")
    parser.add_argument("--run-length", type=positive(float), default=25.0, help="speed / turning rate")
    args = parser.parse_args()
    if args.sigma > 0.35:
        parser.error("--sigma must be at most 0.35")
    if args.particles < 100 or args.distance < 200:
        parser.error("--particles must be at least 100 and --distance at least 200")

    settings = sorted((*MAIN, *CAUSES, *WIDTHS, *OTHERS, *ALONE), key=lambda s: (s[0] != CORNERS, -s[1]))  # the longest first
    seeds = iter(np.random.SeedSequence(args.seed).spawn(2 * len(settings)))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        # One run starts mixed and one sorted, so that the purity settles from below and from above.
        jobs = {s: [pool.submit(device, *s[0], *s[1:], start, args.run_length, args.distance * (LONG if s[0] == CORNERS else 1), args.sigma * RADIUS,
                                 args.particles * (4 if s[2] == NONE else 1), args.diffusion, next(seeds))
                    for start in (0, -own_side(s[0][0]))] for s in settings}
        runs = {s: [own_boxes(s[0][0], *job.result()[:2]) for job in pair] for s, pair in jobs.items()}

    rows, table = [], {}
    for s in (*ALONE, *MAIN, *CAUSES, *WIDTHS, *OTHERS):
        (rule, centre, circle), coverage, meet, width = s
        found = result(runs[s])
        # Rates per distance swum at which swimmers switch from the right collecting box to the wrong one, and back
        away, back = np.mean([switching(own, 1, LOOK) for own in runs[s]], axis=0)
        number = 2 * round(3 * coverage * AREA / (np.pi * RADIUS**2) / 2)
        bits = sorted_bits(found[0], found[1])
        table[s] = (*found, away, back, bits, bits * number)
        rows.append((list(RULES).index(rule), centre, circle, coverage, MEETINGS.index(meet), width, *table[s]))
        print(f"{rule}, {coverage:.0%} covered, collisions: {meet}, holes {width:g}: right {found[0]:.1%}, wrong {found[1]:.1%}, purity {found[2]:.1%} +/- {found[3]:.1%} "
              f"(from mixed {found[4]:.1%}, from sorted {found[5]:.1%}), switching per 1000: away {1000 * away:.2f}, back {1000 * back:.2f}, bits per device {bits * number:.0f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    names = {"rules": ", ".join(f"{i} = {rule.lower()}" for i, rule in enumerate(RULES)), "collisions": ", ".join(f"{i} = {m}" for i, m in enumerate(MEETINGS))}
    parameters = {"swimmers": f"2 x {args.particles} or more", "distance": f"{args.distance:g}, guided {LONG * args.distance:g}", "D": args.diffusion, "speed": SPEED, "run length": args.run_length,
                  "radius": RADIUS, "sigma / radius": args.sigma, "seed": args.seed} | names
    write_csv(args.output_dir / "sorting_holes.csv", parameters,
              dict(zip(("rule", "hole_height", "circle_radius", "coverage", "collisions", "hole_width", "right", "wrong", "purity", "purity_error",
                        "from_mixed", "from_sorted", "switching_away", "switching_back", "bits_per_swimmer", "bits_per_device"), np.array(rows).T)))
    pure = {s: [purity(own)[2] for own in runs[s]] for s in (*ALONE, *MAIN, *OTHERS)}
    times = [(list(RULES).index(s[0][0]), s[1], MEETINGS.index(s[2]), start, LOOK * (k + 1), value)
             for s, pair in pure.items() for start, line in enumerate(pair) for k, value in enumerate(line)]
    write_csv(args.output_dir / "sorting_holes_times.csv", parameters | {"start": "0 = mixed, 1 = sorted"},
              dict(zip(("rule", "coverage", "collisions", "start", "distance", "purity"), np.array(times).T)))

    draw(table, pure, args.output_dir / "sorting_holes.png")


if __name__ == "__main__":
    main()
