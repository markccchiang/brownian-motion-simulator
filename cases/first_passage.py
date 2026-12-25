"""First passage in 1-D: survival of particles near an absorbing boundary at x = 0."""

import numpy as np

from analysis import survival, write_csv
from cases.common import BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from simulation import step_sigma


def run(particles, steps, dt, x0, diffusion, seed):
    """Return times and the surviving fractions, without and with the path correction.

    Checking only the end of each step misses particles that touch the boundary
    and come back within the step. A path from a to b (both positive) does that
    with probability exp(-a b / (D dt)), which the corrected count includes.
    """
    rng = np.random.default_rng(seed)
    sigma = step_sigma(diffusion, dt)
    x = np.full(particles, float(x0))
    alive_simple = np.ones(particles, dtype=bool)
    alive_corrected = alive_simple.copy()
    simple, corrected = np.ones(steps + 1), np.ones(steps + 1)
    for i in range(1, steps + 1):
        x_new = x + rng.normal(scale=sigma, size=particles)
        alive_simple &= x_new > 0
        touched = rng.random(particles) < np.exp(-np.maximum(x * x_new, 0) / (diffusion * dt))
        alive_corrected &= (x_new > 0) & ~touched
        simple[i], corrected[i] = alive_simple.mean(), alive_corrected.mean()
        x = x_new
    return dt * np.arange(steps + 1), simple, corrected


def binomial_error(fraction, particles):
    """Return the standard error of a measured fraction."""
    return np.sqrt(fraction * (1 - fraction) / particles)


def main():
    parser = make_parser(__doc__, particles=20000)
    parser.add_argument("--steps", type=positive(int), default=1000, help="number of time steps")
    parser.add_argument("--dt", type=positive(float), default=1.0, help="time step")
    parser.add_argument("--x0", type=positive(float), default=1.0, help="starting distance from the boundary")
    args = parser.parse_args()

    t, simple, corrected = run(args.particles, args.steps, args.dt, args.x0, args.diffusion, args.seed)
    theory = survival(t, args.x0, args.diffusion)
    simple_error = binomial_error(simple, args.particles)
    corrected_error = binomial_error(corrected, args.particles)
    print(f"Survival at t = {t[-1]:g}: theory {theory[-1]:.4f}")
    print(f"  end of step only: {simple[-1]:.4f} +/- {simple_error[-1]:.4f}")
    print(f"  path corrected:   {corrected[-1]:.4f} +/- {corrected_error[-1]:.4f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(
        args.output_dir / "first_passage.csv",
        {
            "particles": args.particles,
            "steps": args.steps,
            "dt": args.dt,
            "x0": args.x0,
            "D": args.diffusion,
            "seed": args.seed,
        },
        {
            "t": t,
            "end_of_step": simple,
            "end_of_step_error": simple_error,
            "corrected": corrected,
            "corrected_error": corrected_error,
            "theory": theory,
        },
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    shown = slice(None, None, max(1, args.steps // 20))
    left.plot(t, theory, color=INK, label="Theory, erf")
    right.axhline(0, color=INK, label="Theory")
    for values, error, color, marker, label in (
        (simple, simple_error, ORANGE, "s", "End of step only"),
        (corrected, corrected_error, BLUE, "o", "Path corrected"),
    ):
        left.plot(t[shown], values[shown], marker, color=color, label=label)
        right.errorbar(t[shown], (values - theory)[shown], error[shown], fmt=marker, color=color, label=label)
    left.set(xlabel="Time t", ylabel="Surviving fraction", ylim=(0, 1.03), title="Survival near an absorbing boundary")
    right.set(xlabel="Time t", ylabel="Simulation minus theory", title="Error from missed touches")
    left.legend()
    right.legend()
    save_figure(fig, args.output_dir / "first_passage.png")


if __name__ == "__main__":
    main()
