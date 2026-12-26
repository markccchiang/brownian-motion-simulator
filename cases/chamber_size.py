"""Self-propelled particles: escape time against the height and depth of the chamber."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import bouncing_escape_time, escape_time, mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_escape import GUIDED, RULES
from cases.wall_sliding import escapes, share_along_wall
from simulation import GATE, MAX_SIGMA, WALL_X, X_MAX, X_MIN, Y_MAX, Y_MIN, step_dt

DEPTH, HEIGHT = X_MAX - WALL_X, Y_MAX - Y_MIN
HEIGHTS = (2.0, 4.0, 8.0, 16.0)  # length of the dividing wall
DEPTHS = (1.5, 3.0, 6.0, 12.0)  # distance from the dividing wall to the far wall
TURNINGS = (0.005, 0.05)


def chamber(depth, height):
    """Return the outer walls of a box whose right chamber has this size."""
    return (X_MIN, WALL_X + depth, -height / 2, height / 2)


def chamber_escape(rule, speed, turning, depth, height, sigma, particles, diffusion, seed):
    """Return the mean escape time, the share arriving along the wall, and their errors."""
    times, entries = escapes(rule, speed, turning, sigma, particles, diffusion, seed, GATE, chamber(depth, height))
    return *mean_and_error(times), *share_along_wall(entries)


def bounce_estimate(depth, height, speed, diffusion):
    """Estimate the escape time under bounce by adding the rates of swimming and diffusion."""
    width = GATE[1] - GATE[0]
    swimming = bouncing_escape_time(width, depth * height, speed)
    return 1 / (1 / swimming + 1 / escape_time(width, depth, height, diffusion))


def growth(sizes, times):
    """Return the power p in time ~ size^p between the ends of a scan, and its error."""
    span = np.log(sizes[-1] / sizes[0])
    ends = times[[0, -1]]
    return np.log(ends[1, 0] / ends[0, 0]) / span, np.hypot(*(ends[:, 1] / ends[:, 0])) / span


def main():
    parser = make_parser(__doc__, particles=2500)
    parser.add_argument("--speed", type=positive(float), default=0.08, help="swimming speed")
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step")
    args = parser.parse_args()
    dt = step_dt(args.diffusion, args.sigma)
    if args.sigma > MAX_SIGMA or max(TURNINGS) * dt > 0.2 or args.speed * dt > args.sigma:
        parser.error("--sigma is too large for this diffusion constant or speed")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    # Each run has its own random stream, so results don't depend on scheduling.
    sizes = list(dict.fromkeys([(DEPTH, h) for h in HEIGHTS] + [(d, HEIGHT) for d in DEPTHS]))
    runs = [(r, args.speed, t, *size) for r in RULES for t in TURNINGS for size in sizes]
    seeds = dict(zip(runs, np.random.SeedSequence(args.seed).spawn(len(runs))))
    # The largest chambers take longest, and guided swimmers are quickest.
    order = sorted(runs, key=lambda run: (run[0] == GUIDED, -run[3] * run[4]))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = {k: pool.submit(chamber_escape, *k, args.sigma, args.particles, args.diffusion, seeds[k]) for k in order}
        found = {k: job.result() for k, job in jobs.items()}

    def table(chambers):
        """Return results with shape (rule, turning rate, chamber, 4)."""
        return np.array([[[found[r, args.speed, t, *c] for c in chambers] for t in TURNINGS] for r in RULES])

    scans = {
        "height": (np.array(HEIGHTS), table([(DEPTH, h) for h in HEIGHTS])),
        "depth": (np.array(DEPTHS), table([(d, HEIGHT) for d in DEPTHS])),
    }
    for name, (values, results) in scans.items():
        estimate = [bounce_estimate(*c, args.speed, args.diffusion) for c in
                    ([(DEPTH, v) for v in values] if name == "height" else [(v, HEIGHT) for v in values])]
        print(f"Mean escape time against chamber {name}, and share arriving along the dividing wall")
        for k, turning in enumerate(TURNINGS):
            print(f"turning rate {turning:g}")
            for r, rule in enumerate(RULES):
                cells = "  ".join(f"{v:4g}: {m:5.0f} +/- {e:3.0f} ({share:.2f})" for v, (m, e, share, _) in zip(values, results[r, k]))
                power, error = growth(values, results[r, k])
                print(f"  {rule:26}  {cells}  grows as {name}^({power:.2f} +/- {error:.2f})")
        print(f"  {'bounce, estimate':26}  " + "  ".join(f"{v:4g}: {t:5.0f}" for v, t in zip(values, estimate)))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = np.array([(RULES.index(r), t, d, h, *found[r, v, t, d, h]) for r, v, t, d, h in runs])
    write_csv(
        args.output_dir / "chamber_size.csv",
        {
            "particles": args.particles, "D": args.diffusion, "speed": args.speed, "sigma": args.sigma, "seed": args.seed,
            "rule": "0 = push, 1 = bounce, 2 = push on the dividing wall and bounce off the others (guided)",
        },
        dict(zip(
            ("rule", "turning", "depth", "height", "escape_time", "escape_time_error", "along_wall_share", "along_wall_share_error"),
            rows.T,
        )),
    )

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.6), layout="constrained", sharey=True)
    labels = ("Push", "Bounce", "Push on dividing wall only")
    titles = {"height": "Longer dividing wall (chamber 3 deep)", "depth": "Deeper chamber (dividing wall 4 long)"}
    for ax, (name, (values, results)) in zip(axes, scans.items()):
        for row, label, color, marker in zip(results[:, 0], labels, (BLUE, ORANGE, AQUA), "os^"):
            ax.errorbar(values, row[:, 0], row[:, 1], fmt=marker + "-", color=color, linewidth=1.2, label=label)
        s = np.geomspace(values[0], values[-1], 100)
        size = (DEPTH, s) if name == "height" else (s, HEIGHT)
        ax.plot(s, bounce_estimate(*size, args.speed, args.diffusion), ":", color=INK, linewidth=1.5, label="Bounce, estimate")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xticks(values, [f"{v:g}" for v in values])
        ax.xaxis.minorticks_off()
        ax.set(xlabel=f"Chamber {name} (log scale)", title=titles[name])
    axes[0].set_ylabel(f"Mean escape time, turning rate {TURNINGS[0]:g} (log scale)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=4)
    save_figure(fig, args.output_dir / "chamber_size.png")


if __name__ == "__main__":
    main()
