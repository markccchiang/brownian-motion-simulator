"""Two-chamber box: escape time against gate width, and the approach to equal filling."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import escape_time, mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, save_figure
from simulation import GATE, WALL_X, X_MAX, Y_MAX, Y_MIN, step, step_dt, uniform_right

LENGTH, HEIGHT = X_MAX - WALL_X, Y_MAX - Y_MIN
WIDTHS = (0.2, 0.4, 0.8, 1.6, 4.0)
SIGMAS = (0.1, 0.05, 0.025)
GROUPS = 20


def escape_times(width, sigma, particles, diffusion, seed):
    """Return the time each particle takes to leave the right chamber."""
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    gate = (-width / 2, width / 2)
    positions = uniform_right(particles, rng)
    times = []
    i = 0
    while len(positions):
        i += 1
        positions = step(positions, sigma, rng, gate)
        inside = positions[:, 0] >= WALL_X
        if not inside.all():
            times.extend([i * dt] * np.count_nonzero(~inside))
            positions = positions[inside]
    return np.array(times)


def filling(width, sigma, particles, duration, samples, diffusion, seed):
    """Return times and the left-chamber fraction of each group, shape (time, group)."""
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    gate = (-width / 2, width / 2)
    every = max(1, round(duration / dt / samples))
    positions = uniform_right(particles, rng)
    fractions = [np.zeros(GROUPS)]
    for _ in range(samples):
        for _ in range(every):
            positions = step(positions, sigma, rng, gate)
        left = positions[:, 0] < WALL_X
        fractions.append([g.mean() for g in np.array_split(left, GROUPS)])
    return every * dt * np.arange(samples + 1), np.array(fractions)


def filling_curve(t, tau):
    """Left-chamber fraction when the chambers even out with time constant tau."""
    return (1 - np.exp(-t / tau)) / 2


def fit_tau(t, fraction, guess):
    """Return the least-squares time constant, searching around a guess."""
    taus = guess * np.geomspace(0.25, 4, 4001)
    misfit = [((fraction - filling_curve(t, tau)) ** 2).sum() for tau in taus]
    return taus[np.argmin(misfit)]


def fit_tau_with_error(t, fractions, guess):
    """Return the time constant and its jackknife error over the groups."""
    tau = fit_tau(t, fractions.mean(axis=1), guess)
    left_out = np.array(
        [fit_tau(t, np.delete(fractions, g, axis=1).mean(axis=1), guess) for g in range(GROUPS)]
    )
    error = np.sqrt((GROUPS - 1) * ((left_out - left_out.mean()) ** 2).mean())
    return tau, error


def main():
    parser = make_parser(__doc__, particles=4000)
    args = parser.parse_args()
    if args.particles < GROUPS:
        parser.error(f"--particles must be at least {GROUPS}")
    n, diffusion = args.particles, args.diffusion

    # Each run has its own random stream, so results don't depend on scheduling.
    pairs = [(w, s) for w in WIDTHS for s in SIGMAS]
    *seeds, filling_seed = np.random.SeedSequence(args.seed).spawn(len(pairs) + 1)
    gate_width = GATE[1] - GATE[0]
    tau_theory = escape_time(gate_width, LENGTH, HEIGHT, diffusion)
    filling_sigma = 0.05
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        # The smallest steps take longest, so start them first.
        order = sorted(range(len(pairs)), key=lambda k: pairs[k][1])
        jobs = {k: pool.submit(escape_times, *pairs[k], n, diffusion, seeds[k]) for k in order}
        filling_job = pool.submit(
            filling, gate_width, filling_sigma, n, 3 * tau_theory, 60, diffusion, filling_seed
        )
        results = [mean_and_error(jobs[k].result()) for k in range(len(pairs))]
        t, fractions = filling_job.result()

    widths, sigmas = np.array(pairs).T
    means, errors = np.array(results).T
    theory = escape_time(widths, LENGTH, HEIGHT, diffusion)
    print("width  sigma  escape time        theory  ratio")
    for w, s, m, e, th in zip(widths, sigmas, means, errors, theory):
        print(f"{w:5.2f}  {s:5.3f}  {m:7.1f} +/- {e:5.1f}  {th:7.1f}  {m / th:.3f} +/- {e / th:.3f}")

    tau, tau_error = fit_tau_with_error(t, fractions, tau_theory)
    print(f"Filling time constant, gate {gate_width:g}: {tau:.0f} +/- {tau_error:.0f} (theory {tau_theory:.0f})")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    parameters = {"particles": n, "D": diffusion, "seed": args.seed}
    write_csv(
        args.output_dir / "gate_width.csv",
        parameters,
        {
            "width": widths,
            "sigma": sigmas,
            "dt": step_dt(diffusion, sigmas),
            "escape_time": means,
            "escape_time_error": errors,
            "theory": theory,
        },
    )
    fraction, fraction_error = mean_and_error(fractions, axis=1)
    write_csv(
        args.output_dir / "filling.csv",
        parameters
        | {
            "gate width": f"{gate_width:g}",
            "sigma": filling_sigma,
            "fitted time constant": f"{tau:.5g} +/- {tau_error:.2g}",
        },
        {
            "t": t,
            "left_fraction": fraction,
            "left_fraction_error": fraction_error,
            "theory": filling_curve(t, tau_theory),
        },
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    w = np.geomspace(WIDTHS[0], WIDTHS[-1], 200)
    left.plot(w, escape_time(w, LENGTH, HEIGHT, diffusion), color=INK, label="Theory")
    for sigma, color, marker in zip(SIGMAS, (ORANGE, AQUA, BLUE), "s^o"):
        pick = sigmas == sigma
        left.errorbar(widths[pick], means[pick], errors[pick], fmt=marker, color=color, label=f"Step size {sigma:g}")
    left.set_xscale("log")
    left.set_xticks(WIDTHS, [f"{x:g}" for x in WIDTHS])
    left.minorticks_off()
    left.set(xlabel="Gate width (log scale)", ylabel="Mean escape time", ylim=(0, None), title="Escape from the right chamber")
    left.legend()

    right.plot(t, filling_curve(t, tau_theory), color=INK, label="Theory")
    right.errorbar(t[::3], fraction[::3], fraction_error[::3], fmt="o", color=BLUE, label="Simulation")
    right.axhline(0.5, color=MUTED, linewidth=1, linestyle="--")
    right.set(xlabel="Time t", ylabel="Fraction in left chamber", ylim=(0, 0.55), title=f"Chambers even out (gate width {gate_width:g})")
    right.legend(loc="lower right")
    save_figure(fig, args.output_dir / "gate_width.png")


if __name__ == "__main__":
    main()
