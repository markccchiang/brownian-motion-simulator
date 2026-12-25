"""Harmonic trap (Ornstein-Uhlenbeck process): the position variance settles to kT / k."""

import numpy as np

from analysis import mean_and_error, trap_variance, write_csv
from cases.common import BLUE, INK, make_parser, plt, positive, save_figure
from simulation import step_sigma, trap_step


def run(particles, steps, dt, x0, rate, diffusion, seed):
    """Return times and positions, shape (time, particle)."""
    rng = np.random.default_rng(seed)
    sigma = step_sigma(diffusion, dt)
    paths = [np.full(particles, float(x0))]
    for _ in range(steps):
        paths.append(trap_step(paths[-1], rate, dt, sigma, rng))
    return dt * np.arange(steps + 1), np.array(paths)


def variance_and_error(x):
    """Return the variance over particles at each time and its standard error."""
    return mean_and_error((x - x.mean(axis=1, keepdims=True)) ** 2, axis=1)


def main():
    parser = make_parser(__doc__, particles=10000)
    parser.add_argument("--rate", type=positive(float), default=0.01, help="trap stiffness over friction, k / gamma")
    parser.add_argument("--x0", type=float, default=2.0, help="starting position")
    parser.add_argument("--steps", type=positive(int), default=500, help="number of time steps")
    parser.add_argument("--dt", type=positive(float), default=1.0, help="time step")
    args = parser.parse_args()
    if args.rate * args.dt > 0.2:
        parser.error("--rate times --dt must be at most 0.2 for the steps to be accurate")

    t, x = run(args.particles, args.steps, args.dt, args.x0, args.rate, args.diffusion, args.seed)
    mean, mean_error = mean_and_error(x, axis=1)
    variance, variance_error = variance_and_error(x)
    mean_theory = args.x0 * np.exp(-args.rate * t)
    variance_theory = trap_variance(t, args.rate, args.diffusion)
    print(
        f"Variance at t = {t[-1]:g}: {variance[-1]:.4f} +/- {variance_error[-1]:.4f} "
        f"(theory {variance_theory[-1]:.4f}, limit kT / k = {args.diffusion / args.rate:.4f})"
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(
        args.output_dir / "harmonic_trap.csv",
        {
            "particles": args.particles,
            "steps": args.steps,
            "dt": args.dt,
            "D": args.diffusion,
            "rate": args.rate,
            "x0": args.x0,
            "seed": args.seed,
        },
        {
            "t": t,
            "mean": mean,
            "mean_error": mean_error,
            "mean_theory": mean_theory,
            "variance": variance,
            "variance_error": variance_error,
            "variance_theory": variance_theory,
        },
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    shown = slice(None, None, max(1, args.steps // 20))
    for ax, values, error, theory in (
        (left, mean, mean_error, mean_theory),
        (right, variance, variance_error, variance_theory),
    ):
        ax.plot(t, theory, color=INK, label="Theory")
        ax.errorbar(t[shown], values[shown], error[shown], fmt="o", color=BLUE, label="Simulation")
        ax.set_xlabel("Time t")
    left.set(ylabel="Mean position", title="The trap pulls particles to its centre")
    right.set(ylabel="Position variance", title="The spread settles to kT / k")
    left.legend()
    right.legend(loc="lower right")
    save_figure(fig, args.output_dir / "harmonic_trap.png")


if __name__ == "__main__":
    main()
