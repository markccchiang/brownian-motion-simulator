"""Sorting swimmers by the direction they turn when their circles have different sizes."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.crowded_swimmers import RADIUS
from cases.sorting_chain import CORNER, chain, sorted_by_exit
from cases.sorting_crowd import ALL, sorter, summary
from cases.sorting_swimmers import GUIDED

BOXES = 3
RADII = 2.0 ** np.arange(-4, 4.5, 0.5)  # single sizes, from which the mixtures are predicted
SPREADS = (0.0, 0.25, 0.5, 0.75, 1.0, 1.5)  # standard deviation of the logarithm of the radius
MIXTURES = tuple((1.0, s) for s in SPREADS) + tuple((m, s) for m in (0.5, 2.0) for s in (0.5, 1.0))  # median radius, spread
COVERAGES = (0.3, 0.5)  # share of the floor of the first box, in a crowd
CROWDS = tuple((c, s) for c in COVERAGES for s in (0.0, 0.5, 1.0))
PARTS = 4  # runs per size or mixture
CROWD_PARTS = 2


def mixture(median, spread, boxes, run_length, sigma, particles, diffusion, seed):
    """Return the radii of the circles, times and exits of clockwise swimmers that don't meet, in boxes with two exits."""
    radii, run = np.random.SeedSequence(seed).spawn(2) if isinstance(seed, int) else seed.spawn(2)
    circle = median * np.exp(np.random.default_rng(radii).normal(scale=spread, size=particles))
    return circle, *chain(GUIDED, CORNER, -circle, boxes, True, run_length, sigma, diffusion, run)


def average(radii, shares, median, spread):
    """Return the mean of shares, known at these radii, over radii with this median and this spread of their logarithm.

    Between the known radii the shares are interpolated along the logarithm, and beyond them they are taken as constant.
    """
    z = np.linspace(-6, 6, 2401)
    weights = np.exp(-(z**2) / 2)
    return np.average(np.interp(np.log(median) + spread * z, np.log(radii), shares), weights=weights)


def predicted(radii, right, wrong, median, spread):
    """Return the share kept, that of the other kind behind the same doors, and the purity of a mixture, from those of single sizes."""
    kept, other = (average(radii, shares, median, spread) for shares in (right, wrong))
    return kept, other, kept / (kept + other)


def main():
    parser = make_parser(__doc__, particles=4000)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step, without collisions")
    parser.add_argument("--crowd-sigma", type=positive(float), default=0.175, help="the same with collisions, / radius of the swimmers")
    parser.add_argument("--crowd", type=positive(int), default=300, help="swimmers in the first boxes of each run with collisions")
    parser.add_argument("--distance", type=positive(float), default=250.0, help="distance that each swims in a run with collisions")
    parser.add_argument("--run-length", type=positive(float), default=25.0, help="speed / turning rate")
    args = parser.parse_args()
    if args.sigma > 0.05 or args.crowd_sigma > 0.35:
        parser.error("--sigma must be at most 0.05 and --crowd-sigma at most 0.35")
    if args.particles < 100 or args.crowd < 100 or args.distance < 100:
        parser.error("--particles, --crowd and --distance must be at least 100")

    options = [(float(r), 0.0) for r in RADII] + list(MIXTURES)
    seeds = iter(np.random.SeedSequence(args.seed).spawn(CROWD_PARTS * len(CROWDS) + PARTS * len(options)))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        # The crowds take longest and start first.
        crowds = [[pool.submit(sorter, GUIDED, CORNER, 1.0, coverage, ALL, BOXES, args.run_length, args.distance, args.crowd_sigma * RADIUS,
                               args.crowd, args.diffusion, next(seeds), spread=spread) for _ in range(CROWD_PARTS)] for coverage, spread in CROWDS]
        jobs = [[pool.submit(mixture, *o, BOXES, args.run_length, args.sigma, args.particles, args.diffusion, next(seeds)) for _ in range(PARTS)] for o in options]
        runs = [[np.concatenate(part) for part in zip(*(job.result() for job in parts))] for parts in jobs]
        crowds = [[job.result() for job in parts] for parts in crowds]

    found = np.array([sorted_by_exit(times, exits) for _, times, exits in runs])
    single, mixed = found[:len(RADII)], found[len(RADII):]
    rows = []
    print("Circles of one size, guided, exits in the corners")
    for radius, row in zip(RADII, single):
        print(f"  radius {radius:6.3f}: pure " + ", ".join(f"{p:7.2%}" for p in row[:, 2]) + "  kept " + ", ".join(f"{k:6.1%}" for k in row[:, 0])
              + f"  speed x time in the first box {row[0, 4]:5.1f}")
    print("Mixed sizes, against the average over single sizes")
    for (median, spread), row in zip(MIXTURES, mixed):
        for k in range(BOXES):
            theory = predicted(RADII, single[:, k, 0], single[:, k, 1], median, spread)
            rows.append((median, spread, 0.0, k + 1, *row[k, :4], theory[0], theory[2]))
            print(f"  median {median:3g}, spread {spread:4g}, boxes {k + 1}: kept {row[k, 0]:6.1%} (predicted {theory[0]:6.1%})"
                  f"  pure {row[k, 2]:7.2%} +/- {row[k, 3]:.2%} (predicted {theory[2]:7.2%})")
    print("Which sizes spoil it: median 1, spread 1, two boxes")
    circle, times, exits = runs[len(RADII) + MIXTURES.index((1.0, 1.0))]
    wrong = np.all(exits[:, :2] == -1, axis=1)
    for low, high in ((0, 2), (2, np.inf)):
        inside = (circle >= low) & (circle < high)
        print(f"  radius {low:g} to {high:g}: {inside.mean():6.1%} of the swimmers, {wrong[inside].sum() / wrong.sum():6.1%} of the wrong ones")
    print("In a crowd, median 1")
    crowd = {}
    for (coverage, spread), parts in zip(CROWDS, crowds):
        table = summary(np.concatenate([p[0] for p in parts]), np.mean([p[1] for p in parts], axis=0), sum(p[2] for p in parts))
        crowd[coverage, spread] = table
        for k, row in enumerate(table):
            rows.append((1.0, spread, coverage, k + 1, row[0], row[2], row[4], row[5], np.nan, np.nan))
            print(f"  {coverage:.0%} covered, spread {spread:3g}, boxes {k + 1}: kept {row[0]:6.1%} +/- {row[1]:.1%}  pure {row[4]:7.2%} +/- {row[5]:.2%}  flow {row[7]:.2f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {"rule": "guided (bounce elsewhere), exits in the corners", "D": args.diffusion, "run length": args.run_length, "seed": args.seed}
    alone = {"particles": PARTS * args.particles, "sigma": args.sigma}
    write_csv(
        args.output_dir / "sorting_sizes_single.csv", shared | alone,
        {"circle_radius": np.repeat(RADII, BOXES), "boxes": np.tile(np.arange(1, BOXES + 1), len(RADII))}
        | dict(zip(("kept", "other_kind", "purity", "purity_error", "speed_x_time", "time_error"), single.reshape(-1, 6).T)),
    )
    write_csv(
        args.output_dir / "sorting_sizes_mixed.csv",
        shared | alone | {"with collisions": f"{CROWD_PARTS} x {args.crowd} swimmers in first boxes, distance {args.distance:g}, sigma / radius {args.crowd_sigma:g}"},
        dict(zip(("median_radius", "spread", "coverage", "boxes", "kept", "other_kind", "purity", "purity_error", "predicted_kept", "predicted_purity"), np.array(rows).T)),
    )

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    styles = tuple(zip(range(BOXES), (INK, ORANGE, BLUE), "Dso", ("1 box", "2 boxes", "3 boxes")))
    fine = np.linspace(0, SPREADS[-1], 61)
    medians = np.geomspace(0.125, 4, 61)
    for k, color, marker, label in styles:
        part = single[:, k]
        a.errorbar(RADII, 100 * (1 - part[:, 2]), 100 * part[:, 3], fmt=marker + "-", color=color, linewidth=1.2, label=label)
        part = mixed[:len(SPREADS), k]
        b.errorbar(SPREADS, 100 * (1 - part[:, 2]), 100 * part[:, 3], fmt=marker, color=color, label=label)
        b.plot(fine, [100 * (1 - predicted(RADII, single[:, k, 0], single[:, k, 1], 1.0, s)[2]) for s in fine], color=color, linewidth=1.2)
    a.set_xscale("log")
    a.set(xlabel="Radius of the circle (log scale)", title="Circles of one size")
    b.set(xlabel="Spread of the radii (standard deviation of the logarithm)", title="Mixed sizes, median 1 (lines: average over single sizes)")
    for spread, color in zip((0.0, 0.5, 1.0), (INK, ORANGE, BLUE)):
        c.plot(medians, [100 * (1 - predicted(RADII, single[:, 1, 0], single[:, 1, 1], m, spread)[2]) for m in medians], color=color, linewidth=1.2, label=f"Spread {spread:g}")
        for (m, s), row in zip(MIXTURES, mixed):
            if s == spread:
                c.errorbar(m, 100 * (1 - row[1, 2]), 100 * row[1, 3], fmt="o", color=color)
    c.set_xscale("log")
    c.set(xlabel="Median radius (log scale)", title="Two boxes (points: simulated mixtures)")
    for coverage, color, marker in zip((0.0, *COVERAGES), (AQUA, ORANGE, BLUE), "^so"):
        part = np.array([mixed[MIXTURES.index((1.0, s)), 1, 2:4] if not coverage else crowd[coverage, s][1, 4:6] for s in (0.0, 0.5, 1.0)])
        d.errorbar((0, 0.5, 1), 100 * (1 - part[:, 0]), 100 * part[:, 1], fmt=marker + "-", color=color, linewidth=1.2,
                   label=f"{coverage:.0%} of the first box covered" if coverage else "Swimmers that don't meet")
    d.set(xlabel="Spread of the radii (standard deviation of the logarithm)", title="Two boxes, in a crowd, median 1")
    for ax in (a, b, c, d):
        ax.set_yscale("log")
        ax.set_ylim(0.005, 70)
        ax.set_yticks((0.01, 0.1, 1, 10, 50), ("0.01", "0.1", "1", "10", "50"))
        ax.yaxis.minorticks_off()
        ax.set_ylabel("Wrong kind among those through (%, log scale)")
        ax.legend(fontsize=8)
    for ax in (c, d):
        ax.set_ylim(0.1, 70)
    for ax in (a, c):
        ticks = [t for t in (0.0625, 0.125, 0.25, 0.5, 1, 2, 4, 8, 16) if ax is a or 0.125 <= t <= 4]
        ax.set_xticks(ticks, [f"{t:g}" for t in ticks])
        ax.xaxis.minorticks_off()
    save_figure(fig, args.output_dir / "sorting_sizes.png")


if __name__ == "__main__":
    main()
