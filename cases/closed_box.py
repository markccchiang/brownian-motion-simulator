"""Closed box: particles released at one point spread until the density is uniform."""

import numpy as np

from analysis import bin_average, binned_density, box_density, mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from simulation import CLOSED, MAX_SIGMA, START, WALL_X, X_MAX, step, step_sigma

LENGTH = X_MAX - WALL_X


def run(particles, steps, dt, diffusion, seed):
    """Return times and x positions in the right chamber with its gate closed."""
    rng = np.random.default_rng(seed)
    sigma = step_sigma(diffusion, dt)
    positions = np.tile(START, (particles, 1))
    x = [positions[:, 0]]
    for _ in range(steps):
        positions = step(positions, sigma, rng, CLOSED)
        x.append(positions[:, 0])
    return dt * np.arange(steps + 1), np.array(x)


def slowest_mode(x):
    """Return the longest wave that fits the box, whose average decays slowest."""
    return np.cos(np.pi * (x - WALL_X) / LENGTH)


def main():
    parser = make_parser(__doc__, particles=20000)
    parser.add_argument("--dt", type=positive(float), default=1.0, help="time step")
    args = parser.parse_args()
    if step_sigma(args.diffusion, args.dt) > MAX_SIGMA:
        parser.error(f"steps are too long: sqrt(2 D dt) must be at most {MAX_SIGMA}")

    tau = LENGTH**2 / (np.pi**2 * args.diffusion)
    steps = round(6 * tau / args.dt)
    t, x = run(args.particles, steps, args.dt, args.diffusion, args.seed)
    mode, mode_error = mean_and_error(slowest_mode(x), axis=1)
    mode_theory = slowest_mode(START[0]) * np.exp(-t / tau)
    i = round(tau / args.dt)
    print(f"Slowest mode at t = {t[i]:g}: {mode[i]:.4f} +/- {mode_error[i]:.4f} (theory {mode_theory[i]:.4f})")

    edges = np.linspace(WALL_X, X_MAX, 25)
    centres = (edges[:-1] + edges[1:]) / 2
    fine = np.linspace(WALL_X, X_MAX, 300)
    columns = {"x": centres}
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    for i, color, marker in zip((round(steps / 60), round(steps / 12), steps), (ORANGE, AQUA, BLUE), "s^o"):
        density, density_error = binned_density(x[i], edges)

        def theory(x, t=t[i]):
            return box_density(x, t, START[0], WALL_X, X_MAX, args.diffusion)

        columns |= {
            f"density_t{t[i]:g}": density,
            f"error_t{t[i]:g}": density_error,
            f"theory_t{t[i]:g}": bin_average(theory, edges),
        }
        left.plot(fine, theory(fine), color=INK, label="Theory" if color == ORANGE else None)
        left.errorbar(centres, density, density_error, fmt=marker, color=color, markersize=5, label=f"t = {t[i]:g}")
    left.set(xlabel="x", ylabel="Probability density", ylim=(0, None), title="The density flattens out")
    left.legend()

    shown = slice(None, None, max(1, steps // 20))
    right.plot(t, mode_theory, color=INK, label="Theory")
    right.errorbar(t[shown], mode[shown], mode_error[shown], fmt="o", color=BLUE, label="Simulation")
    right.set(xlabel="Time t", ylabel="Average of the slowest mode", title="The slowest mode decays exponentially")
    right.legend()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    parameters = {"particles": args.particles, "dt": args.dt, "D": args.diffusion, "x0": START[0], "seed": args.seed}
    write_csv(args.output_dir / "closed_box_density.csv", parameters, columns)
    write_csv(
        args.output_dir / "closed_box_mode.csv",
        parameters,
        {"t": t, "mode": mode, "mode_error": mode_error, "theory": mode_theory},
    )
    save_figure(fig, args.output_dir / "closed_box.png")


if __name__ == "__main__":
    main()
