"""Why a closed device sorts circling swimmers: how soon they leave each box, and where the middle box sends them."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import wall_slide, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.crowded_swimmers import RADIUS
from cases.guided_checks import RULES, WIDTH
from cases.sorting_chain import CORNER
from cases.sorting_crowd import ALL, NONE
from cases.sorting_holes import LOOK, device, own_boxes, purity, result
from cases.sorting_leaks import own_side
from cases.sorting_swimmers import GUIDED, SPEED
from simulation import Y_MAX, step_dt

AWAY = 0.5  # a swimmer has changed boxes once it is this far from the hole
CIRCLES = (0.25, 0.5, 0.75, 1.0, 1.5, 2.5, 4.0, 8.0)
HEIGHTS = (1.0, CORNER)
# Rule of the middle box, rule of the collecting boxes, height of the holes, circle radius
SWAPS = tuple((middle, outer, CORNER, 1.0) for middle in ("Push", GUIDED) for outer in ("Push", GUIDED, "Bounce"))
CROWDS = tuple((option, coverage) for option in (("Push", "Push", CORNER, 2.5), ("Push", "Push", CORNER, 1.0), (GUIDED, "Bounce", CORNER, 1.0)) for coverage in (0.3, 0.5))
SETTLE = 0.1  # share of the runs without collisions that is left out


class Tracker:
    """Count how often swimmers leave the collecting box of their kind and the other one, and where they go next.

    A swimmer has changed boxes once it is AWAY from the hole in the new one, so that those that only wander back and
    forth in a hole don't count. In all arrays, 0 stands for the box of their kind and 1 for the other one.
    """

    def __init__(self, centre, sign, skip):
        self.centre, self.sign, self.skip = centre, sign, skip
        self.steps = 0
        self.home = None
        self.time, self.leaves, self.returns, self.changes = np.zeros(2), np.zeros(2), np.zeros(2), np.zeros(2)

    def __call__(self, positions, box, turn):
        now = box * turn * self.sign
        if self.home is None:
            self.home, self.last = now.copy(), now.copy()
        away = np.hypot(positions[:, 0], np.abs(positions[:, 1]) - self.centre) > AWAY
        moved = (now != self.home) & away
        arrived = moved & (now != 0)
        self.steps += 1
        if self.steps > self.skip:
            for k, side in enumerate((1, -1)):
                self.time[k] += np.count_nonzero(self.home == side)
                self.leaves[k] += np.count_nonzero(moved & (self.home == side))
                self.returns[k] += np.count_nonzero(arrived & (self.last == side) & (now == side))
                self.changes[k] += np.count_nonzero(arrived & (self.last == side) & (now == -side))
        self.home = np.where(moved, now, self.home)
        self.last = np.where(arrived, now, self.last)


def follow(middle, outer, centre, circle, coverage, meet, start, run_length, distance, sigma, swimmers, diffusion, seed):
    """Run a closed device with one rule for the middle box and one for the collecting boxes.

    The own box of a kind is the one to which the rule of the middle box sends it: see own_side.
    Returns the boxes of the swimmers at each look (1 their own, -1 the other), and the times and counts of the Tracker.
    """
    sign = -own_side(middle)
    skip = SETTLE * distance / (SPEED * step_dt(diffusion, sigma))
    tracker = Tracker(centre, sign, skip)
    radius = 0.0 if meet == NONE else RADIUS
    boxes, turn, _ = device(middle, centre, circle, coverage, meet, WIDTH, start * sign, run_length, distance, sigma, swimmers, diffusion, seed,
                            radius=radius, collecting=RULES[outer], watch=tracker)
    return own_boxes(middle, boxes, turn), np.array((tracker.time, tracker.leaves, tracker.returns, tracker.changes))


def rates(counts, interval):
    """Return, for the box of their kind and the other one, how often swimmers leave it per distance swum, and the share
    of those that reach the other collecting box next, each with its error. Then the purity that this leads to, with its error.

    interval is the distance swum in a step.
    """
    time, leaves, returns, changes = counts
    ended = np.maximum(returns + changes, 1)
    leave, change = leaves / (time * interval), changes / ended
    away, back = leave * change
    pure = back / (away + back)
    # The relative errors of the four factors add up.
    spread = np.sqrt((1 / np.maximum(leaves, 1) + (1 - change) / np.maximum(changes, 1)).sum())
    return leave, leave / np.sqrt(np.maximum(leaves, 1)), change, np.sqrt(change * (1 - change) / ended), pure, pure * (1 - pure) * spread


def distances(centre):
    """Return how far swimmers slide from the corner to the near edge of the hole, in the wrong box and in the right one.

    In the middle box, the hole of their kind is as far from the corner as in the wrong box.
    """
    return Y_MAX - centre - WIDTH / 2, Y_MAX + centre - WIDTH / 2


def main():
    parser = make_parser(__doc__, particles=2400)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step, without collisions")
    parser.add_argument("--distance", type=positive(float), default=800.0, help="distance that each swimmer swims in a run")
    parser.add_argument("--run-length", type=positive(float), default=25.0, help="speed / turning rate")
    args = parser.parse_args()
    if args.sigma > 0.05:
        parser.error("--sigma must be at most 0.05")
    if args.particles < 100 or args.distance < 200:
        parser.error("--particles must be at least 100 and --distance at least 200")

    alone = [("Push", "Push", c, a) for c in HEIGHTS for a in CIRCLES]
    alone += [o for o in SWAPS if o not in alone]
    seeds = iter(np.random.SeedSequence(args.seed).spawn(len(alone) + 2 * len(CROWDS)))
    crowd_sigma = 0.35 * args.sigma  # steps of 0.175 radii by default, as in cases.sorting_holes
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        crowd_jobs = {(o, c): [pool.submit(follow, *o, c, ALL, start, args.run_length, args.distance, crowd_sigma, args.particles // 7, args.diffusion, next(seeds))
                               for start in (0, 1)] for o, c in sorted(CROWDS, key=lambda s: -s[1])}
        jobs = {o: pool.submit(follow, *o, 0.1, NONE, 0, args.run_length, args.distance, args.sigma, args.particles, args.diffusion, next(seeds)) for o in alone}
        single = {o: rates(job.result()[1], SPEED * step_dt(args.diffusion, args.sigma)) for o, job in jobs.items()}
        crowds = {s: [job.result() for job in pair] for s, pair in crowd_jobs.items()}

    names, rows = list(RULES), []
    print("Without collisions: leaves the own box and the other one per 1000 swum, the share of those that reach the other box next, and the purity")
    for o, (leave, leave_error, change, change_error, pure, pure_error) in single.items():
        rows.append((names.index(o[0]), names.index(o[1]), *o[2:], *np.column_stack((leave, leave_error, change, change_error)).ravel(), pure, pure_error))
        print(f"  middle {o[0]}, collecting {o[1]}, holes at {o[2]:g}, circle {o[3]:g}: leaves {1000 * leave[0]:6.2f} +/- {1000 * leave_error[0]:.2f}, {1000 * leave[1]:6.2f} +/- {1000 * leave_error[1]:.2f}"
              f"  to the other box {change[0]:.1%} +/- {change_error[0]:.1%}, {change[1]:.1%} +/- {change_error[1]:.1%}  purity {pure:.2%} +/- {pure_error:.2%}")
    print("In a crowd: purity at the end")
    crowd_rows, times = [], []
    for (o, coverage) in CROWDS:
        pair = crowds[o, coverage]
        right, wrong, pure, error, mixed, ordered = result([own for own, _ in pair])
        leave, _, change, _, settled, settled_error = rates(sum(counts for _, counts in pair), SPEED * step_dt(args.diffusion, crowd_sigma))
        crowd_rows.append((names.index(o[0]), names.index(o[1]), *o[2:], coverage, right, wrong, pure, error, mixed, ordered, *leave, *change, settled, settled_error))
        times += [(names.index(o[0]), names.index(o[1]), *o[2:], coverage, start, LOOK * (k + 1), value) for start, (own, _) in enumerate(pair) for k, value in enumerate(purity(own)[2])]
        print(f"  middle {o[0]}, collecting {o[1]}, holes at {o[2]:g}, circle {o[3]:g}, {coverage:.0%} covered: {pure:.1%} +/- {error:.1%} (from mixed {mixed:.1%}, from sorted {ordered:.1%}), in collecting boxes {right + wrong:.0%}, "
              f"leaves {1000 * leave[0]:.2f}, {1000 * leave[1]:.2f}, to the other box {change[0]:.1%}, {change[1]:.1%}, purity from these {settled:.1%} +/- {settled_error:.1%}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    parameters = {"D": args.diffusion, "speed": SPEED, "run length": args.run_length, "seed": args.seed, "distance": args.distance,
                  "rules": ", ".join(f"{i} = {rule.lower()}" for i, rule in enumerate(names))}
    write_csv(args.output_dir / "sorting_why.csv", parameters | {"particles": args.particles, "sigma": args.sigma, "own, other": "the box of their kind and the other one"},
              dict(zip(("middle_rule", "collecting_rule", "hole_height", "circle_radius", "leave_own", "leave_own_error", "change_from_own", "change_from_own_error",
                        "leave_other", "leave_other_error", "change_from_other", "change_from_other_error", "purity", "purity_error"), np.array(rows).T)))
    crowd_parameters = parameters | {"swimmers": f"2 x {args.particles // 7} or more", "radius": RADIUS, "sigma": crowd_sigma}
    write_csv(args.output_dir / "sorting_why_crowd.csv", crowd_parameters,
              dict(zip(("middle_rule", "collecting_rule", "hole_height", "circle_radius", "coverage", "right", "wrong", "purity", "purity_error", "from_mixed", "from_sorted",
                        "leave_own", "leave_other", "change_from_own", "change_from_other", "purity_from_rates", "purity_from_rates_error"), np.array(crowd_rows).T)))
    write_csv(args.output_dir / "sorting_why_times.csv", crowd_parameters | {"start": "0 = mixed, 1 = sorted"},
              dict(zip(("middle_rule", "collecting_rule", "hole_height", "circle_radius", "coverage", "start", "distance", "purity"), np.array(times).T)))
    draw(single, times, args.run_length, args.output_dir / "sorting_why.png")


def draw(single, times, run_length, path):
    """Draw the figure from the rates of each option, and the rows of the purity over time in a crowd."""
    fig, ((a, b, c), (d, e, f)) = plt.subplots(2, 3, figsize=(17, 9.5), layout="constrained")
    radii = np.geomspace(CIRCLES[0], CIRCLES[-1], 200)
    a.plot(radii, wall_slide(radii, run_length), color=INK, linewidth=1.2, label="Mean slide from a corner, formula")
    for centre, style in zip(HEIGHTS, ("-", ":")):
        for reach, color, name in zip(distances(centre), (BLUE, ORANGE), ("wrong", "right")):
            a.axhline(reach, color=color, linestyle=style, linewidth=1.2, label=f"Corner to hole, {name} box, holes at {centre:g}")
    a.set_ylim(-0.1, 6.5)
    a.set(ylabel="Distance along the wall", title="How far swimmers slide on walls they push on")
    a.legend(fontsize=8)
    for ax, centre in ((b, HEIGHTS[0]), (c, HEIGHTS[1])):
        found = [single["Push", "Push", centre, r] for r in CIRCLES]
        for k, color, name, marker in ((1, BLUE, "Leaves the wrong box", "o"), (0, ORANGE, "Leaves the right box", "s")):
            ax.errorbar(CIRCLES, [1000 * x[0][k] for x in found], [1000 * x[1][k] for x in found], fmt=marker + "-", color=color, linewidth=1.2, label=name)
            reach = distances(centre)[1 - k]
            if reach > 0:
                ax.axvline(radii[np.argmax(wall_slide(radii, run_length) > reach)], color=color, linestyle="--", linewidth=1, label=f"Slide reaches the hole in the {('right', 'wrong')[k]} box")
        ax.set_yscale("log")
        ax.set_ylim(0.1, 400)
        ax.set_yticks((0.1, 0.5, 1, 2, 5, 10, 20, 50, 100, 200), ("0.1", "0.5", "1", "2", "5", "10", "20", "50", "100", "200"))
        ax.yaxis.minorticks_off()
        ax.set(ylabel="Times per distance of 1000 (log scale)", title=f"Push, holes at {centre:g}")
        ax.legend(fontsize=8, loc="lower right", frameon=True, framealpha=1, edgecolor="none")
    for centre, color, marker in zip(HEIGHTS, (BLUE, AQUA), "o^"):
        found = [single["Push", "Push", centre, r] for r in CIRCLES]
        d.errorbar(CIRCLES, [100 * x[4] for x in found], [100 * x[5] for x in found], fmt=marker + "-", color=color, linewidth=1.2, label=f"Holes at {centre:g}")
    d.axhline(50, color=MUTED, linewidth=1)
    d.set(ylabel="Purity in the end (%)", title="Push: the purity that follows", ylim=(45, 101))
    d.legend(fontsize=8)
    for ax in (a, b, c, d):
        ax.set_xscale("log")
        ax.set_xticks((0.25, 0.5, 1, 2, 4, 8), ("0.25", "0.5", "1", "2", "4", "8"))
        ax.xaxis.minorticks_off()
        ax.set_xlabel("Radius of the circles (log scale)")
    short = {"Push": "push", GUIDED: "guided", "Bounce": "bounce"}
    e.barh(range(len(SWAPS)), [100 * single[o][4] for o in SWAPS], xerr=[100 * single[o][5] for o in SWAPS], color=[BLUE if o[0] == "Push" else AQUA for o in SWAPS], ecolor=INK, height=0.6)
    e.axvline(50, color=MUTED, linewidth=1)
    e.set_yticks(range(len(SWAPS)), [f"{short[o[0]]} / {short[o[1]]}" for o in SWAPS])
    e.invert_yaxis()
    e.grid(axis="y", visible=False)
    e.set(xlabel="Purity in the end (%), 50 is unsorted", xlim=(0, 101), title="Holes in the corners: rule of the middle / collecting boxes")
    lines = np.array(times)
    names = list(RULES)
    for (middle, outer, centre, circle), color, marker, name in zip(dict.fromkeys(o for o, _ in CROWDS), (BLUE, AQUA, ORANGE), "o^s", ("Push, circle 2.5", "Push, circle 1", "Guided / bounce, circle 1")):
        for start in (0, 1):
            wanted = np.all(np.isclose(lines[:, :6], (names.index(middle), names.index(outer), centre, circle, 0.5, start)), axis=1)
            f.plot(lines[wanted, 6], 100 * lines[wanted, 7], marker + ("-" if start else "--"), color=color, linewidth=1.2, markersize=3, label=f"{name}, from {'sorted' if start else 'mixed'}")
    f.set(xlabel="Distance swum", ylabel="Purity of the collected swimmers (%)", title="In a crowd: 50% covered, holes in the corners", ylim=(30, 101))
    f.legend(fontsize=8, ncols=2, loc="lower right")
    save_figure(fig, path)


if __name__ == "__main__":
    main()
