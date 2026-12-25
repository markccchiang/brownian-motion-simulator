"""Free diffusion in 2-D: the mean squared displacement grows as 4 D t."""

import numpy as np

from analysis import free_msd, gaussian, mean_and_error, slope_through_origin, write_csv
from cases.common import BLUE, INK, make_parser, plt, positive, save_figure
from simulation import free_paths, step_sigma

GROUPS = 20


def run(particles, steps, dt, diffusion, seed):
    """Return times, squared displacements (time, particle) and final positions."""
    rng = np.random.default_rng(seed)
    paths = free_paths(particles, steps, step_sigma(diffusion, dt), rng)
    return dt * np.arange(steps + 1), (paths**2).sum(axis=2), paths[-1]


def fit_diffusion(t, squared):
    """Return D and its error from the slope of the mean squared displacement.

    Points along one path are correlated, so the error comes from the spread
    between independent groups of particles, not from the fit itself.
    """
    groups = [g.mean(axis=1) for g in np.array_split(squared, GROUPS, axis=1)]
    return mean_and_error([slope_through_origin(t, g) / 4 for g in groups])


def main():
    parser = make_parser(__doc__, particles=5000)
    parser.add_argument("--steps", type=positive(int), default=200, help="number of time steps")
    parser.add_argument("--dt", type=positive(float), default=1.0, help="time step")
    args = parser.parse_args()
    if args.particles < 2 * GROUPS:
        parser.error(f"--particles must be at least {2 * GROUPS}")

    t, squared, final = run(args.particles, args.steps, args.dt, args.diffusion, args.seed)
    msd, error = mean_and_error(squared, axis=1)
    fitted, fitted_error = fit_diffusion(t, squared)
    print(f"D = {fitted:.6f} +/- {fitted_error:.6f} (input {args.diffusion})")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(
        args.output_dir / "free_diffusion.csv",
        {
            "particles": args.particles,
            "steps": args.steps,
            "dt": args.dt,
            "D": args.diffusion,
            "seed": args.seed,
            "fitted D": f"{fitted:.6g} +/- {fitted_error:.2g}",
        },
        {"t": t, "msd": msd, "msd_error": error, "msd_theory": free_msd(t, args.diffusion)},
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    shown = slice(None, None, max(1, args.steps // 20))
    left.plot(t, free_msd(t, args.diffusion), color=INK, label="Theory, 4Dt")
    left.errorbar(t[shown], msd[shown], error[shown], fmt="o", color=BLUE, label="Simulation")
    left.set(xlabel="Time t", ylabel="Mean squared displacement", title="Spread grows linearly in time")
    left.legend()

    variance = 2 * args.diffusion * t[-1]
    x = np.linspace(-4, 4, 200) * np.sqrt(variance)
    right.hist(final[:, 0], bins=40, density=True, color=BLUE, edgecolor="white", label="Simulation")
    right.plot(x, gaussian(x, variance), color=INK, label="Theory, Gaussian")
    right.set(xlabel=f"x at t = {t[-1]:g}", ylabel="Probability density", title="Final positions are Gaussian")
    right.legend()
    save_figure(fig, args.output_dir / "free_diffusion.png")


if __name__ == "__main__":
    main()
