"""Self-propelled particles: the turning rate that gives the fastest escape, for two wall rules."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.self_propelled import escape_times
from simulation import MAX_SIGMA, step_dt

SPEEDS = (0.02, 0.04, 0.08, 0.16)
TURNINGS = (0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5)
RULES = ("push", "bounce")
FLAT = 0.1  # the slowest turners must take this much longer for a clear optimum


def fastest_turning(turnings, means, errors, rng, resamples=2000):
    """Return the turning rate with the shortest escape time, and its 68% range.

    Fits a parabola to log(time) against log(turning rate) through the lowest point
    and up to two neighbours on each side, then repeats this with the times varied
    within their errors. Returns None without a clear optimum: if the lowest point is
    at an end of the scan, or slower turning makes hardly any difference.
    """
    lowest = int(np.argmin(means))
    if lowest in (0, len(means) - 1) or means[0] < (1 + FLAT) * means[lowest]:
        return None
    window = slice(max(0, lowest - 2), lowest + 3)
    x = np.log(turnings[window])
    y, y_error = np.log(means[window]), (errors / means)[window]

    def vertex(values):
        curve, slope, _ = np.polyfit(x, values, 2, w=1 / y_error)
        # Without a minimum inside the window, the best estimate is its lower end.
        if curve <= 0:
            return x[np.argmin(values)]
        return np.clip(-slope / (2 * curve), x[0], x[-1])

    varied = [vertex(rng.normal(y, y_error)) for _ in range(resamples)]
    return np.exp([vertex(y), *np.percentile(varied, [16, 84])])


def scan(particles, sigma, diffusion, seed):
    """Return mean escape times and errors, both shape (rule, speed, turning rate)."""
    # Each run has its own random stream, so results don't depend on scheduling.
    shape = (len(RULES), len(SPEEDS), len(TURNINGS))
    seeds = np.random.SeedSequence(seed).spawn(int(np.prod(shape)))
    runs = list(zip(np.ndindex(shape), seeds))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        # Slow swimmers take longest, so start them first.
        jobs = {
            k: pool.submit(escape_times, SPEEDS[k[1]], TURNINGS[k[2]], sigma, particles, diffusion, s, k[0] == 1)
            for k, s in sorted(runs, key=lambda run: run[0][1])
        }
        means, errors = np.empty(shape), np.empty(shape)
        for k, job in jobs.items():
            means[k], errors[k] = mean_and_error(job.result())
    return means, errors


def main():
    parser = make_parser(__doc__, particles=8000)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step")
    args = parser.parse_args()
    dt = step_dt(args.diffusion, args.sigma)
    if args.sigma > MAX_SIGMA or max(TURNINGS) * dt > 0.2 or max(SPEEDS) * dt > args.sigma:
        parser.error("--sigma is too large for this diffusion constant")
    if args.particles < 2:
        parser.error("--particles must be at least 2")

    means, errors = scan(args.particles, args.sigma, args.diffusion, args.seed)

    turnings = np.array(TURNINGS)
    rng = np.random.default_rng(args.seed)
    print("rule    speed  fastest turning rate (68% range)  run length  shortest mean time")
    for r, rule in enumerate(RULES):
        for s, speed in enumerate(SPEEDS):
            best = fastest_turning(turnings, means[r, s], errors[r, s], rng)
            k = np.argmin(means[r, s])
            time = f"{means[r, s, k]:.0f} +/- {errors[r, s, k]:.0f}"
            if best is None:
                print(f"{rule:6}  {speed:5g}  {'no clear optimum':42}  {time}")
            else:
                rate, low, high = best
                fastest = f"{rate:.4f} ({low:.4f} to {high:.4f})"
                print(f"{rule:6}  {speed:5g}  {fastest:31}  {speed / rate:9.2f}  {time}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    parameters = {"particles": args.particles, "D": args.diffusion, "sigma": args.sigma, "dt": dt, "seed": args.seed}
    r, s, k = np.indices(means.shape).reshape(3, -1)
    write_csv(
        args.output_dir / "turning_rate.csv",
        parameters | {"bounce": "0 = walls only stop swimmers, 1 = walls turn them away"},
        {
            "bounce": r,
            "speed": np.array(SPEEDS)[s],
            "turning": turnings[k],
            "escape_time": means.ravel(),
            "escape_time_error": errors.ravel(),
        },
    )

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), layout="constrained", sharey=True)
    titles = ("Walls only stop swimmers (push)", "Walls turn swimmers away (bounce)")
    for r, (ax, title) in enumerate(zip(axes, titles)):
        for s, (color, marker) in enumerate(zip((BLUE, ORANGE, AQUA, INK), "os^D")):
            ax.errorbar(
                turnings, means[r, s], errors[r, s], fmt=marker + "-", color=color, linewidth=1.2, label=f"Speed {SPEEDS[s]:g}"
            )
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set(xlabel="Turning rate (log scale)", title=title)
    axes[0].set_ylabel("Mean escape time (log scale)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=len(SPEEDS))
    save_figure(fig, args.output_dir / "turning_rate.png")


if __name__ == "__main__":
    main()
