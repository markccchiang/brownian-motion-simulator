"""Langevin motion with inertia: ballistic at short times, diffusive at long times."""

import numpy as np

from analysis import free_msd, langevin_msd, mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from simulation import langevin_step


def run(particles, steps, dt, friction, diffusion, seed, samples=40):
    """Return times, squared displacements and v(0).v(t), both shape (time, particle).

    Particles start with thermal velocities. Times are spaced evenly on a log scale.
    """
    rng = np.random.default_rng(seed)
    # Einstein relation: D = kT / (m friction), and thermal_speed^2 = kT / m.
    thermal_speed = np.sqrt(diffusion * friction)
    wanted = np.unique(np.geomspace(1, steps, samples).round().astype(int))
    x = np.zeros((particles, 2))
    v = start = rng.normal(scale=thermal_speed, size=x.shape)
    squared, correlation = [], []
    for i in range(1, steps + 1):
        x, v = langevin_step(x, v, friction, thermal_speed, dt, rng)
        if i in wanted:
            squared.append((x**2).sum(axis=1))
            correlation.append((start * v).sum(axis=1))
    return dt * wanted, np.array(squared), np.array(correlation)


def main():
    parser = make_parser(__doc__, particles=5000)
    parser.add_argument("--friction", type=positive(float), default=1.0, help="friction rate, gamma / m")
    parser.add_argument("--steps", type=positive(int), default=5000, help="number of time steps")
    parser.add_argument("--dt", type=positive(float), default=0.02, help="time step")
    args = parser.parse_args()
    if args.friction * args.dt > 0.2:
        parser.error("--friction times --dt must be at most 0.2 to resolve the ballistic motion")

    t, squared, correlation = run(args.particles, args.steps, args.dt, args.friction, args.diffusion, args.seed)
    msd, msd_error = mean_and_error(squared, axis=1)
    theory = langevin_msd(t, args.friction, args.diffusion)
    # In 2-D, <v(0).v(t)> = 2 (kT / m) exp(-friction t).
    scale = 2 * args.diffusion * args.friction
    memory, memory_error = mean_and_error(correlation / scale, axis=1)
    memory_theory = np.exp(-args.friction * t)
    for i in (0, -1):
        print(f"MSD at t = {t[i]:g}: {msd[i]:.4g} +/- {msd_error[i]:.2g} (theory {theory[i]:.4g})")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(
        args.output_dir / "langevin.csv",
        {
            "particles": args.particles,
            "steps": args.steps,
            "dt": args.dt,
            "D": args.diffusion,
            "friction": args.friction,
            "seed": args.seed,
        },
        {
            "t": t,
            "msd": msd,
            "msd_error": msd_error,
            "msd_theory": theory,
            "velocity_correlation": memory,
            "velocity_correlation_error": memory_error,
            "velocity_correlation_theory": memory_theory,
        },
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    left.plot(t, scale * t**2, "--", color=ORANGE, label="Ballistic, 2(kT/m)t²")
    left.plot(t, free_msd(t, args.diffusion), ":", color=AQUA, label="Diffusive, 4Dt")
    left.plot(t, theory, color=INK, label="Theory")
    left.errorbar(t[::2], msd[::2], msd_error[::2], fmt="o", color=BLUE, label="Simulation")
    left.set_xscale("log")
    left.set_yscale("log")
    left.set(
        xlabel="Time t (log scale)",
        ylabel="Mean squared displacement (log scale)",
        ylim=(theory[0] / 2, theory[-1] * 3),
        title="From ballistic to diffusive motion",
    )
    left.legend()

    early = t <= 6 / args.friction
    fine = np.linspace(0, t[early][-1], 200)
    right.plot(fine, np.exp(-args.friction * fine), color=INK, label="Theory")
    right.errorbar(t[early], memory[early], memory_error[early], fmt="o", color=BLUE, label="Simulation")
    right.set(xlabel="Time t", ylabel="Velocity correlation, relative to t = 0", title="Particles forget their velocity")
    right.legend()
    save_figure(fig, args.output_dir / "langevin.png")


if __name__ == "__main__":
    main()
