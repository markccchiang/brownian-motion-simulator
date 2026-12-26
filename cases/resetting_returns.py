"""Resetting with a real trip back: how much of the gain is left if going back to the start takes time?"""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import binned_density, mean_and_error, predicted_returning_time, resetting_density, returning_passage_time, write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.resetting import BEST, DISTANCE, GUIDED, SPEED, START, box_times, line_times
from simulation import step_sigma

LINE_RATES = np.array([0.1, 0.4, 1.0, BEST, 6.0, 15.0])  # x distance^2 / D
LINE_SPEEDS = (np.inf, 4.0, 1.0)  # of the way back x distance / D

OPTIONS = (("Push", 100.0), ("Push", 25.0), ("Push", 4.0), (GUIDED, 100.0))
BACK = (np.inf, 1.0, 0.25)  # speed of the way back / swimming speed
RATES = np.geomspace(0.005, 2, 40)  # resets per distance swum
CHECKED = RATES[[10, 17, 24, 31, 36]]
PARTS = 4  # the runs without resetting have this many times more swimmers, because all predictions rest on them
BACK_SCAN = np.geomspace(0.02, 20, 60)


def positions_with_returns(rate, return_speed, dt, particles, diffusion, seed):
    """Return positions after 10 mean resetting times, of free particles that walk back to 0, and which are on their way back."""
    rng = np.random.default_rng(seed)
    x = np.zeros(particles)
    back = np.zeros(particles, dtype=bool)
    for _ in range(round(10 / rate / dt)):
        step = rng.normal(scale=step_sigma(diffusion, dt), size=particles)
        x = np.where(back, np.sign(x) * np.maximum(np.abs(x) - return_speed * dt, 0), x + step)
        back = np.where(back, x != 0, rng.random(particles) < -np.expm1(-rate * dt))
    return x, back


def uninterrupted(rule, run_length, sigma, particles, diffusion, seed, rates=RATES):
    """Return in_time and distance of predicted_returning_time, for each swimmer and rate, and the plain times.

    The last value is the sum of the distance from the start over each swimmer's path. Times are multiplied by the
    speed, and rates are per distance swum.
    """
    inside_now = np.arange(particles)
    in_time, distance = np.zeros((2, particles, len(rates)))
    times = np.zeros(particles)
    path = np.zeros(particles)
    before = 0.0

    def watch(time, positions, inside):
        nonlocal inside_now, before
        now = SPEED * time
        left = inside_now[~inside]
        times[left] = now
        in_time[left] = np.exp(-rates * now)
        inside_now = inside_now[inside]
        away = np.linalg.norm(positions[inside] - START, axis=1)
        path[inside_now] += away * (now - before)
        chance = np.exp(-rates * before) - np.exp(-rates * now)  # of a first reset in this step
        if chance.max() > 1e-12:
            distance[inside_now] += away[:, None] * chance
        before = now

    box_times(rule, run_length, 0.0, sigma, particles, diffusion, seed, watch=watch)
    return in_time, distance, times, path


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
    speeds = np.array(LINE_SPEEDS) * args.diffusion / DISTANCE
    on_line = [(u, rate) for u in speeds for rate in rates]
    in_box = [(*k, back, rate) for k in OPTIONS for back in BACK[1:] for rate in CHECKED]
    # Each run has its own random stream, so results don't depend on scheduling.
    seeds = iter(np.random.SeedSequence(args.seed).spawn(len(on_line) + len(speeds) + PARTS * len(OPTIONS) + len(in_box)))
    box = (args.sigma, args.particles, args.diffusion)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        plain = {k: [pool.submit(uninterrupted, *k, *box, next(seeds)) for _ in range(PARTS)] for k in OPTIONS}
        line = {(u, rate): pool.submit(line_times, rate, args.dt, 2 * args.particles, args.diffusion, next(seeds), u) for u, rate in on_line}
        free = {u: pool.submit(positions_with_returns, rates[3], u, args.dt, 10 * args.particles, args.diffusion, next(seeds)) for u in speeds}
        direct = {k: pool.submit(box_times, k[0], k[1], k[3], *box, next(seeds), k[2] * SPEED) for k in in_box}
        plain = {k: [np.concatenate(part) for part in zip(*(job.result() for job in jobs))] for k, jobs in plain.items()}
        line = {k: mean_and_error(job.result()) for k, job in line.items()}
        free = {u: job.result() for u, job in free.items()}
        direct = {k: mean_and_error(job.result()) for k, job in direct.items()}

    print("Line: mean time to reach the target")
    line_rows = []
    for (u, rate), (m, e) in line.items():
        t = returning_passage_time(rate, DISTANCE, args.diffusion, u)
        line_rows.append((u, rate, m, e, t))
        print(f"  way back at {u:7.4f}, rate {rate:.5f}: {m:7.1f} +/- {e:.1f}  theory {t:7.1f}")
    fine = np.geomspace(0.01, 100, 20001) * args.diffusion / DISTANCE**2
    for u in speeds:
        t = returning_passage_time(fine, DISTANCE, args.diffusion, u)
        print(f"  way back at {u:7.4f}: best rate {fine[t.argmin()] * DISTANCE**2 / args.diffusion:.3f} D / distance^2, time {t.min():.1f}")
    print("Free particles: share on their way back, and mean distance from 0 "
          f"(theory {np.sqrt(args.diffusion / rates[3]):.4f} at any speed)")
    for u, (x, back) in free.items():
        m, e = mean_and_error(np.abs(x))
        print(f"  way back at {u:7.4f}: {back.mean():.3f}  {m:.4f} +/- {e:.4f}")

    def predict(option, rate_index, back):
        in_time, distance, _, _ = plain[option]
        return predicted_returning_time(in_time[:, rate_index], distance[:, rate_index], RATES[rate_index], back)

    print("Box, from the middle: speed x mean escape time, directly and as predicted from the runs without resetting")
    box_rows = []
    for (rule, length, back, rate), (m, e) in direct.items():
        p, dp = predict((rule, length), np.flatnonzero(RATES == rate)[0], back)
        box_rows.append((OPTIONS.index((rule, length)), back, rate, m, e, p, dp))
        print(f"  {rule:36} run length {length:5g}, back at {back:4g} v, one reset per {1 / rate:5.1f}: "
              f"{m:6.1f} +/- {e:.1f}  predicted {p:6.1f} +/- {dp:.1f}")
    print("Best of the rates, as predicted")
    curves = {(k, back): np.array([predict(k, i, back) for i in range(len(RATES))]) for k in OPTIONS for back in BACK}
    best_rows = []
    for k in OPTIONS:
        m, e = mean_and_error(plain[k][2])
        spread2 = plain[k][2].var(ddof=1) / m**2
        needed = 2 * plain[k][3].mean() / m**2 / (spread2 - 1) if spread2 > 1 else np.inf
        print(f"  {k[0]:36} run length {k[1]:5g}: without resetting {m:6.1f} +/- {e:.1f}, a few resets help if the way back is faster than {needed:.3g} v")
        for back in BACK:
            curve = curves[k, back]
            i = curve[:, 0].argmin()
            best_rows.append((OPTIONS.index(k), back, m, e, RATES[i], *curve[i]))
            print(f"      back at {back:4g} v: {curve[i, 0]:6.1f} +/- {curve[i, 1]:.1f} with one reset per {1 / RATES[i]:.3g}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {"particles": args.particles, "D": args.diffusion, "seed": args.seed}
    boxed = shared | {"particles without resetting": PARTS * args.particles, "speed": SPEED, "sigma": args.sigma, "start": START, "rate": "resets per distance swum",
                      "return_speed": "over the swimming speed", "options": ", ".join(f"{i} = {r.lower()} with run length {n:g}" for i, (r, n) in enumerate(OPTIONS))}
    write_csv(args.output_dir / "resetting_returns_line.csv", shared | {"particles": 2 * args.particles, "distance": DISTANCE, "dt": args.dt},
              dict(zip(("return_speed", "rate", "mean_time", "error", "theory"), np.array(line_rows).T)))
    write_csv(args.output_dir / "resetting_returns_box.csv", boxed,
              dict(zip(("option", "return_speed", "rate", "speed_x_escape_time", "error", "predicted", "predicted_error"), np.array(box_rows).T)))
    write_csv(args.output_dir / "resetting_returns_best.csv", boxed | {"best": "predicted, best of the rates"},
              dict(zip(("option", "return_speed", "without_resetting", "without_error", "best_rate", "best", "best_error"), np.array(best_rows).T)))

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    colors, markers = (INK, BLUE, ORANGE), "Dos"
    fine = np.geomspace(rates[0], rates[-1], 200)
    for u, name, color, marker in zip(speeds, ("No time", "Speed 4 D / x0", "Speed D / x0"), colors, markers):
        a.plot(fine, returning_passage_time(fine, DISTANCE, args.diffusion, u), color=color, linewidth=1.2)
        a.errorbar(rates, *np.array([line[u, r] for r in rates]).T, fmt=marker, color=color, label=name)
    a.set(xscale="log", yscale="log", xlabel="Resetting rate (log scale)", ylabel="Mean time to reach the target (log scale)",
          title="Search on a line: simulation (points) and theory (lines)")
    a.legend(title="Way back")
    scale = np.sqrt(args.diffusion / rates[3])
    edges = np.linspace(-4, 4, 33) * scale
    middles = (edges[1:] + edges[:-1]) / 2
    x = np.linspace(edges[0], edges[-1], 401)
    b.plot(x, resetting_density(x, rates[3], args.diffusion), color=INK, linewidth=1.2, label="Theory, any speed")
    for u, name, color, marker in zip(speeds, ("No time", "Speed 4 D / x0", "Speed D / x0"), colors, markers):
        b.errorbar(middles, *binned_density(free[u][0], edges), fmt=marker, color=color, markersize=4, label=name)
    b.set(yscale="log", xlabel="Position x", ylabel="Density (log scale)", title="Steady density without a target")
    b.legend()
    for back, name, color, marker in zip(BACK, ("No time", "Swimming speed", "A quarter of it"), colors, markers):
        for k, style in ((OPTIONS[0], "-"), (OPTIONS[3], "--")):
            curve = curves[k, back]
            c.plot(RATES, curve[:, 0], style, color=color, linewidth=1.2, label=name if style == "-" else None)
            c.fill_between(RATES, curve[:, 0] - curve[:, 1], curve[:, 0] + curve[:, 1], color=color, alpha=0.2, linewidth=0)
            if np.isfinite(back):
                c.errorbar(CHECKED, *np.array([direct[(*k, back, r)] for r in CHECKED]).T, fmt=marker, color=color)
    c.set(xscale="log", yscale="log", ylim=(5, 700), xlabel="Resets per distance swum (log scale)", ylabel="Speed x mean escape time (log scale)",
          title="Box, run length 100: push (solid) and guided (dashed)")
    c.set_yticks((5, 10, 20, 50, 100, 200, 500), ("5", "10", "20", "50", "100", "200", "500"))
    c.yaxis.minorticks_off()
    c.legend(title="Way back")
    for k, color in zip(OPTIONS, (INK, BLUE, ORANGE, AQUA)):
        m = plain[k][2].mean()
        fastest = [min(predict(k, i, back)[0] for i in range(len(RATES))) / m for back in BACK_SCAN]
        d.plot(BACK_SCAN, fastest, color=color, label=f"{k[0].split(' (')[0]}, run length {k[1]:g}")
    d.axhline(1, color=INK, linewidth=1, linestyle="--")
    d.set(xscale="log", ylim=(0, None), xlabel="Speed of the way back / swimming speed (log scale)", ylabel="Time at the best rate / time without resetting",
          title="Resetting helps below the dashed line")
    d.legend()
    save_figure(fig, args.output_dir / "resetting_returns.png")


if __name__ == "__main__":
    main()
