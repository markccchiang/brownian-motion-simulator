"""Tilted washboard: on a bumpy slope, particles can spread many times faster than in free diffusion."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import mean_and_error, washboard_motion, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from simulation import washboard_step

PERIOD = 1.0
# Height of the bumps in kT (half the way from bottom to top), and tilts over the critical tilt, at which the last dips disappear.
TILTS = {
    2.0: (0.25, 0.5, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0),
    5.0: (0.5, 0.7, 0.8, 0.9, 1.0, 1.1, 1.25, 1.5, 2.0),
    20.0: (0.8, 0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.25, 1.5, 2.0),
}
PEAK_HEIGHTS = (1.0, 10.0, 40.0)  # more heights at the critical tilt
SETTLE, MEASURE = 5, 20  # mean number of periods that particles move before (at least) and during the measurement
PATHS = 8


def critical_tilt(height):
    """Return the tilt, in kT per length, above which the potential has no dips."""
    return 2 * np.pi * height / PERIOD


def time_step(height, ratio, resolution, diffusion):
    """Return the time step: a share of the shortest relaxation time, and less for particles that slide fast."""
    return resolution / (diffusion * height * (2 * np.pi / PERIOD) ** 2 * max(1.0, ratio) ** 2)


def slide(height, ratio, resolution, particles, diffusion, seed, paths=0):
    """Return the drift speed and the diffusion constant with their standard errors, and times and positions of some paths.

    Particles start in a dip.
    """
    rng = np.random.default_rng(seed)
    tilt = ratio * critical_tilt(height)
    dt = time_step(height, ratio, resolution, diffusion)
    hop = PERIOD / washboard_motion(height, tilt, PERIOD, diffusion)[0]  # mean time per period
    # Fast particles move in step at first, until diffusion has spread them over a period.
    spread_out = 4 / (diffusion * (2 * np.pi / PERIOD) ** 2)
    settle, measure = int(np.ceil((SETTLE * hop + spread_out) / dt)), int(np.ceil(MEASURE * hop / dt))
    x = np.full(particles, PERIOD / 2)
    every = max(1, (settle + measure) // 1000)
    saved = []
    for i in range(settle + measure):
        if i == settle:
            start = x
        if paths and i % every == 0:
            saved.append(x[:paths])
        x = washboard_step(x, height, tilt, PERIOD, diffusion, dt, rng)
    time = measure * dt
    speed = mean_and_error((x - start) / time)
    # The variance grows steadily once the start is forgotten.
    spread = mean_and_error(((x - x.mean()) ** 2 - (start - start.mean()) ** 2) / (2 * time))
    return (*speed, *spread), every * dt * np.arange(len(saved)), np.array(saved)


def main():
    parser = make_parser(__doc__, particles=10000)
    parser.add_argument("--resolution", type=positive(float), default=0.1, help="time step / shortest relaxation time")
    args = parser.parse_args()
    if args.resolution > 0.5:
        parser.error("--resolution must be at most 0.5")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    options = [(h, r) for h, ratios in TILTS.items() for r in ratios] + [(h, 1.0) for h in PEAK_HEIGHTS]
    seeds = np.random.SeedSequence(args.seed).spawn(len(options) + 1)
    exact = {(h, r): washboard_motion(h, r * critical_tilt(h), PERIOD, args.diffusion) for h, r in options}
    # Slow particles take longest and start first.
    order = sorted(zip(options, seeds), key=lambda item: exact[item[0]][0] * time_step(*item[0], args.resolution, args.diffusion))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = {o: pool.submit(slide, *o, args.resolution, args.particles, args.diffusion, seed) for o, seed in order}
        found = {o: np.array(job.result()[0]) for o, job in jobs.items()}
    _, times, paths = slide(20.0, 0.95, args.resolution, PATHS, args.diffusion, seeds[-1], paths=PATHS)

    print("Drift speed, and diffusion constant over D")
    for o in options:
        v, dv, d, dd = found[o]
        print(f"  height {o[0]:4g} kT, tilt {o[1]:4g} x critical: speed {v:.5f} +/- {dv:.5f} (exact {exact[o][0]:.5f}), "
              f"D_eff / D {d / args.diffusion:7.3f} +/- {dd / args.diffusion:.3f} (exact {exact[o][1] / args.diffusion:.3f})")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = np.array([(*o, *found[o][:2], exact[o][0], *found[o][2:], exact[o][1]) for o in options])
    write_csv(
        args.output_dir / "washboard.csv",
        {"particles": args.particles, "D": args.diffusion, "period": PERIOD, "resolution": args.resolution, "seed": args.seed, "units": "height in kT"},
        dict(zip(("height", "tilt_over_critical", "speed", "speed_error", "speed_exact", "diffusion", "diffusion_error", "diffusion_exact"), rows.T)),
    )

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9), layout="constrained")
    a.plot(times, paths, linewidth=1)
    a.set(xlabel="Time t", ylabel="Position x / period", title="Eight particles just below the critical tilt, bumps of 20 kT")
    for (h, ratios), color, marker in zip(TILTS.items(), (BLUE, ORANGE, AQUA), "os^"):
        fine = np.linspace(ratios[0], ratios[-1], 120)
        curve = np.array([washboard_motion(h, r * critical_tilt(h), PERIOD, args.diffusion) for r in fine]).T
        values = np.array([found[h, r] for r in ratios]).T
        free = args.diffusion * critical_tilt(h) * np.array(ratios)
        b.plot(fine, curve[0] / (args.diffusion * critical_tilt(h) * fine), color=color, linewidth=1.2)
        b.errorbar(ratios, values[0] / free, values[1] / free, fmt=marker, color=color, label=f"Bumps of {h:g} kT")
        c.plot(fine, curve[1] / args.diffusion, color=color, linewidth=1.2)
        c.errorbar(ratios, values[2] / args.diffusion, values[3] / args.diffusion, fmt=marker, color=color, label=f"Bumps of {h:g} kT")
    b.set(xlabel="Tilt / critical tilt", ylabel="Drift speed / speed without bumps", title="Drift: simulation (points) and theory (lines)")
    c.axhline(1, color=MUTED, linewidth=1.2, linestyle="--", label="Free diffusion")
    c.set_yscale("log")
    c.set(xlabel="Tilt / critical tilt", ylabel="Diffusion constant / D (log scale)", title="Spreading: fastest near the critical tilt")
    heights = sorted(h for h, r in options if r == 1.0)
    fine = np.geomspace(0.5, 60, 60)
    d.plot(fine, [washboard_motion(h, critical_tilt(h), PERIOD, args.diffusion)[1] / args.diffusion for h in fine], color=INK, label="Theory")
    d.errorbar(heights, *(np.array([found[h, 1.0][2:] for h in heights]).T / args.diffusion), fmt="o", color=BLUE, label="Simulation")
    last = washboard_motion(60.0, critical_tilt(60.0), PERIOD, args.diffusion)[1] / args.diffusion
    d.plot(fine, last * (fine / 60) ** (2 / 3), "--", color=MUTED, linewidth=1.2, label="Slope 2/3")
    d.set_xscale("log")
    d.set_yscale("log")
    d.set(xlabel="Height of the bumps / kT (log scale)", ylabel="Diffusion constant / D (log scale)", title="At the critical tilt")
    for ax in (b, c, d):
        ax.legend(fontsize=8)
    save_figure(fig, args.output_dir / "washboard.png")


if __name__ == "__main__":
    main()
