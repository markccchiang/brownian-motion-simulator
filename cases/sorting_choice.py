"""Which sorter when: puts the saved results of the sorting studies side by side, and measures how soon closed devices settle."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_checks import RULES
from cases.sorting_chain import CORNER
from cases.sorting_crowd import NONE
from cases.sorting_holes import LOOK, purity
from cases.sorting_swimmers import GUIDED
from cases.sorting_why import follow

PUSH_ID, GUIDED_ID = 0, 3
# Rule of the middle box, rule of the collecting boxes, height of the holes, circle radius
CLOSED = (("Push", "Push", 1.0, 2.5), ("Push", "Push", CORNER, 2.5), ("Push", "Push", CORNER, 1.0), (GUIDED, "Bounce", CORNER, 1.0))
NAMES = ("Push, holes at 1, circle 2.5", "Push, corners, circle 2.5", "Push, corners, circle 1", "Guided / bounce, corners, circle 1")


def load(path):
    """Return the columns of a CSV file written by write_csv."""
    lines = [line for line in path.read_text().splitlines() if not line.startswith("#")]
    values = np.array([[float(x) for x in line.split(",")] for line in lines[1:]])
    return dict(zip(lines[0].split(","), values.T))


def pick(table, **wanted):
    """Return the rows of a table in which each of these columns has this value."""
    keep = np.all([np.isclose(table[name], value) for name, value in wanted.items()], axis=0)
    return {name: column[keep] for name, column in table.items()}


def main():
    parser = make_parser(__doc__, particles=4000)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step")
    parser.add_argument("--distance", type=positive(float), default=800.0, help="distance that each swimmer swims")
    parser.add_argument("--results", type=type(parser.get_default("output_dir")), default=parser.get_default("output_dir"), help="folder with the saved results of the sorting studies")
    args = parser.parse_args()
    if args.sigma > 0.05:
        parser.error("--sigma must be at most 0.05")

    seeds = np.random.SeedSequence(args.seed).spawn(len(CLOSED))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = [pool.submit(follow, *o, 0.1, NONE, 0, 25.0, args.distance, args.sigma, args.particles, args.diffusion, s) for o, s in zip(CLOSED, seeds)]
        curves = [purity(job.result()[0]) for job in jobs]
    looks = LOOK * np.arange(1, len(curves[0][0]) + 1)
    rows = []
    names = list(RULES)
    print("Closed devices without collisions, from mixed swimmers: purity of the collected ones")
    for o, name, (right, wrong, pure) in zip(CLOSED, NAMES, curves):
        rows += [(names.index(o[0]), names.index(o[1]), *o[2:], *values) for values in zip(looks, right, wrong, pure)]
        print(f"  {name}: " + ", ".join(f"{pure[np.argmin(abs(looks - x))]:.1%} after {x}" for x in (50, 100, 200, 400, 800) if x <= args.distance) + f"; collected {right[-1] + wrong[-1]:.0%}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.output_dir / "sorting_choice.csv", {"particles": args.particles, "D": args.diffusion, "run length": 25.0, "sigma": args.sigma, "seed": args.seed,
              "rules": ", ".join(f"{i} = {rule.lower()}" for i, rule in enumerate(names))},
              dict(zip(("middle_rule", "collecting_rule", "hole_height", "circle_radius", "distance", "right", "wrong", "purity"), np.array(rows).T)))
    draw(args.results, looks, curves, args.output_dir / "sorting_choice.png")


def draw(results, looks, curves, path):
    """Draw the purity against the size of the circles, the crowd and the distance swum."""
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(17, 5.2), layout="constrained")
    single = pick(load(results / "sorting_sizes_single.csv"), boxes=2)
    a.plot(single["circle_radius"], 100 * single["purity"], "o-", color=BLUE, linewidth=1.2, label="Open: two guided boxes")
    why = load(results / "sorting_why.csv")
    for height, color, marker, name in ((CORNER, AQUA, "^", "Closed: push, holes in the corners"), (1.0, ORANGE, "s", "Closed: push, holes at 1")):
        found = pick(why, middle_rule=PUSH_ID, collecting_rule=PUSH_ID, hole_height=height)
        a.plot(found["circle_radius"], 100 * found["purity"], marker + "-", color=color, linewidth=1.2, label=name)
    a.set_xscale("log")
    a.set_xticks((0.0625, 0.25, 1, 4, 16), ("0.06", "0.25", "1", "4", "16"))
    a.xaxis.minorticks_off()
    a.set(xlabel="Radius of the circles (log scale)", ylabel="Purity (%)", ylim=(50, 101), title="Swimmers that don't meet")
    a.legend(fontsize=9, loc="lower center")

    crowd = pick(load(results / "sorting_crowd.csv"), boxes=2, collisions=0, rule=GUIDED_ID, exit_height=CORNER, circle_radius=1)
    order = np.argsort(crowd["coverage"])
    b.errorbar(100 * crowd["coverage"][order], 100 * crowd["purity"][order], 100 * crowd["purity_error"][order], fmt="o-", color=BLUE, linewidth=1.2, label="Open: two guided boxes, circle 1")
    old = pick(load(results / "sorting_holes.csv"), rule=PUSH_ID, hole_height=1, circle_radius=2.5, collisions=0, hole_width=0.4)
    b.errorbar(100 * old["coverage"], 100 * old["purity"], 100 * old["purity_error"], fmt="s-", color=ORANGE, linewidth=1.2, label="Closed: push, holes at 1, circle 2.5")
    new = load(results / "sorting_why_crowd.csv")
    for middle, circle, color, shift, name in ((PUSH_ID, 2.5, AQUA, -0.6, "Closed: push, corners, circle 2.5 (range)"), (GUIDED_ID, 1, INK, 0.6, "Closed: guided / bounce, circle 1 (range)")):
        found = pick(new, middle_rule=middle, circle_radius=circle)
        ends = 100 * found["from_mixed"], 100 * found["from_sorted"]
        b.errorbar(100 * found["coverage"] + shift, sum(ends) / 2, (ends[1] - ends[0]) / 2, fmt="none", color=color, linewidth=3, capsize=4, label=name)
    b.set(xlabel="Floor covered (%)", ylabel="Purity (%)", ylim=(50, 101), title="In a crowd")
    b.legend(fontsize=9, loc="lower left")

    for (_, _, pure), color, style, name in zip(curves, (ORANGE, AQUA, AQUA, INK), ("-", "-", "--", "-"), NAMES):
        c.plot(looks, 100 * pure, style, color=color, linewidth=1.5, label=name)
    c.set(xlabel="Distance swum", ylabel="Purity of the collected swimmers (%)", ylim=(50, 101), title="Closed devices, swimmers that don't meet, from mixed")
    c.legend(fontsize=9, loc="lower right")
    save_figure(fig, path)


if __name__ == "__main__":
    main()
