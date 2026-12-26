"""Self-propelled particles: does the best run length level off when swimming dominates?"""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import mean_and_error, write_csv
from cases.common import BLUE, INK, MUTED, make_parser, plt, positive, save_figure
from cases.turning_rate import fastest_turning
from cases.wall_sliding import escapes
from simulation import WALL_X, X_MAX, step_dt

SPEEDS = (0.02, 0.04, 0.08, 0.16, 0.32, 0.64, 1.28)
RUN_LENGTHS = (8.0, 5.0, 3.2, 2.0, 1.3, 0.8, 0.5, 0.3)  # speed / turning rate
DEPTH = X_MAX - WALL_X


def step_size(speed, sigma, move, diffusion):
    """Return the diffusive step, reduced if needed so that swimmers move no more than move."""
    return min(sigma, np.sqrt(2 * diffusion * move / speed))


def mean_escape(speed, turning, sigma, particles, diffusion, seed):
    """Return the mean escape time under push, and its standard error."""
    return mean_and_error(escapes("push", speed, turning, sigma, particles, diffusion, seed)[0])


def main():
    parser = make_parser(__doc__, particles=8000)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="largest standard deviation of a diffusive step")
    parser.add_argument("--move", type=positive(float), default=0.04, help="largest distance swum in a step")
    args = parser.parse_args()
    if args.sigma > 0.1 or args.move > 0.05:
        parser.error("--sigma must be at most 0.1, and --move at most 0.05")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    # Each run has its own random stream, so results don't depend on scheduling.
    runs = [(s, k) for s in range(len(SPEEDS)) for k in range(len(RUN_LENGTHS))]
    seeds = np.random.SeedSequence(args.seed).spawn(len(runs) + 1)
    sigmas = [step_size(v, args.sigma, args.move, args.diffusion) for v in SPEEDS]
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = [
            pool.submit(mean_escape, SPEEDS[s], SPEEDS[s] / RUN_LENGTHS[k], sigmas[s], args.particles, args.diffusion, seed)
            for (s, k), seed in zip(runs, seeds)
        ]
        means, errors = np.array([job.result() for job in jobs]).reshape(len(SPEEDS), len(RUN_LENGTHS), 2).transpose(2, 0, 1)

    rng = np.random.default_rng(seeds[-1])
    speeds = np.array(SPEEDS)
    best = np.full((len(SPEEDS), 3), np.nan)
    for s, speed in enumerate(SPEEDS):
        fit = fastest_turning(speed / np.array(RUN_LENGTHS), means[s], errors[s], rng)
        if fit is not None:
            best[s] = fit
    lengths = speeds[:, None] / best[:, [0, 2, 1]]  # the slowest turning gives the longest runs
    peclet = speeds * DEPTH / args.diffusion

    print("speed  Peclet  best turning rate (68% range)    best run length      shortest time")
    for s, speed in enumerate(SPEEDS):
        k = np.argmin(means[s])
        rate, low, high = best[s]
        print(f"{speed:5g}  {peclet[s]:6.0f}  {rate:.4f} ({low:.4f} to {high:.4f})  "
              f"{lengths[s, 0]:.2f} ({lengths[s, 1]:.2f} to {lengths[s, 2]:.2f})  {means[s, k]:.1f} +/- {errors[s, k]:.1f}")
    steps = np.diff(np.log(best[:, 0])) / np.diff(np.log(speeds))
    print("Best turning rate grows between speeds as speed^p, p = " + ", ".join(f"{p:.2f}" for p in steps))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    parameters = {"particles": args.particles, "D": args.diffusion, "seed": args.seed}
    s, k = np.array(runs).T
    write_csv(
        args.output_dir / "run_length_scan.csv",
        parameters,
        {
            "speed": speeds[s], "sigma": np.array(sigmas)[s], "dt": step_dt(args.diffusion, np.array(sigmas)[s]),
            "run_length": np.array(RUN_LENGTHS)[k], "turning": speeds[s] / np.array(RUN_LENGTHS)[k],
            "escape_time": means[s, k], "escape_time_error": errors[s, k],
        },
    )
    write_csv(
        args.output_dir / "run_length_best.csv",
        parameters | {"peclet": "speed * chamber depth / D"},
        {
            "speed": speeds, "peclet": peclet,
            "best_turning": best[:, 0], "best_turning_low": best[:, 1], "best_turning_high": best[:, 2],
            "best_run_length": lengths[:, 0], "best_run_length_low": lengths[:, 1], "best_run_length_high": lengths[:, 2],
        },
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(10.5, 4.4), layout="constrained")
    # Lines darken with speed. Times are multiplied by speed to bring them together.
    for s, speed in enumerate(SPEEDS):
        shade = plt.cm.Blues(0.35 + 0.6 * s / (len(SPEEDS) - 1))
        left.errorbar(RUN_LENGTHS, speed * means[s], speed * errors[s], fmt="o-", color=shade, linewidth=1.2, markersize=4, label=f"{speed:g}")
    left.set_yscale("log")
    left.set(xlabel="Run length, speed / turning rate (log scale)", ylabel="Speed x mean escape time (log scale)", title="Escape time against run length (push)")
    left.set_yticks((30, 40, 60, 100), ("30", "40", "60", "100"))
    left.yaxis.minorticks_off()
    left.legend(title="Speed", ncols=2, fontsize=8)
    right.errorbar(speeds, lengths[:, 0], (lengths[:, 0] - lengths[:, 1], lengths[:, 2] - lengths[:, 0]), fmt="o-", color=BLUE, linewidth=1.2)
    right.axhline(DEPTH, color=MUTED, linewidth=1, linestyle="--")
    right.annotate("Chamber depth", (speeds[0], DEPTH), xytext=(0, 4), textcoords="offset points", color=MUTED)
    guide = speeds[:4]
    right.plot(guide, lengths[2, 0] * (guide / speeds[2]) ** 0.4, ":", color=INK)
    right.annotate("Turning rate ~ speed^0.6", (guide[-1], lengths[2, 0] * 2**0.4), xytext=(-8, 0), textcoords="offset points", color=INK, ha="right")
    right.set(xlabel="Speed (log scale)", ylabel="Run length", ylim=(0, 3.4), title="Run length that gives the fastest escape")
    for ax, ticks in ((left, RUN_LENGTHS), (right, SPEEDS)):
        ax.set_xscale("log")
        ax.set_xticks(ticks, [f"{x:g}" for x in ticks])
        ax.xaxis.minorticks_off()
    save_figure(fig, args.output_dir / "run_length.png")


if __name__ == "__main__":
    main()
