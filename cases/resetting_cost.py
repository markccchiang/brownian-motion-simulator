"""What resetting costs: the work needed to start a search over, on a line and for swimmers in the box."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import (fastest_resetting, least_reset_work, mean_and_error, returning_distance, returning_passage_time, timed_reset_work,
                      write_csv)
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_checks import escape_times
from cases.resetting import BEST, DISTANCE, GUIDED, SPEED, START, line_times
from simulation import exact_trap_step, step_sigma

LINE_RATES = (0.3, 1.0, BEST, 6.0)  # x distance^2 / D
LINE_SPEEDS = (1.0, 4.0, 16.0, 64.0)  # of the way back x distance / D

SPREADS = (0.05, 0.1, 0.2, 0.4, 0.8)  # of the starting places / sqrt(D / rate)
SHOWN_SPREAD = 0.1
DURATIONS = (0.03, 0.1, 0.3, 1.0, 3.0, 10.0)  # of a reset x rate
JUMPS = 1000

OPTIONS = (("Push", 100.0), ("Push", 25.0), ("Push", 4.0), (GUIDED, 100.0))
BOX_RATES = (0.0, 0.03, 0.1, 0.25, 0.5)  # resets per distance swum


def sudden_resets(spread, particles, seed, cycles=4):
    """Return the mean work per reset on each particle, if a trap of fixed stiffness is switched on for 5 relaxation times.

    Units are sqrt(D / rate), 1 / rate and kT. The trap holds a particle with the given spread in equilibrium.
    """
    rng = np.random.default_rng(seed)
    stiffness = 1 / spread**2
    x = rng.normal(scale=spread, size=particles)
    work = np.zeros(particles)
    for _ in range(cycles):
        x = x + rng.normal(size=particles) * np.sqrt(2 * rng.exponential(size=particles))
        work += stiffness * x**2 / 2
        x = exact_trap_step(x, 0.0, stiffness, 5 * spread**2, 1.0, rng)
        work -= stiffness * x**2 / 2
    return work / cycles


def timed_resets(spread, duration, jumps, particles, seed):
    """Return the work of the best reset within this duration on each particle, if the time since the last one is known, and the final places.

    The trap makes the spread of all particles that were free for the same time shrink at a steady rate. It changes in small jumps.
    """
    rng = np.random.default_rng(seed)
    free = rng.exponential(size=particles)
    first = np.sqrt(spread**2 + 2 * free)
    x = rng.normal(size=particles) * first
    rate = (spread - first) / duration
    work, before = np.zeros(particles), 0.0
    for i in range(jumps):
        width = first + (i + 0.5) / jumps * (spread - first)
        stiffness = 1 / width**2 - rate / width
        work += (stiffness - before) * x**2 / 2
        x = exact_trap_step(x, 0.0, stiffness, duration / jumps, 1.0, rng)
        before = stiffness
    return work - before * x**2 / 2, x


def box_costs(rule, run_length, rate, sigma, particles, diffusion, seed):
    """Return speed x time of the search, its swimming work and the length of all ways back, for each swimmer."""
    times, work, way = escape_times(rule, run_length, SPEED, 0.0, 0.0, False, sigma, particles, diffusion, seed, start=START,
                                    resetting=rate * SPEED, cost=True)
    return SPEED * times, work, way


def main():
    parser = make_parser(__doc__, particles=4000)
    parser.add_argument("--dt", type=positive(float), default=0.5, help="time step on the line")
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step in the box")
    args = parser.parse_args()
    if args.sigma > 0.05 or step_sigma(args.diffusion, args.dt) > 0.2:
        parser.error("--sigma must be at most 0.05, and --dt small")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    unit = DISTANCE**2 / args.diffusion  # of time on the line
    on_line = [(u, z) for u in LINE_SPEEDS for z in LINE_RATES]
    in_box = [(*k, rate) for k in OPTIONS for rate in BOX_RATES]
    seeds = iter(np.random.SeedSequence(args.seed).spawn(len(on_line) + len(SPREADS) + len(DURATIONS) + len(in_box)))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        box = {k: pool.submit(box_costs, *k, args.sigma, args.particles, args.diffusion, next(seeds)) for k in in_box}
        line = {(u, z): pool.submit(line_times, z / unit, args.dt, 2 * args.particles, args.diffusion, next(seeds), u * DISTANCE / unit, cost=True)
                for u, z in on_line}
        sudden = {s: pool.submit(sudden_resets, s, 10 * args.particles, next(seeds)) for s in SPREADS}
        timed = {t: pool.submit(timed_resets, SHOWN_SPREAD, t, JUMPS, 5 * args.particles, next(seeds)) for t in DURATIONS}
        line, sudden, timed, box = ({k: job.result() for k, job in jobs.items()} for jobs in (line, sudden, timed, box))

    print("Line, dragged back by a steady force: search time in units of distance^2 / D, and work in units of kT")
    line_rows = []
    for (u, z), (times, dragged) in line.items():
        found = *mean_and_error(times / unit), *mean_and_error(u * dragged / DISTANCE)
        theory = returning_passage_time(z, 1.0, 1.0, u), u * returning_distance(z, 1.0, 1.0)
        line_rows.append((u, z, *found, *theory))
        print(f"  speed {u:3g}, rate {z:5.2f}: time {found[0]:6.3f} +/- {found[1]:.3f} (theory {theory[0]:6.3f})  work {found[2]:7.2f} +/- {found[3]:.2f} (theory {theory[1]:7.2f})")
    free = np.expm1(np.sqrt(BEST)) / BEST
    print(f"Shortest time for a given work; {free:.3f} if work does not matter")
    for w in (1, 3, 10, 30, 100, 1000):
        time, z = fastest_resetting(w)
        print(f"  {w:5g} kT: time {time:7.3f}, {time / free - 1:7.1%} longer, at rate {z:.2f}")

    print("One reset: work in units of kT, for a spread of the starting places in units of sqrt(D / rate)")
    spread_rows = []
    for s, work in sudden.items():
        spread_rows.append((s, *mean_and_error(work), 1 / s**2, least_reset_work(s), least_reset_work(s, known=True)))
        print(f"  spread {s:4g}: sudden trap {spread_rows[-1][1]:7.2f} +/- {spread_rows[-1][2]:.2f} (theory {1 / s**2:7.2f})  least {spread_rows[-1][4]:.3f}, with known times {spread_rows[-1][5]:.3f}")
    timed_rows = []
    for t, (work, x) in timed.items():
        timed_rows.append((t, *mean_and_error(work), timed_reset_work(SHOWN_SPREAD, t), x.std()))
        print(f"  best within {t:4g}, spread {SHOWN_SPREAD:g}: {timed_rows[-1][1]:7.3f} +/- {timed_rows[-1][2]:.3f} (theory {timed_rows[-1][3]:7.3f})  final spread {x.std():.4f}")

    print("Box: speed x time and work in units of kT, if swimmers go back at their own speed. Full power means that they swim as hard at walls as elsewhere")
    box_rows = []
    push = SPEED / args.diffusion  # work per distance
    for (rule, length, rate), (search, work, way) in box.items():
        total = search + way
        found = *mean_and_error(total), *mean_and_error(work + push * way), *mean_and_error(push * way), *mean_and_error(push * total)
        box_rows.append((OPTIONS.index((rule, length)), rate, *found))
        print(f"  {rule:36} run length {length:5g}, rate {rate:4g}: speed x time {found[0]:6.1f} +/- {found[1]:.1f}  work {found[2]:6.0f} +/- {found[3]:3.0f}"
              f"  of it on ways back {found[4]:6.0f}  at full power {found[6]:6.0f} +/- {found[7]:3.0f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {"particles": args.particles, "D": args.diffusion, "seed": args.seed}
    write_csv(args.output_dir / "resetting_cost_line.csv", shared | {"particles": 2 * args.particles, "dt": args.dt, "units": "distance to the target, distance^2 / D, kT"},
              dict(zip(("return_speed", "rate", "time", "time_error", "work", "work_error", "time_theory", "work_theory"), np.array(line_rows).T)))
    write_csv(args.output_dir / "resetting_cost_spread.csv", shared | {"particles": 10 * args.particles, "units": "sqrt(D / rate), kT"},
              dict(zip(("spread", "sudden_trap", "error", "sudden_theory", "least", "least_known_time"), np.array(spread_rows).T)))
    write_csv(args.output_dir / "resetting_cost_duration.csv", shared | {"particles": 5 * args.particles, "jumps": JUMPS, "spread": SHOWN_SPREAD, "units": "1 / rate, kT"},
              dict(zip(("duration", "work", "error", "theory", "final_spread"), np.array(timed_rows).T)))
    write_csv(args.output_dir / "resetting_cost_box.csv",
              shared | {"speed": SPEED, "sigma": args.sigma, "start": START, "return_speed": "the swimming speed", "rate": "resets per distance swum", "work": "kT",
                        "options": ", ".join(f"{i} = {r.lower()} with run length {n:g}" for i, (r, n) in enumerate(OPTIONS))},
              dict(zip(("option", "rate", "speed_x_time", "time_error", "work", "work_error", "work_of_ways_back", "ways_back_error", "full_power", "full_power_error"),
                       np.array(box_rows).T)))

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    works = np.geomspace(0.5, 1000, 120)
    a.plot(works, [fastest_resetting(w)[0] for w in works], color=INK, label="Shortest time for this work")
    a.axhline(free, color=MUTED, linestyle=":", label="Shortest time at any work")
    rows = np.array(line_rows)
    for z, color, marker in zip(LINE_RATES, (AQUA, BLUE, ORANGE, INK), "^osD"):
        part = rows[rows[:, 1] == z]
        speeds = np.geomspace(0.5, 200, 100)
        a.plot(speeds * returning_distance(z, 1.0, 1.0), returning_passage_time(z, 1.0, 1.0, speeds), color=color, linewidth=1, linestyle="--")
        a.errorbar(part[:, 4], part[:, 2], part[:, 3], part[:, 5], fmt=marker, color=color, markerfacecolor="white" if z == LINE_RATES[-1] else color, label=f"Rate {z:.2g} $D/x_0^2$")
    a.set(xscale="log", yscale="log", xlim=(0.8, 1000), ylim=(1.3, 12), xlabel="Work of all resets / kT (log scale)", ylabel="Mean search time x $D/x_0^2$ (log scale)",
          title="Search on a line: fast ways back cost work")
    a.set_yticks((1.5, 2, 3, 5, 10), ("1.5", "2", "3", "5", "10"))
    a.yaxis.minorticks_off()
    rows = np.array(spread_rows)
    fine = np.geomspace(SPREADS[0], SPREADS[-1], 40)
    b.plot(fine, 1 / fine**2, color=ORANGE, linewidth=1.2)
    b.errorbar(rows[:, 0], rows[:, 1], rows[:, 2], fmt="s", color=ORANGE, label="Trap switched on suddenly")
    b.plot(fine, [least_reset_work(s) for s in fine], color=INK, label="Least possible (theory)")
    b.plot(fine, [least_reset_work(s, known=True) for s in fine], "--", color=BLUE, label="Least, if the time since the last reset is known")
    b.set(xscale="log", yscale="log", xlabel="Spread of the starting places / $\\sqrt{D/r}$ (log scale)", ylabel="Work per reset / kT (log scale)", title="One reset: a sudden trap wastes most of its work")
    b.set_xticks(SPREADS, [f"{s:g}" for s in SPREADS])
    b.xaxis.minorticks_off()
    rows = np.array(timed_rows)
    fine = np.geomspace(DURATIONS[0], DURATIONS[-1], 60)
    c.plot(fine, [timed_reset_work(SHOWN_SPREAD, t) for t in fine], color=BLUE, linewidth=1.2)
    c.errorbar(rows[:, 0], rows[:, 1], rows[:, 2], fmt="o", color=BLUE, label="Best trap, time since the last reset known")
    c.axhline(least_reset_work(SHOWN_SPREAD, known=True), color=BLUE, linestyle="--", linewidth=1.2, label="Least, if it is slow")
    c.axhline(1 / SHOWN_SPREAD**2, color=ORANGE, linewidth=1.2, label="Trap switched on suddenly")
    c.set(xscale="log", yscale="log", xlabel="Duration of a reset x rate (log scale)", ylabel="Work per reset / kT (log scale)", title=f"One reset, spread {SHOWN_SPREAD:g}: haste costs work")
    rows = np.array(box_rows)
    for i, (color, marker) in enumerate(zip((INK, BLUE, ORANGE, AQUA), "Dosv")):
        part = rows[rows[:, 0] == i]
        name = f"{OPTIONS[i][0].split(' (')[0]}, run length {OPTIONS[i][1]:g}"
        d.errorbar(part[:, 2], part[:, 4], part[:, 5], part[:, 3], fmt=marker + "-", color=color, linewidth=1.2, label=name)
        d.plot(part[0, 2], part[0, 4], marker, markersize=14, markerfacecolor="none", color=color)
    lengths = np.array((5, 700))
    d.plot(lengths, push * lengths, ":", color=MUTED, label="Full power all the time")
    d.set(xscale="log", yscale="log", xlabel="Speed x mean escape time (log scale)", ylabel="Work / kT (log scale)", title="Box: more and more resets (large rings: none)")
    for ax in (a, b, c, d):
        ax.legend(fontsize=8)
    save_figure(fig, args.output_dir / "resetting_cost.png")


if __name__ == "__main__":
    main()
