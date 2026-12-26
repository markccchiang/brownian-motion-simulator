"""Jarzynski equality: the free-energy difference from the work of fast pulls on a particle in a harmonic trap."""

import numpy as np

from analysis import binned_density, dragging_work, free_energy_estimate, gaussian, mean_and_error, stiffening_work, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from simulation import exact_trap_step

RATE = 0.01  # stiffness over friction at the start; its inverse is the relaxation time
DISTANCE = 3.0  # how far the trap is dragged
RATIO = 4.0  # by how much the trap is stiffened
DURATIONS = np.array([0.1, 0.3, 1.0, 3.0, 10.0, 30.0])  # in relaxation times
SHOWN = (1.0, 10.0, 30.0)
CROOKS = 0.3  # duration of the stiffening and loosening that are compared
GROUPS = (10, 100, 1000, 10000, 100000)


def pull(distance, ratio, duration, jumps, particles, diffusion, rng):
    """Return the work, in units of kT, to move a trap by this distance and multiply its stiffness by this ratio.

    Particles start in equilibrium. The trap changes in equal small jumps, which cost work, and
    the particles move without error in between. Jarzynski's equality holds for any number of jumps.
    The mean work is that of a steady change up to an error that falls with the square of their number.
    """
    centres = np.linspace(0, distance, jumps + 1)
    rates = RATE * np.linspace(1, ratio, jumps + 1)
    x = rng.normal(scale=np.sqrt(diffusion / RATE), size=particles)
    work = np.zeros(particles)
    for i in range(jumps):
        if i:
            x = exact_trap_step(x, centres[i], rates[i], duration / jumps, diffusion, rng)
        work += (rates[i + 1] * (x - centres[i + 1]) ** 2 - rates[i] * (x - centres[i]) ** 2) / (2 * diffusion)
    return work


def loosen(ratio, duration, jumps, particles, diffusion, rng):
    """Return the work of the reverse of stiffening by this ratio: from equilibrium in the stiff trap back to the first one."""
    # In a stiff trap everything is the same, but faster by the ratio.
    return pull(0.0, 1 / ratio, ratio * duration, jumps, particles, diffusion, rng)


def group_estimates(work, size):
    """Return the mean free-energy estimate from groups of this many pulls, and its standard error."""
    groups = work[: len(work) // size * size].reshape(-1, size)
    lowest = groups.min(axis=1)
    return mean_and_error(lowest - np.log(np.exp(lowest[:, None] - groups).mean(axis=1)))


def log_ratio(forward, backward, edges):
    """Return the work, the logarithm of P(W) / P(-W) for the forward and the reverse process, and its standard error, in each bin.

    By Crooks' theorem, P(-W) = P(W) exp(dF - W) with the free-energy difference dF. Adding this up over a bin
    gives exactly the logarithm W' - dF, where exp(-W') is the mean of exp(-W) in the bin. This W' is the work returned.
    """
    ahead, behind = np.histogram(forward, edges)[0], np.histogram(-backward, edges)[0]
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.log(ahead / len(forward)) - np.log(behind / len(backward))
        error = np.sqrt(1 / ahead + 1 / behind)
        work = -np.log(np.histogram(forward, edges, weights=np.exp(-forward))[0] / ahead)
    enough = (ahead >= 20) & (behind >= 20)
    return work[enough], ratio[enough], error[enough]


def main():
    parser = make_parser(__doc__, particles=1000000)
    parser.add_argument("--jumps", type=positive(int), default=300, help="number of small jumps in which the trap changes")
    args = parser.parse_args()
    if args.jumps < 2 or args.particles < 1000:
        parser.error("--jumps must be at least 2 and --particles at least 1000")

    seeds = iter(np.random.SeedSequence(args.seed).spawn(2 * len(DURATIONS) + 2))
    options = (args.jumps, args.particles, args.diffusion)
    dragged = {t: pull(DISTANCE, 1.0, t / RATE, *options, np.random.default_rng(next(seeds))) for t in DURATIONS}
    stiffened = {t: pull(0.0, RATIO, t / RATE, *options, np.random.default_rng(next(seeds))) for t in DURATIONS}
    forward = pull(0.0, RATIO, CROOKS / RATE, *options, np.random.default_rng(next(seeds)))
    backward = loosen(RATIO, CROOKS / RATE, *options, np.random.default_rng(next(seeds)))

    tables = {}
    for name, works, theory, exact in (
        ("Dragging", dragged, [dragging_work(DISTANCE, t / RATE, RATE, args.diffusion) for t in DURATIONS], 0.0),
        ("Stiffening", stiffened, [stiffening_work(RATIO, t / RATE, RATE) for t in DURATIONS], np.log(RATIO) / 2),
    ):
        tables[name] = np.array([(*mean_and_error(w), w.var(ddof=1), *free_energy_estimate(w)) for w in works.values()]).T
        print(f"{name}, in units of kT: exact free-energy difference {exact:.4f}")
        for t, m, mean, error, variance, estimate, spread in zip(DURATIONS, theory, *tables[name]):
            print(f"  {t:5g} relaxation times: mean work {mean:.4f} +/- {error:.4f} (theory {m:.4f}), variance {variance:.4f}, estimate {estimate:.4f} +/- {spread:.4f}")
        tables[name] = np.vstack((DURATIONS, theory, tables[name], np.full(len(DURATIONS), exact)))
    sizes = [size for size in GROUPS if size <= args.particles // 10]
    grouped = {t: np.array([group_estimates(dragged[t], size) for size in sizes]).T for t in DURATIONS}
    print("Dragging: mean estimate from groups of pulls (exact: 0)")
    for t in DURATIONS:
        print(f"  {t:5g}: " + ", ".join(f"{size}: {m:.3f} +/- {e:.3f}" for size, m, e in zip(sizes, *grouped[t])))
    edges = np.linspace(0, 5, 26)
    crooks_work, ratio, ratio_error = log_ratio(forward, backward, edges)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {"particles": args.particles, "D": args.diffusion, "rate": RATE, "jumps": args.jumps, "seed": args.seed, "units": "kT; durations in relaxation times 1 / rate"}
    columns = ("duration", "mean_work_theory", "mean_work", "error", "variance", "estimate", "estimate_error", "free_energy")
    for name, extra in (("Dragging", {"distance": DISTANCE}), ("Stiffening", {"stiffness ratio": RATIO})):
        write_csv(args.output_dir / f"jarzynski_{name.lower()}.csv", shared | extra, dict(zip(columns, tables[name])))
    write_csv(
        args.output_dir / "jarzynski_groups.csv", shared | {"distance": DISTANCE},
        dict(zip(("duration", "pulls", "mean_estimate", "error"), np.array([(t, size, *grouped[t][:, i]) for t in DURATIONS for i, size in enumerate(sizes)]).T)),
    )
    write_csv(
        args.output_dir / "jarzynski_crooks.csv", shared | {"stiffness ratio": RATIO, "duration": CROOKS},
        {"work": crooks_work, "log_ratio": ratio, "error": ratio_error, "theory": crooks_work - np.log(RATIO) / 2},
    )

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9), layout="constrained")
    for t, color, marker in zip(SHOWN, (BLUE, ORANGE, AQUA), "os^"):
        mean = dragging_work(DISTANCE, t / RATE, RATE, args.diffusion)
        bins = np.linspace(mean - 4 * np.sqrt(2 * mean), mean + 4 * np.sqrt(2 * mean), 33)
        x = (bins[1:] + bins[:-1]) / 2
        a.errorbar(x, *binned_density(dragged[t], bins), fmt=marker, color=color, markersize=4, label=f"Pull of {t:g} relaxation times")
        fine = np.linspace(bins[0], bins[-1], 300)
        a.plot(fine, gaussian(fine - mean, 2 * mean), color=color, linewidth=1.2)
    a.axvline(0, color=INK, linewidth=1.2, linestyle="--", label="Free-energy difference")
    a.set(xlabel="Work / kT", ylabel="Probability density", title="Dragging: simulation (points) and theory (lines)")
    a.legend(fontsize=8)
    for name, color, marker in (("Dragging", BLUE, "o"), ("Stiffening", ORANGE, "s")):
        t, theory, mean, error, _, estimate, spread, exact = tables[name]
        b.plot(t, theory, color=color, linewidth=1.2)
        b.errorbar(t, mean, error, fmt=marker, color=color, label=f"{name}: mean work")
        b.errorbar(t, estimate, spread, fmt=marker, color=color, markerfacecolor="white", label=f"{name}: Jarzynski estimate")
        b.axhline(exact[0], color=color, linewidth=1.2, linestyle="--")
    b.set_xscale("log")
    b.set(xlabel="Duration of the pull / relaxation time (log scale)", ylabel="Energy / kT", title="Mean work, and exact free energy (dashed)")
    b.legend(fontsize=8)
    for t, color, marker in zip(DURATIONS[1:6], (INK, BLUE, MUTED, ORANGE, AQUA), "Dovs^"):
        c.errorbar(sizes, *grouped[t], fmt=marker + "-", color=color, linewidth=1.2, label=f"{t:g} relaxation times, mean work {dragging_work(DISTANCE, t / RATE, RATE, args.diffusion):.1f} kT")
    c.axhline(0, color=INK, linewidth=1.2, linestyle="--")
    c.set_xscale("log")
    c.set(xlabel="Number of pulls used (log scale)", ylabel="Mean estimate / kT (exact: 0)", title="Dragging: too few pulls give too high an estimate")
    c.legend(fontsize=8)
    d.plot(edges, edges - np.log(RATIO) / 2, color=INK, label="Crooks: W / kT minus free energy")
    d.errorbar(crooks_work, ratio, ratio_error, fmt="o", color=BLUE, label="Simulation")
    d.axhline(0, color=MUTED, linewidth=1)
    d.axvline(np.log(RATIO) / 2, color=ORANGE, linewidth=1.2, linestyle="--", label="Exact free-energy difference")
    d.set(xlabel="Work / kT", ylabel="ln [P(W) stiffening / P(-W) loosening]", title="Stiffening against loosening")
    d.legend(fontsize=8)
    save_figure(fig, args.output_dir / "jarzynski.png")


if __name__ == "__main__":
    main()
