"""Single-file diffusion: particles that cannot pass each other in a narrow channel spread much more slowly."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import mean_and_error, single_file_law, single_file_msd, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.crowded_swimmers import push_apart
from simulation import reflect, step_dt

DENSITY = 5.0  # points per length
TIMES = np.geomspace(0.1, 1e4, 16)
FILE = 400  # points on a ring
SMALL_RINGS = (10, 40)
RADIUS = 0.1  # of the disks
SPACING = 0.4  # length of channel per disk; in single file, the free length per disk is as for the points
WIDTHS = (1.0, 1.8, 2.2, 3.0)  # of the channel, in diameters of the disks; from 2 on, they can pass each other
DISKS = 100  # on each ring
NEIGHBOURS = 6
FRAME = 0.25  # time between saved positions
LAGS = np.unique(np.round(np.geomspace(0.25, 400, 18) / FRAME).astype(int))


def move_points(start, length, time, diffusion, rng):
    """Return positions after any time of points on rings that cannot pass each other, without error from finite steps.

    Points that collide do the same as points that pass and swap names. So all move freely, and then
    the names are given back in the first order. Rows are rings, and points are sorted along them.
    """
    free = start + rng.normal(scale=np.sqrt(2 * diffusion * time), size=start.shape)
    laps = np.floor(free / length).astype(int)
    order = np.sort(free - laps * length, axis=1)
    number = start.shape[1]
    # Together the points have made this many laps, which shifts the names along the ring.
    names = np.arange(number) + laps.sum(axis=1)[:, None]
    return np.take_along_axis(order, names % number, axis=1) + length * (names // number)


def points_msd(number, times, rings, even, diffusion, seed):
    """Return the mean squared displacement and its standard error at each time, from random or even starting positions."""
    rng = np.random.default_rng(seed)
    length = number / DENSITY
    found = []
    for t in times:
        if even:
            start = np.tile((np.arange(number) + 0.5) / DENSITY, (rings, 1))
        else:
            start = np.sort(rng.uniform(0, length, size=(rings, number)), axis=1)
        moved = move_points(start, length, t, diffusion, rng)
        found.append(mean_and_error(((moved - start) ** 2).mean(axis=1)))
    return np.array(found).T


def channel_displacements(width, sigma, rings, duration, diffusion, seed):
    """Return the mean squared displacement along the channel of the disks in each ring at the times LAGS * FRAME.

    The channel is a ring. Overlapping disks are pushed apart after each step.
    """
    rng = np.random.default_rng(seed)
    length = DISKS * SPACING
    room = (width - 1) * RADIUS  # how far a centre can be from the middle of the channel
    every = int(np.ceil(FRAME / step_dt(diffusion, sigma)))
    sigma = np.sqrt(2 * diffusion * FRAME / every)
    # Random places in single file: points in the free length, with the disks put back between them.
    x = np.sort(rng.uniform(0, length - 2 * RADIUS * DISKS, size=(rings, DISKS)), axis=1) + 2 * RADIUS * np.arange(DISKS)
    positions = np.column_stack((x.ravel(), rng.uniform(-room, room, size=x.size)))
    ring = np.repeat(np.arange(rings), DISKS)
    first = (np.arange(DISKS)[:, None] * np.ones(NEIGHBOURS, dtype=int)).ravel()
    second = (np.arange(DISKS)[:, None] + np.arange(1, NEIGHBOURS + 1)).ravel() % DISKS
    first, second = ((k + DISKS * np.arange(rings)[:, None]).ravel() for k in (first, second))
    settle, frames = round(0.2 * duration / FRAME), round(duration / FRAME)
    saved = np.empty((frames + 1, len(positions)))
    for i in range(settle + frames + 1):
        if i >= settle:
            saved[i - settle] = positions[:, 0]
        for _ in range(every):
            positions = positions + rng.normal(scale=sigma, size=positions.shape)
            positions[:, 1] = reflect(positions[:, 1], -room, room) if room else 0.0
            order = np.lexsort((positions[:, 0] % length, ring))
            positions = push_apart(positions, (order[first], order[second]), RADIUS, period=length)
            positions[:, 1] = np.clip(positions[:, 1], -room, room)
    found = []
    for lag in LAGS:
        moved = (saved[lag:] - saved[:-lag]) ** 2
        found.append(moved.mean(axis=0).reshape(rings, DISKS).mean(axis=1))
    return np.array(found)


def main():
    parser = make_parser(__doc__, particles=400000)
    parser.add_argument("--sigma", type=positive(float), default=0.0875, help="standard deviation of a step of the disks / their radius")
    parser.add_argument("--rings", type=positive(int), default=8, help="number of channels in each of two runs per width")
    parser.add_argument("--duration", type=positive(float), default=2000.0, help="time for which the disks are followed")
    args = parser.parse_args()
    if args.sigma > 0.35:
        parser.error("--sigma must be at most 0.35")
    if args.particles < 2 * FILE or args.rings < 2 or args.duration < 2 * LAGS[-1] * FRAME:
        parser.error(f"--particles must be at least {2 * FILE}, --rings at least 2 and --duration at least {2 * LAGS[-1] * FRAME:g}")

    seeds = iter(np.random.SeedSequence(args.seed).spawn(2 + len(SMALL_RINGS) + 2 * len(WIDTHS)))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        random = pool.submit(points_msd, FILE, TIMES, args.particles // FILE, False, args.diffusion, next(seeds))
        even = pool.submit(points_msd, FILE, TIMES, args.particles // FILE, True, args.diffusion, next(seeds))
        small = {n: pool.submit(points_msd, n, TIMES, args.particles // n, False, args.diffusion, next(seeds)) for n in SMALL_RINGS}
        channels = {
            w: [pool.submit(channel_displacements, w, args.sigma * RADIUS, args.rings, args.duration, args.diffusion, next(seeds)) for _ in range(2)]
            for w in WIDTHS
        }
        random, even = random.result(), even.result()
        small = {n: job.result() for n, job in small.items()}
        channels = {w: np.array(mean_and_error(np.hstack([job.result() for job in jobs]), axis=1)) for w, jobs in channels.items()}

    exact = np.array([single_file_msd(t, DENSITY, args.diffusion) for t in TIMES])
    law = single_file_law(TIMES, DENSITY, args.diffusion)
    print("Points: mean squared displacement")
    for i, t in enumerate(TIMES):
        print(f"  t = {t:8.2f}: random start {random[0, i]:.5f} +/- {random[1, i]:.5f} (exact {exact[i]:.5f}, long-time law {law[i]:.5f}), "
              f"even start {even[0, i]:.5f} +/- {even[1, i]:.5f} (law {law[i] / np.sqrt(2):.5f}), free {2 * args.diffusion * t:.5f}, "
              + ", ".join(f"{n} on a ring {small[n][0, i]:.5f} (centre of mass {2 * args.diffusion * t / n:.5f})" for n in SMALL_RINGS))
    lags = LAGS * FRAME
    line = np.array([single_file_msd(t, DENSITY, args.diffusion) for t in lags])
    print("Disks in channels: mean squared displacement for each width in diameters")
    for i, t in enumerate(lags):
        print(f"  t = {t:7.2f}: " + ", ".join(f"{w:g}: {m[0, i]:.5f} +/- {m[1, i]:.5f}" for w, m in channels.items()) + f"  (line, exact: {line[i]:.5f})")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {"D": args.diffusion, "seed": args.seed}
    points = {"t": TIMES, "random_start": random[0], "random_start_error": random[1], "exact": exact, "long_time_law": law, "even_start": even[0], "even_start_error": even[1]}
    for n in SMALL_RINGS:
        points |= {f"ring_of_{n}": small[n][0], f"ring_of_{n}_error": small[n][1]}
    write_csv(args.output_dir / "single_file_points.csv", shared | {"particles": args.particles, "density": DENSITY, "points on a ring": FILE}, points)
    disks = {"t": lags, "line_exact": line}
    for w in WIDTHS:
        disks |= {f"width_{w:g}": channels[w][0], f"width_{w:g}_error": channels[w][1]}
    write_csv(
        args.output_dir / "single_file_channels.csv",
        shared | {"radius": RADIUS, "length per disk": SPACING, "disks on a ring": DISKS, "rings": 2 * args.rings, "duration": args.duration, "sigma / radius": args.sigma, "widths": "in diameters"},
        disks,
    )

    fig, (a, b, c) = plt.subplots(1, 3, figsize=(15, 5), layout="constrained")
    fine = np.geomspace(TIMES[0], TIMES[-1], 60)
    curve = np.array([single_file_msd(t, DENSITY, args.diffusion) for t in fine])
    a.plot(fine, 2 * args.diffusion * fine, "--", color=MUTED, linewidth=1.2, label="Free diffusion, 2 D t")
    a.plot(fine, curve, color=INK, label="Exact, random start")
    a.plot(fine, single_file_law(fine, DENSITY, args.diffusion) / np.sqrt(2), ":", color=ORANGE, label="Long-time law, even start")
    a.errorbar(TIMES, *random, fmt="o", color=BLUE, label="Random start")
    a.errorbar(TIMES, *even, fmt="s", color=ORANGE, label="Evenly spaced start")
    a.set_ylim(5e-4, 20)
    a.set_title("Points on a line that cannot pass")
    b.plot(fine, curve, color=INK, label="Endless line, exact")
    for n, color, marker in zip(SMALL_RINGS, (ORANGE, BLUE), "so"):
        b.errorbar(TIMES, *small[n], fmt=marker, color=color, label=f"{n} points on a ring")
        b.plot(fine, 2 * args.diffusion * fine / n, "--", color=color, linewidth=1.2, label=f"Centre of mass of {n}, 2 D t / {n}")
    b.set_ylim(5e-4, 20)
    b.set_title("Small rings: all move together in the end")
    c.plot(fine, 2 * args.diffusion * fine, "--", color=MUTED, linewidth=1.2, label="Free diffusion, 2 D t")
    c.plot(fine, curve, color=INK, label="Exact, on a line")
    for w, color, marker in zip(WIDTHS, (BLUE, INK, ORANGE, AQUA), "oDs^"):
        c.errorbar(lags, *channels[w], fmt=marker, color=color, markerfacecolor="white" if w >= 2 else color, label=f"{w:g} diameter{'s' * (w != 1)} wide")
    c.set_xlim(0.15, 700)
    c.set_ylim(1e-3, 7)
    c.set_title("Disks in a channel: passing brings back diffusion")
    for ax in (a, b, c):
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set(xlabel="Time t (log scale)", ylabel="Mean squared displacement (log scale)")
        ax.legend(fontsize=8)
    save_figure(fig, args.output_dir / "single_file.png")


if __name__ == "__main__":
    main()
