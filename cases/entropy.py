"""Entropy and information: how spreading, drifting and erasing a bit make entropy grow."""

import os
from concurrent.futures import ProcessPoolExecutor
from math import erfc

import numpy as np

from analysis import (box_density, density_entropy, double_well_potential, mean_and_error, sampled_entropy, spread_entropy, transport_cost, trap_variance,
                      washboard_density, washboard_motion, write_csv)
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from simulation import WALL_X, X_MAX, exact_trap_step, step_dt, washboard_step

LENGTH = X_MAX - WALL_X
START = WALL_X + LENGTH / 4
SPREADS = np.geomspace(0.05, 2.0, 13)  # sqrt(2 D t) / length of the box
RATE = 0.01  # of the trap: stiffness over friction
WIDE = 4.0  # variance at the start / that in equilibrium
TRAP_TIMES = np.array([0.0, 0.1, 0.2, 0.4, 0.7, 1.0, 1.5, 2.0, 3.0])  # in relaxation times
HEIGHT, TILT, PERIOD = 1.5, 3.0, 1.0  # washboard, in units of kT and of the period
PASSAGES = (0.1, 0.3, 1.0)  # times, in units of period^2 / D
BARRIER = 10.0  # of the double well that stores the bit, in units of kT
FORCE = 5.0  # tilt while the bit is erased
DURATIONS = (1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0)  # in units of a^2 / D, with the wells at -a and a
PARTS = 4


def folded(start, sigma, particles, rng):
    """Return positions in the closed box after free diffusion with this standard deviation, by folding the path at the walls."""
    x = np.mod(start - WALL_X + rng.normal(scale=sigma, size=particles), 2 * LENGTH)
    return WALL_X + np.where(x > LENGTH, 2 * LENGTH - x, x)


def drift_entropy(height, tilt, duration, particles, dt, rng):
    """Return the entropy made along paths in the steady state of a washboard with period 1 and D = 1, in natural units.

    It is the heat given off, divided by the temperature, plus the change of -log(density) at the particle.
    """
    grid, density = washboard_density(height, tilt, 1.0)
    chance = np.concatenate(([0], np.cumsum(density) / density.sum()))
    start = np.interp(rng.random(particles), chance, np.append(grid, 1.0))
    x = start.copy()
    steps = max(1, round(duration / dt))
    for _ in range(steps):
        x = washboard_step(x, height, tilt, 1.0, 1.0, duration / steps, rng)

    def level(x):
        return -height * np.cos(2 * np.pi * x) - np.log(np.interp(x % 1, np.append(grid, 1.0), np.append(density, density[0])))

    return tilt * (x - start) + level(x) - level(start)


def fluctuation_ratio(entropy, edges):
    """Return the entropy, log(P(s) / P(-s)) and its standard error in each bin with enough paths of both signs."""
    ahead, behind = np.histogram(entropy, edges)[0], np.histogram(-entropy, edges)[0]
    enough = (ahead >= 20) & (behind >= 20)
    # Weighting by exp(-s) in each bin makes the theorem exact for bins of any width.
    inside = np.histogram(entropy, edges, weights=np.exp(-entropy))[0][enough] / ahead[enough]
    return -np.log(inside), np.log(ahead[enough] / behind[enough]), np.sqrt(1 / ahead[enough] + 1 / behind[enough])


def protocol(part):
    """Return how much of the barrier and of the tilt is on after this part of the erasure: barrier off, tilt on, barrier on, tilt off."""
    return np.interp(part, (0, 0.25, 0.5, 0.75, 1), (1, 0, 0, 1, 1)), np.interp(part, (0, 0.25, 0.5, 0.75, 1), (0, 0, 1, 1, 0))


def bit_step(x, barrier, tilt, dt, rng):
    """Return positions after one step in the potential BARRIER (x^4 - 2 barrier x^2) - tilt x, in units of kT, with D = 1."""
    def drift(x):
        return (-4 * BARRIER * (x**2 - barrier) * x + tilt) * dt

    kick = rng.normal(scale=np.sqrt(2 * dt), size=x.shape)
    first = drift(x)
    return x + (first + drift(x + first + kick)) / 2 + kick


def bit_start(particles, rng):
    """Return positions in equilibrium in the double well that stores the bit."""
    grid = np.linspace(-2, 2, 8001)
    density = np.exp(-double_well_potential(grid, BARRIER, 1.0))
    return np.interp(rng.random(particles), np.cumsum(density) / density.sum(), grid)


def erase(duration, dt, particles, seed):
    """Erase a bit, stored in a double well with wells at -1 and 1 and D = 1. Return the work in units of kT, and which particles end on the right.

    The potential, up to a constant that is the same at the start and at the end, is BARRIER (x^4 - 2 b x^2) - FORCE f x,
    where b and f follow the protocol in small jumps. The jumps cost the work, and the particles move in between.
    """
    rng = np.random.default_rng(seed)
    x = bit_start(particles, rng)
    steps = round(duration / dt)
    barrier, tilt = protocol(np.arange(steps + 1) / steps)
    work = np.zeros(particles)
    for b0, b, f0, f in zip(barrier[:-1], barrier[1:], tilt[:-1], tilt[1:]):
        work += -2 * BARRIER * (b - b0) * x**2 - FORCE * (f - f0) * x
        x = bit_step(x, b, FORCE * f, dt, rng)
    return work, x > 0


def erasure_bounds():
    """Return the mean square distances that set the least waste: to end in equilibrium in the right well, and to end anywhere on the right."""
    x = np.linspace(-2, 2, 8001)
    density = np.exp(-double_well_potential(x, BARRIER, 1.0))
    return transport_cost(density, density * (x > 0), x), (x**2 * density).sum() / density.sum() / 2


def main():
    parser = make_parser(__doc__, particles=200000)
    parser.add_argument("--dt", type=positive(float), default=0.001, help="time step of the last two parts, in units of length^2 / D")
    args = parser.parse_args()
    if args.dt > 0.002 or args.particles < 10000:
        parser.error("--dt must be at most 0.002 and --particles at least 10000")
    streams = iter(np.random.SeedSequence(args.seed).spawn(3 + len(PASSAGES) + PARTS * len(DURATIONS)))

    rng = np.random.default_rng(next(streams))
    growth = []
    for spread in SPREADS * LENGTH:
        free = sampled_entropy(rng.normal(scale=spread, size=args.particles), np.linspace(-6, 6, 121) * spread)
        reach = min(6 * spread, LENGTH)
        edges = np.linspace(max(WALL_X, START - reach), min(X_MAX, START + reach), 101)
        closed = sampled_entropy(folded(START, spread, args.particles, rng), edges)
        fine = WALL_X + (np.arange(20000) + 0.5) * LENGTH / 20000
        time = step_dt(args.diffusion, spread)
        theory = density_entropy(box_density(fine, time, START, WALL_X, X_MAX, args.diffusion), LENGTH / 20000)
        growth.append((time, *free, spread_entropy(spread**2), *closed, theory))
    growth = np.array(growth).T
    print("Entropy along one axis, free and in the closed box")
    for t, f, fe, ft, c, ce, ct in growth.T:
        print(f"  t = {t:8.1f}: free {f:.4f} +/- {fe:.4f} (theory {ft:.4f})  box {c:.4f} +/- {ce:.4f} (theory {ct:.4f})")

    rng = np.random.default_rng(next(streams))
    settled = args.diffusion / RATE
    x = rng.normal(scale=np.sqrt(WIDE * settled), size=args.particles)
    begin = x
    trap = []
    for before, now in zip(np.concatenate(([0.0], TRAP_TIMES)), TRAP_TIMES):
        if now > before:
            x = exact_trap_step(x, 0.0, RATE, (now - before) / RATE, args.diffusion, rng)
        variance = WIDE * settled * np.exp(-2 * now) + trap_variance(now / RATE, RATE, args.diffusion)
        entropy = sampled_entropy(x, np.linspace(-6, 6, 121) * np.sqrt(variance))
        heat = mean_and_error((begin**2 - x**2) / (2 * settled))
        trap.append((now, *entropy, spread_entropy(variance), *heat, (WIDE - variance / settled) / 2))
    trap = np.array(trap).T
    print("Trap that pulls a wide cloud together: change of the entropy of the particle, of the surroundings, and the sum")
    for t, e, ee, et, h, he, ht in trap.T:
        print(f"  t = {t:3g}: particle {e - trap[1, 0]:+.4f} (theory {et - trap[3, 0]:+.4f})  surroundings {h:.4f} +/- {he:.4f} (theory {ht:.4f})  sum {e - trap[1, 0] + h:.4f}")

    speed = washboard_motion(HEIGHT, TILT, PERIOD, 1.0)[0]
    print("Drift down a washboard: entropy made along each path")
    edges = np.linspace(0, 6, 25)
    drifts, ratios, chances = [], {}, []
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        erasing = [[pool.submit(erase, t, args.dt, args.particles // 10, next(streams)) for _ in range(PARTS)] for t in DURATIONS]
        for time in PASSAGES:
            made = drift_entropy(HEIGHT, TILT, time, args.particles, args.dt, np.random.default_rng(next(streams)))
            weighted, less = mean_and_error(np.exp(-made)), np.mean(made < 0)
            drifts.append((time, *mean_and_error(made), TILT * speed * time, *weighted, less))
            ratios[time] = fluctuation_ratio(made, edges)
            print(f"  t = {time:3g}: mean {drifts[-1][1]:.4f} +/- {drifts[-1][2]:.4f} (theory {drifts[-1][3]:.4f})  mean of exp(-s) {weighted[0]:.4f} +/- {weighted[1]:.4f}  s < 0 in {less:.2%}")
        # Without bumps, the entropy is normally distributed, with a variance of twice its mean. One step is then exact.
        rng = np.random.default_rng(next(streams))
        for mean in (0.25, 0.5, 1.0, 2.0, 4.0, 8.0):
            made = drift_entropy(0.0, TILT, mean / TILT**2, args.particles, 1.0, rng)
            chances.append((mean, np.mean(made < 0), erfc(np.sqrt(mean) / 2) / 2))
        print("Steady drift without bumps: share of paths with s < 0")
        print("  " + ", ".join(f"mean {m:g}: {share:.3%} (theory {theory:.3%})" for m, share, theory in chances))
        erasing = [[np.concatenate(part) for part in zip(*(job.result() for job in jobs))] for jobs in erasing]

    settle, least = erasure_bounds()
    rows = []
    print(f"Erasing a bit: ln 2 = {np.log(2):.4f}; least waste {settle:.3f} / duration to end in equilibrium, {least:.3f} / duration in any case")
    for time, (work, right) in zip(DURATIONS, erasing):
        gone, kept = right.mean(), mean_and_error(work)
        weight = np.exp(-work) * right
        average, error = mean_and_error(weight)
        rows.append((time, *kept, gone, -np.log(average), error / average, np.log(2) + settle / time, np.log(2) + least / time))
        print(f"  duration {time:4g}: work {kept[0]:.4f} +/- {kept[1]:.4f} kT, erased {gone:.3%}, from exp(-W) {rows[-1][4]:.4f} +/- {rows[-1][5]:.4f}, least {rows[-1][6]:.4f}")
    rows = np.array(rows).T
    waste = rows[1] - np.log(2)
    print("  waste x duration: " + ", ".join(f"{w * t:.2f}" for w, t in zip(waste, DURATIONS)))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {"particles": args.particles, "D": args.diffusion, "seed": args.seed, "entropy": "natural units; divide by ln 2 for bits"}
    write_csv(args.output_dir / "entropy_spreading.csv", shared | {"box length": LENGTH, "start": START},
              dict(zip(("t", "free", "free_error", "free_theory", "box", "box_error", "box_theory"), growth)))
    write_csv(args.output_dir / "entropy_trap.csv", shared | {"rate": RATE, "variance at the start / in equilibrium": WIDE},
              dict(zip(("relaxation_times", "particle", "particle_error", "particle_theory", "surroundings", "surroundings_error", "surroundings_theory"), trap)))
    write_csv(args.output_dir / "entropy_drift.csv", shared | {"height": HEIGHT, "tilt": TILT, "period": PERIOD, "dt": args.dt, "time": "in period^2 / D"},
              dict(zip(("time", "mean", "error", "theory", "mean_exp", "mean_exp_error", "share_negative"), np.array(drifts).T)))
    write_csv(args.output_dir / "entropy_reverse.csv", shared | {"height": 0, "tilt": TILT},
              dict(zip(("mean_entropy", "share_negative", "theory"), np.array(chances).T)))
    write_csv(args.output_dir / "entropy_erasing.csv", shared | {"particles": PARTS * (args.particles // 10), "barrier": BARRIER, "force": FORCE, "dt": args.dt, "duration": "in a^2 / D"},
              dict(zip(("duration", "work", "error", "erased", "from_exp", "from_exp_error", "least_equilibrium", "least_any"), rows)))

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    a.plot(growth[0], growth[3], color=MUTED, linewidth=1.2, label="Theory")
    a.plot(growth[0], growth[6], color=MUTED, linewidth=1.2)
    a.plot(growth[0], growth[1], "o", color=ORANGE, label="Free")
    a.plot(growth[0], growth[4], "s", color=BLUE, label="Closed box")
    a.axhline(np.log(LENGTH), color=INK, linestyle=":", linewidth=1.2, label="Spread evenly: ln(length)")
    a.set_xscale("log")
    a.set(xlabel="Time (log scale)", ylabel="Entropy along one axis", title="Spreading makes entropy grow")
    fine = np.linspace(0, TRAP_TIMES[-1], 200)
    variance = 1 + (WIDE - 1) * np.exp(-2 * fine)
    curves = np.log(variance / WIDE) / 2, (WIDE - variance) / 2
    for values, theory, color, marker, label in ((trap[1] - trap[1, 0], curves[0], ORANGE, "o", "Particle"), (trap[4], curves[1], BLUE, "s", "Surroundings"),
                                                 (trap[1] - trap[1, 0] + trap[4], sum(curves), AQUA, "^", "Sum")):
        b.plot(fine, theory, color=color, linewidth=1.2)
        b.plot(trap[0], values, marker, color=color, label=label)
    b.axhline(0, color=INK, linewidth=0.8)
    b.set(xlabel="Time (relaxation times)", ylabel="Change of entropy", title="A trap lowers a particle's entropy, but not the sum (lines: theory)")
    c.plot((0, 6), (0, 6), color=MUTED, linewidth=1.2, label="Theorem: ln P(s) / P(-s) = s")
    for (time, (made, ratio, error)), color, marker in zip(ratios.items(), (ORANGE, AQUA, BLUE), "s^o"):
        c.errorbar(made, ratio, error, fmt=marker, color=color, markersize=5, label=f"After a time of {time:g}")
    c.set(xlabel="Entropy s made along a path", ylabel="ln P(s) / P(-s)", title="Drift down a washboard: paths that lose entropy are rarer")
    line = np.geomspace(DURATIONS[0], DURATIONS[-1], 100)
    d.plot(line, np.log(2) + settle / line, color=MUTED, linewidth=1.2, label="Least possible work, if it ends in equilibrium")
    d.axhline(np.log(2), color=INK, linestyle=":", linewidth=1.2, label="Landauer: ln 2")
    d.errorbar(DURATIONS, rows[1], rows[2], fmt="o", color=BLUE, label="Mean work")
    d.errorbar(DURATIONS, rows[4], rows[5], fmt="s", color=ORANGE, label="From the mean of exp(-W)")
    d.set_xscale("log")
    d.set_yscale("log")
    d.set_yticks((0.5, 0.7, 1, 2, 5, 10, 20), ("0.5", "0.7", "1", "2", "5", "10", "20"))
    d.yaxis.minorticks_off()
    d.set(xlabel="Duration (log scale)", ylabel="Work / kT (log scale)", title="Erasing one bit")
    for ax in (a, b, c, d):
        ax.legend(fontsize=8)
    save_figure(fig, args.output_dir / "entropy.png")


if __name__ == "__main__":
    main()
