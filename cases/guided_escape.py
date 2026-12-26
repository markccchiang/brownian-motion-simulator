"""Self-propelled particles: how much walls that guide them speed up escape, against gate width."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import bouncing_escape_time, escape_time, mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.wall_sliding import escapes
from simulation import MAX_SIGMA, WALL_X, X_MAX, Y_MAX, Y_MIN, step_dt

LENGTH, HEIGHT = X_MAX - WALL_X, Y_MAX - Y_MIN
WIDTHS = (0.1, 0.2, 0.4, 0.8, 1.6)
TURNINGS = (0.005, 0.02, 0.05, 0.2)
GUIDED = "push on dividing wall only"
RULES = ("push", "bounce", GUIDED)
# Narrow gates need smaller steps: gates up to this wide use half the step size.
NARROW = 0.2


def step_size(width, sigma):
    """Return the step size to use for a gate."""
    return sigma / 2 if width <= NARROW else sigma


def mean_escape(rule, speed, turning, width, sigma, particles, diffusion, seed):
    """Return the mean escape time through a centred gate, and its standard error."""
    gate = (-width / 2, width / 2)
    times, _ = escapes(rule, speed, turning, sigma, particles, diffusion, seed, gate)
    return mean_and_error(times)


def bounce_estimate(width, speed, diffusion):
    """Estimate the escape time under bounce by adding the rates of swimming and diffusion.

    Meant for slow turners, whose runs are longer than the chamber.
    """
    swimming = bouncing_escape_time(width, LENGTH * HEIGHT, speed)
    return 1 / (1 / swimming + 1 / escape_time(width, LENGTH, HEIGHT, diffusion))


def ratio(top, bottom):
    """Return the ratio of two (value, error) pairs along the last axis, and its error."""
    value = top[..., 0] / bottom[..., 0]
    return value, value * np.hypot(top[..., 1] / top[..., 0], bottom[..., 1] / bottom[..., 0])


def faster(a, b):
    """Return, entry by entry, the (value, error) pair with the smaller value."""
    return np.where(a[..., :1] <= b[..., :1], a, b)


def main():
    parser = make_parser(__doc__, particles=2500)
    parser.add_argument("--speed", type=positive(float), default=0.08, help="swimming speed")
    parser.add_argument(
        "--sigma", type=positive(float), default=0.05,
        help=f"standard deviation of a diffusive step (halved for gates up to {NARROW:g} wide)",
    )
    args = parser.parse_args()
    dt = step_dt(args.diffusion, args.sigma)
    if args.sigma > MAX_SIGMA or max(TURNINGS) * dt > 0.2 or args.speed * dt > args.sigma:
        parser.error("--sigma is too large for this diffusion constant or speed")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    # Each run has its own random stream, so results don't depend on scheduling.
    # Without swimming, the turning rate and the wall rule make no difference.
    runs = [(r, args.speed, t, w) for r in RULES for t in TURNINGS for w in WIDTHS]
    runs += [("push", 0.0, TURNINGS[0], w) for w in WIDTHS]
    seeds = np.random.SeedSequence(args.seed).spawn(len(runs))
    # Start the longest runs first: narrow gates, no swimming, then bounce.
    order = sorted(range(len(runs)), key=lambda k: (runs[k][3], runs[k][1], RULES.index(runs[k][0]) != 1))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = {
            k: pool.submit(
                mean_escape, *runs[k], step_size(runs[k][3], args.sigma), args.particles, args.diffusion, seeds[k]
            )
            for k in order
        }
        results = np.array([jobs[k].result() for k in range(len(runs))])
    swimming = len(runs) - len(WIDTHS)
    times = results[:swimming].reshape(len(RULES), len(TURNINGS), len(WIDTHS), 2)
    still = results[swimming:]

    push, bounce, guided = times
    widths = np.array(WIDTHS)
    over_bounce, over_bounce_error = ratio(bounce, guided)
    over_best, over_best_error = ratio(faster(push, bounce), guided)
    estimate = bounce_estimate(widths, args.speed, args.diffusion)

    print("Mean escape time")
    print("width  turning  " + "  ".join(f"{rule:>26}" for rule in RULES) + "  guided is faster than bounce, best of both")
    for j, width in enumerate(WIDTHS):
        for k, turning in enumerate(TURNINGS):
            row = "  ".join(f"{f'{m:.0f} +/- {e:.0f}':>26}" for m, e in times[:, k, j])
            print(f"{width:5g}  {turning:7g}  {row}  {over_bounce[k, j]:5.2f} +/- {over_bounce_error[k, j]:.2f}"
                  f"  {over_best[k, j]:5.2f} +/- {over_best_error[k, j]:.2f}")
    print("width  no swimming      bounce estimate")
    for width, (m, e), b in zip(WIDTHS, still, estimate):
        print(f"{width:5g}  {m:5.0f} +/- {e:3.0f}  {b:15.0f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    k, j = (index.ravel() for index in np.indices((len(TURNINGS), len(WIDTHS))))
    write_csv(
        args.output_dir / "guided_escape.csv",
        {
            "particles": args.particles,
            "D": args.diffusion,
            "speed": args.speed,
            "seed": args.seed,
            "guided": "swimmers push along the dividing wall and bounce off the outer walls",
        },
        {
            "turning": np.array(TURNINGS)[k],
            "width": widths[j],
            "sigma": [step_size(w, args.sigma) for w in widths[j]],
            "push_time": push[k, j, 0],
            "push_time_error": push[k, j, 1],
            "bounce_time": bounce[k, j, 0],
            "bounce_time_error": bounce[k, j, 1],
            "guided_time": guided[k, j, 0],
            "guided_time_error": guided[k, j, 1],
            "no_swimming_time": still[j, 0],
            "no_swimming_time_error": still[j, 1],
            "bounce_estimate": estimate[j],
        },
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
    w = np.geomspace(WIDTHS[0], WIDTHS[-1], 100)
    left.plot(w, bounce_estimate(w, args.speed, args.diffusion), ":", color=INK, linewidth=1.5, label="Bounce, estimate")
    left.errorbar(widths, *still.T, fmt="D--", color=MUTED, linewidth=1.2, label="No swimming")
    labels = ("Push", "Bounce", "Push on dividing wall only")
    for table, label, color, marker in zip(times, labels, (BLUE, ORANGE, AQUA), "os^"):
        left.errorbar(widths, *table[0].T, fmt=marker + "-", color=color, linewidth=1.2, label=label)
    left.set(ylabel="Mean escape time (log scale)", ylim=(50, None), title=f"Slow turners (turning rate {TURNINGS[0]:g})")
    left.set_yscale("log")
    left.legend(fontsize=8, loc="lower left", ncols=2)

    # Darker lines turn more slowly.
    for k, (turning, color) in enumerate(zip(TURNINGS, ("#0f3d78", "#257de0", "#6ba8ec", "#a3c8f3"))):
        right.errorbar(widths, over_best[k], over_best_error[k], fmt="o-", color=color, linewidth=1.5, label=f"{turning:g}")
    right.axhline(1, color=MUTED, linewidth=1, linestyle="--")
    right.set(ylabel="Times faster", ylim=(0, None), title="Pushing on the dividing wall only, against the faster plain rule")
    right.legend(title="Turning rate")
    for ax in (left, right):
        ax.set_xscale("log")
        ax.set_xticks(WIDTHS, [f"{x:g}" for x in WIDTHS])
        ax.minorticks_off()
        ax.set_xlabel("Gate width (log scale)")
    save_figure(fig, args.output_dir / "guided_escape.png")


if __name__ == "__main__":
    main()
