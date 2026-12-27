"""Stochastic resetting: starting over at random times can shorten a search, on a line and for swimmers in the box."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import (
    binned_density, mean_and_error, predicted_resetting_time, resetting_density, resetting_passage_time, write_csv,
)
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_checks import RULES, escape_times
from simulation import step_sigma

DISTANCE = 1.0  # from the start to the target on the line
BEST = 1.5936**2  # best rate x distance^2 / D
LINE_RATES = np.array([0.1, 0.25, 0.6, 1.2, BEST, 5.0, 10.0, 20.0, 40.0])  # x distance^2 / D

SPEED = 0.08
START = (2.5, 0.0)  # the middle of the chamber
GUIDED = "Guided (leave others at 45 degrees)"
RUN_LENGTHS = (1.6, 4.0, 10.0, 25.0, 100.0)
SHOWN = (("Push", 100.0), ("Push", 25.0), ("Push", 4.0), (GUIDED, 100.0))
BOX_RATES = (0.01, 0.03, 0.1, 0.25, 0.5, 1.0)  # resets per distance swum
SCAN = np.geomspace(0.005, 2, 60)


def line_times(rate, dt, particles, diffusion, seed, return_speed=np.inf, cost=False):
    """Return the times at which particles on a line first reach the target, if they are sent back to their start at this rate.

    Touches within a step are included, as in the first-passage study. The way back takes no time unless a
    return_speed is given. With cost, a steady force drags them back at this mean speed, so that the time of each way
    back is random, and the distances that each was dragged in all are returned as well.
    """
    rng = np.random.default_rng(seed)
    sigma = step_sigma(diffusion, dt)
    dragged, distances = np.zeros(particles), []
    x = np.full(particles, DISTANCE)
    returning = np.zeros(particles)  # time spent on the way back
    times = []
    i = 0
    while len(x):
        i += 1
        new = x + rng.normal(scale=sigma, size=len(x))
        reached = (new <= 0) | (rng.random(len(x)) < np.exp(-np.maximum(x * new, 0) / (diffusion * dt)))
        times.extend(i * dt + returning[reached])
        distances.extend(dragged[reached])
        x, returning, dragged = new[~reached], returning[~reached], dragged[~reached]
        again = rng.random(len(x)) < -np.expm1(-rate * dt)
        way = np.abs(x[again] - DISTANCE)
        # The first time at which a dragged particle is back has an inverse Gaussian (Wald) distribution.
        returning[again] += rng.wald(way / return_speed, way**2 / (2 * diffusion)) if cost else way / return_speed
        dragged[again] += way
        x[again] = DISTANCE
    return (np.array(times), np.array(distances)) if cost else np.array(times)


def free_positions(rate, dt, particles, diffusion, seed):
    """Return positions after 10 mean resetting times, of free particles sent back to 0 at this rate."""
    rng = np.random.default_rng(seed)
    x = np.zeros(particles)
    for _ in range(round(10 / rate / dt)):
        x += rng.normal(scale=step_sigma(diffusion, dt), size=particles)
        x[rng.random(particles) < -np.expm1(-rate * dt)] = 0
    return x


def box_times(rule, run_length, rate, sigma, particles, diffusion, seed, return_speed=np.inf, watch=None):
    """Return speed times the escape times of swimmers released in the middle, with resets per distance swum."""
    return SPEED * escape_times(
        rule, run_length, SPEED, 0.0, 0.0, False, sigma, particles, diffusion, seed, start=START, resetting=rate * SPEED,
        return_speed=return_speed, watch=watch,
    )


def main():
    parser = make_parser(__doc__, particles=4000)
    parser.add_argument("--dt", type=positive(float), default=0.5, help="time step on the line")
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step in the box")
    args = parser.parse_args()
    if args.sigma > 0.05 or step_sigma(args.diffusion, args.dt) > 0.2:
        parser.error("--sigma must be at most 0.05, and --dt small")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    rates = LINE_RATES * args.diffusion / DISTANCE**2
    options = [(rule, length) for rule in RULES for length in RUN_LENGTHS]
    direct = [(*k, rate) for k in SHOWN for rate in BOX_RATES]
    # Each run has its own random stream, so results don't depend on scheduling.
    seeds = iter(np.random.SeedSequence(args.seed).spawn(len(rates) + 1 + len(options) + len(direct)))
    box = (args.sigma, args.particles, args.diffusion)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        line = [pool.submit(line_times, rate, args.dt, 2 * args.particles, args.diffusion, next(seeds)) for rate in rates]
        free = pool.submit(free_positions, rates[4], args.dt, 10 * args.particles, args.diffusion, next(seeds))
        plain = {k: pool.submit(box_times, *k, 0.0, *box, next(seeds)) for k in options}
        reset = {k: pool.submit(box_times, *k, *box, next(seeds)) for k in direct}
        line = np.array([mean_and_error(job.result()) for job in line])
        free = free.result()
        plain = {k: job.result() for k, job in plain.items()}
        reset = {k: mean_and_error(job.result()) for k, job in reset.items()}

    theory = resetting_passage_time(rates, DISTANCE, args.diffusion)
    print("Line: mean time to reach the target")
    for rate, (m, e), t in zip(rates, line, theory):
        print(f"  rate {rate:.5f}: {m:7.1f} +/- {e:.1f}  theory {t:7.1f}")
    rows = []
    print("Box, from the middle: speed x mean escape time without resetting, and spread / mean")
    for (rule, length), t in plain.items():
        m, e = mean_and_error(t)
        spread = t.std(ddof=1) / m
        # The error of the spread, from samples drawn again from it.
        rng = np.random.default_rng(0)
        spread_error = np.std([s.std(ddof=1) / s.mean() for s in rng.choice(t, size=(200, len(t)))])
        rows.append((list(RULES).index(rule), length, m, e, spread, spread_error))
        print(f"  {rule:36} run length {length:5g}: {m:6.1f} +/- {e:.1f}  spread / mean {spread:.3f} +/- {spread_error:.3f}")
    print("Box with resetting: speed x mean escape time, and as predicted from the times without it")
    checked = []
    for (rule, length, rate), (m, e) in reset.items():
        p, dp = predicted_resetting_time(plain[rule, length], rate)
        checked.append((list(RULES).index(rule), length, rate, m, e, p, dp))
        print(f"  {rule:36} run length {length:5g}, one reset per {1 / rate:5.1f}: {m:6.1f} +/- {e:.1f}  predicted {p:6.1f} +/- {dp:.1f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {"particles": args.particles, "D": args.diffusion, "seed": args.seed}
    in_box = shared | {"speed": SPEED, "sigma": args.sigma, "start": START, "rules": ", ".join(f"{i} = {r.lower()}" for i, r in enumerate(RULES))}
    write_csv(
        args.output_dir / "resetting_line.csv", shared | {"particles": 2 * args.particles, "distance": DISTANCE, "dt": args.dt},
        {"rate": rates, "mean_time": line[:, 0], "error": line[:, 1], "theory": theory},
    )
    write_csv(
        args.output_dir / "resetting_box.csv", in_box | {"times": "speed x mean escape time without resetting"},
        dict(zip(("rule", "run_length", "speed_x_escape_time", "error", "spread_over_mean", "spread_error"), np.array(rows).T)),
    )
    write_csv(
        args.output_dir / "resetting_box_rates.csv", in_box | {"rate": "resets per distance swum"},
        dict(zip(("rule", "run_length", "rate", "speed_x_escape_time", "error", "predicted", "predicted_error"), np.array(checked).T)),
    )

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    fine = np.geomspace(rates[0], rates[-1], 200)
    a.plot(fine, resetting_passage_time(fine, DISTANCE, args.diffusion), color=INK, label="Theory")
    a.errorbar(rates, *line.T, fmt="o", color=BLUE, label="Simulation")
    a.axvline(BEST * args.diffusion / DISTANCE**2, color=ORANGE, linewidth=1.2, linestyle="--", label="Best rate")
    a.set_xscale("log")
    a.set_yscale("log")
    a.set(xlabel="Resetting rate (log scale)", ylabel="Mean time to reach the target (log scale)", title="Search on a line")
    a.legend()
    edges = np.linspace(-4, 4, 33) * np.sqrt(args.diffusion / rates[4])
    middles = (edges[1:] + edges[:-1]) / 2
    density, error = binned_density(free, edges)
    b.errorbar(middles, density, error, fmt="o", color=BLUE, label="Simulation")
    x = np.linspace(edges[0], edges[-1], 401)
    b.plot(x, resetting_density(x, rates[4], args.diffusion), color=INK, label="Theory")
    b.set_yscale("log")
    b.set(xlabel="Position x", ylabel="Density (log scale)", title="Steady density at the best rate, without a target")
    b.legend()
    for (rule, length), color, marker in zip(SHOWN, (INK, BLUE, ORANGE, AQUA), "Dosv"):
        curve = np.array([predicted_resetting_time(plain[rule, length], rate) for rate in SCAN]).T
        c.plot(SCAN, curve[0], color=color, linewidth=1.2)
        c.fill_between(SCAN, curve[0] - curve[1], curve[0] + curve[1], color=color, alpha=0.2, linewidth=0)
        c.errorbar(BOX_RATES, *np.array([reset[rule, length, rate] for rate in BOX_RATES]).T, fmt=marker, color=color,
                   label=f"{rule.split(' (')[0]}, run length {length:g}")
    c.set_xscale("log")
    c.set_yscale("log")
    c.set_yticks((10, 20, 50, 100, 200, 400), ("10", "20", "50", "100", "200", "400"))
    c.yaxis.minorticks_off()
    c.set(xlabel="Resets per distance swum (log scale)", ylabel="Speed x mean escape time (log scale)",
          title="Box, from the middle: simulation (points) and prediction (lines)")
    c.legend()
    for i, (color, marker) in enumerate(zip((BLUE, ORANGE, INK, AQUA, AQUA), "osD^v")):
        part = np.array([row for row in rows if row[0] == i])
        d.errorbar(part[:, 1], part[:, 4], part[:, 5], fmt=marker + "-", color=color, linewidth=1.2,
                   markerfacecolor="white" if marker == "v" else color, label=list(RULES)[i])
    d.axhline(1, color=INK, linewidth=1, linestyle="--")
    d.set_xscale("log")
    d.set_xticks(RUN_LENGTHS, [f"{length:g}" for length in RUN_LENGTHS])
    d.xaxis.minorticks_off()
    d.set(xlabel="Run length (log scale)", ylabel="Spread of the escape times / mean", title="A little resetting helps above the dashed line")
    d.legend(fontsize=8)
    save_figure(fig, args.output_dir / "resetting.png")


if __name__ == "__main__":
    main()
