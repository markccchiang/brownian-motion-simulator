"""Constant drift onto a floor (sedimentation): the density settles to an exponential."""

import numpy as np

from analysis import bin_average, binned_density, falling_density, mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from simulation import drift_step, step_sigma


def run(particles, times, dt, z0, velocity, diffusion, seed):
    """Return the heights at each of the given times, shape (time, particle)."""
    rng = np.random.default_rng(seed)
    sigma = step_sigma(diffusion, dt)
    z = np.full(particles, float(z0))
    wanted = [round(t / dt) for t in times]
    saved = {}
    for i in range(1, max(wanted) + 1):
        z = drift_step(z, velocity, dt, sigma, rng)
        if i in wanted:
            saved[i] = z
    return np.array([saved[i] for i in wanted])


def main():
    parser = make_parser(__doc__, particles=20000)
    parser.add_argument("--velocity", type=positive(float), default=0.005, help="drift speed towards the floor")
    parser.add_argument("--z0", type=positive(float), default=3.0, help="starting height")
    parser.add_argument("--dt", type=positive(float), default=1.0, help="time step")
    args = parser.parse_args()

    # Compare during the fall, on landing, and once settled. The slowest part of
    # the approach to equilibrium decays with time constant 4 D / v^2.
    fall = args.z0 / args.velocity
    settle = 4 * args.diffusion / args.velocity**2
    times = [round(t / args.dt) * args.dt for t in (fall / 3, fall, fall + 6 * settle)]
    if times[0] < args.dt:
        parser.error("--dt is too long for this drift speed and starting height")

    heights = run(args.particles, times, args.dt, args.z0, args.velocity, args.diffusion, args.seed)
    scale = args.diffusion / args.velocity
    mean, error = mean_and_error(heights[-1])
    print(f"Mean height at t = {times[-1]:g}: {mean:.4f} +/- {error:.4f} (theory D / v = {scale:.4f})")

    edges = np.linspace(0, max(args.z0 + 1.5 * scale, 5 * scale), 31)
    centres = (edges[:-1] + edges[1:]) / 2
    columns = {"z": centres}
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    fine = np.linspace(0, edges[-1], 300)
    for t, z, color, marker in zip(times, heights, (ORANGE, AQUA, BLUE), "s^o"):
        density, density_error = binned_density(z, edges)

        def theory(x, t=t):
            return falling_density(x, t, args.z0, args.velocity, args.diffusion)

        columns |= {
            f"density_t{t:g}": density,
            f"error_t{t:g}": density_error,
            f"theory_t{t:g}": bin_average(theory, edges),
        }
        left.plot(fine, theory(fine), color=INK, label="Theory" if t == times[0] else None)
        left.errorbar(centres, density, density_error, fmt=marker, color=color, markersize=5, label=f"t = {t:g}")
    left.set(xlabel="Height z", ylabel="Probability density", ylim=(0, None), title="Particles fall and pile up on the floor")
    left.legend()

    seen = density > 0
    right.plot(fine, np.exp(-fine / scale) / scale, color=INK, label="Theory, exponential")
    # Keep bars above zero, which a log scale can't show.
    lower = np.minimum(density_error, 0.9 * density)
    right.errorbar(centres[seen], density[seen], [lower[seen], density_error[seen]], fmt="o", color=BLUE, label="Simulation")
    right.set_yscale("log")
    right.set(xlabel="Height z", ylabel="Probability density (log scale)", title=f"Settled density at t = {times[-1]:g}")
    right.legend()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(
        args.output_dir / "constant_drift.csv",
        {
            "particles": args.particles,
            "dt": args.dt,
            "D": args.diffusion,
            "velocity": args.velocity,
            "z0": args.z0,
            "seed": args.seed,
            "final mean height": f"{mean:.5g} +/- {error:.2g}",
        },
        columns,
    )
    save_figure(fig, args.output_dir / "constant_drift.png")


if __name__ == "__main__":
    main()
