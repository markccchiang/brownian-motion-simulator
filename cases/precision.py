"""The price of precision: the energy that a steady motion must spend to be regular, without and with inertia."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import coasting_cost, hopping_cost, washboard_density, washboard_motion, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.washboard import PERIOD, critical_tilt, slide, time_step
from simulation import inertial_washboard_step, washboard_step

# Height of the bumps in kT, and tilts over the critical tilt
TILTS = {1.0: (0.15, 0.5, 1.0, 1.5, 3.0), 2.0: (0.15, 0.3, 0.5, 0.75, 1.0, 1.5, 3.0), 5.0: (0.5, 0.75, 0.9, 1.0, 1.25, 2.0)}
TIMES = np.geomspace(0.003, 10, 15)  # in period^2 / D
FREE_TILT = 5.0  # in kT per period, for slopes without bumps
# Height, tilt in kT per period, and friction in D / period^2 (infinite without inertia)
JOURNEYS = (
    (0.0, FREE_TILT, np.inf), (2.0, 0.3 * critical_tilt(2.0), np.inf), (2.0, critical_tilt(2.0), np.inf),
    (0.0, FREE_TILT, 10.0), (2.0, 0.3 * critical_tilt(2.0), 10.0), (2.0, critical_tilt(2.0), 50.0), (2.0, critical_tilt(2.0), 10.0), (2.0, 2 * critical_tilt(2.0), 10.0),
)
PARTS = 4


def cost(distance, tilt):
    """Return the cost of precision over 2 kT, with its standard error.

    It is the squared relative error of the distance times the energy that the slope gives up, tilt times mean distance.
    """
    mean, off = distance.mean(), distance - distance.mean()
    value = (off**2).mean() * tilt / (2 * mean)
    return value, (off**2 * tilt / (2 * mean) - value * off / mean).std() / np.sqrt(distance.size)


def travel(height, tilt, friction, resolution, particles, diffusion, seed):
    """Return distances covered in steady motion after each of the TIMES, shape (times, particles)."""
    rng = np.random.default_rng(seed)
    unit = PERIOD**2 / diffusion
    ratio = tilt / critical_tilt(height) if height else 1.0
    inertia = np.isfinite(friction)
    if height:
        dt = time_step(height, ratio, resolution, diffusion)
        places, density = washboard_density(height, tilt, PERIOD)
        x = rng.choice(places, size=particles, p=density / density.sum())
    else:
        dt, x = unit * resolution, np.zeros(particles)
    settle = 0.0
    if inertia:
        thermal = np.sqrt(friction / unit * diffusion)
        # Much less than the time to roll through a dip, to lose the speed, and to cross a period
        rolling = 1 / (thermal * 2 * np.pi / PERIOD * np.sqrt(max(height, 1.0)))
        dt = resolution * min(rolling, unit / friction, PERIOD / (tilt * diffusion))
        v = tilt * diffusion * rng.random(particles) + rng.normal(scale=thermal, size=particles)
        settle = 10 * unit

    def move(x, v, dt):
        if inertia:
            return inertial_washboard_step(x, v, height, tilt, PERIOD, friction / unit, thermal, dt, rng)
        return washboard_step(x, height, tilt, PERIOD, diffusion, dt, rng), v

    v = v if inertia else None
    for _ in range(int(np.ceil(settle / dt))):
        x, v = move(x, v, dt)
    start, saved = x, []
    for length in np.diff(TIMES, prepend=0) * unit:
        steps = int(np.ceil(length / dt))
        for _ in range(steps):
            x, v = move(x, v, length / steps)
        saved.append(x - start)
    return np.array(saved)


def name(journey):
    height, tilt, friction = journey
    slope = f"Bumps {height:g} kT, tilt {tilt / critical_tilt(height):g}" if height else "No bumps"
    return slope + (f", friction {friction:g}" if np.isfinite(friction) else "")


def main():
    parser = make_parser(__doc__, particles=10000)
    parser.add_argument("--resolution", type=positive(float), default=0.1, help="time step / shortest relaxation time")
    args = parser.parse_args()
    if args.resolution > 0.5:
        parser.error("--resolution must be at most 0.5")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    options = [(h, r) for h, ratios in TILTS.items() for r in ratios]
    seeds = iter(np.random.SeedSequence(args.seed).spawn(len(options) + PARTS * len(JOURNEYS)))
    run = (args.resolution, args.particles, args.diffusion)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        slides = {o: pool.submit(slide, *o, *run, next(seeds)) for o in options}
        journeys = {j: [pool.submit(travel, *j, *run, next(seeds)) for _ in range(PARTS)] for j in JOURNEYS}
        slides = {o: job.result()[0] for o, job in slides.items()}
        journeys = {j: np.concatenate([p.result() for p in parts], axis=1) for j, parts in journeys.items()}

    print("Cost of precision over 2 kT at long times")
    rows = []
    for h, r in options:
        tilt = r * critical_tilt(h)
        v, dv, d, dd = slides[h, r]
        speed, spread = washboard_motion(h, tilt, PERIOD, args.diffusion)
        rows.append((h, r, tilt, d * tilt / v, d * tilt / v * np.hypot(dd / d, dv / v), spread * tilt / speed, hopping_cost(tilt * PERIOD)))
        print(f"  height {h:g} kT, tilt {r:4g} x critical: {rows[-1][3]:6.3f} +/- {rows[-1][4]:.3f} (exact {rows[-1][5]:.3f}, rare hops {rows[-1][6]:.3f})")
    print("Cost of precision over 2 kT after a time, in period^2 / D")
    costs = {j: np.array([cost(x, j[1]) for x in found]).T for j, found in journeys.items()}
    times = []
    for i, j in enumerate(JOURNEYS):
        times += [(i, *j, t, x.mean(), x.std(), *c) for t, x, c in zip(TIMES, journeys[j], costs[j].T)]
        print(f"  {name(j)}: " + "  ".join(f"{t:.3g}: {c:.3f} +/- {e:.3f}" for t, c, e in zip(TIMES[::2], *costs[j][:, ::2])))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {"D": args.diffusion, "period": PERIOD, "resolution": args.resolution, "seed": args.seed}
    write_csv(args.output_dir / "precision_long.csv", {"particles": args.particles} | shared | {"units": "height in kT; tilt in kT per period; cost over 2 kT"},
              dict(zip(("height", "tilt_over_critical", "tilt", "cost", "error", "exact", "rare_hops"), np.array(rows).T)))
    write_csv(args.output_dir / "precision_times.csv", {"particles": PARTS * args.particles} | shared | {"units": "height in kT; tilt in kT per period; friction in D / period^2; time in period^2 / D; cost over 2 kT"},
              dict(zip(("journey", "height", "tilt", "friction", "time", "mean_distance", "spread", "cost", "error"), np.array(times).T)))

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9), layout="constrained")
    heat = np.geomspace(0.005, 500, 50)
    a.plot(heat, 100 * np.sqrt(2 / heat), color=INK, linewidth=1.2, label="Least energy for this error, $2kT / \\epsilon^2$")
    for j, color, marker in zip(JOURNEYS[:3], (MUTED, BLUE, ORANGE), "so^"):
        far = journeys[j]
        a.plot(j[1] * far.mean(axis=1), 100 * far.std(axis=1) / far.mean(axis=1), marker, color=color, label=name(j))
    a.set_xscale("log")
    a.set_yscale("log")
    a.set(xlabel="Energy spent / kT (log scale)", ylabel="Relative error of the distance, % (log scale)", title="Precision has a price")
    for (h, ratios), color, marker in zip(TILTS.items(), (BLUE, ORANGE, AQUA), "os^"):
        fine = np.geomspace(0.3, 100, 150)
        b.plot(fine, [(lambda m: m[1] * f / m[0])(washboard_motion(h, f, PERIOD, args.diffusion)) for f in fine], color=color, linewidth=1.2)
        mine = np.array([r for r in rows if r[0] == h]).T
        b.errorbar(mine[2], mine[3], mine[4], fmt=marker, color=color, label=f"Bumps of {h:g} kT")
    fine = np.geomspace(0.3, 20, 60)
    b.plot(fine, hopping_cost(fine), "--", color=MUTED, linewidth=1.2, label="Rare hops")
    b.axhline(1, color=INK, linewidth=0.8, linestyle=":")
    b.set_xscale("log")
    b.set_yscale("log")
    b.set(xlabel="Tilt, in kT per period (log scale)", ylabel="Cost / least cost (log scale)", title="Long times: bumps make precision expensive")
    for ax, some, colors, title in ((c, JOURNEYS[:3], (MUTED, BLUE, ORANGE), "Without inertia: never below 1"),
                                    (d, JOURNEYS[3:], (MUTED, BLUE, ORANGE, AQUA, INK), "With inertia: cheaper than 1 at short times")):
        for j, color, marker in zip(some, colors, "so^vD"):
            ax.errorbar(TIMES, *costs[j], fmt=marker, color=color, label=name(j))
        ax.axhline(1, color=INK, linewidth=0.8, linestyle=":")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set(xlabel="Time D t / period$^2$ (log scale)", ylabel="Cost / least cost (log scale)", title=title)
    fine = np.geomspace(TIMES[0], TIMES[-1], 200)
    for friction, style in ((10.0, "-"), (50.0, "--")):
        d.plot(fine, coasting_cost(fine, friction), color=MUTED, linewidth=1.2, linestyle=style, label=f"No bumps, friction {friction:g}, theory")
    for ax in (a, b, c, d):
        ax.legend(fontsize=8)
    save_figure(fig, args.output_dir / "precision.png")


if __name__ == "__main__":
    main()
