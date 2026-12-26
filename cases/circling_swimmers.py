"""Self-propelled particles that swim in circles: does the guided rule still win in the box?"""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import circling_disk_escape_time, mean_and_error, write_csv
from cases.circular_chamber import FULL, disk_escapes
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_checks import RULES, SINGLE, escape_times
from simulation import step_sigma

SPEED = 0.08
STRAIGHT = np.inf
RADII = (STRAIGHT, 16.0, 8.0, 5.0, 4.0, 3.0, 2.5, 2.0, 1.5, 1.0, 0.7, 0.5)  # radius of the swimming circle
RUN_LENGTHS = (1.6, 4.0, 10.0, 25.0, 100.0, 400.0)
SEARCH = 4  # the search for the best run length uses this many times fewer swimmers

# Swimmers with almost no noise that push on all walls. Tighter circles never get to the exit.
QUIET = (8.0, 5.0, 4.0, 3.0, 2.5, 2.3)
QUIET_DIFFUSION, QUIET_DT, QUIET_RUN = 1e-5, 0.1, 1e5

# Circular chamber of Upadhyaya and Akella (2024) with a radius of 35 um, a speed of 31.4 um/s,
# D = 0.22 um^2/s and Dr = 0.16 / s, in units of the radius and the speed.
DISK_CIRCLING = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.5, 1.75)
DISK_OPENING = np.radians(20)
DISK_NOISE = {"Published noise": (0.16 * 35 / 31.4, 0.22 / (35 * 31.4)), "Almost no noise": (1e-4, 1e-7)}


def run_lengths(rule, radius):
    """Return the run lengths to try. Straight swimmers with long runs get stuck if they push on all walls."""
    return RUN_LENGTHS[:3] if rule == "Push" and radius > 10 else RUN_LENGTHS


def box_time(rule, radius, run_length, sigma, particles, diffusion, seed):
    """Return speed times the mean escape time from the box, and its standard error."""
    times = escape_times(rule, run_length, SPEED, 0.0, 0.0, False, sigma, particles, diffusion, seed, SPEED / radius)
    return tuple(SPEED * np.array(mean_and_error(times)))


def disk_time(circling, turning, diffusion, dt, particles, seed):
    """Return the mean escape time from a disk of radius 1 at speed 1, and its standard error."""
    return mean_and_error(disk_escapes(FULL, 1.0, turning, DISK_OPENING, dt, particles, diffusion, seed, circling=circling))


def main():
    parser = make_parser(__doc__, particles=2000)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step in the box")
    parser.add_argument("--dt", type=positive(float), default=0.009, help="time step in the disk")
    args = parser.parse_args()
    if args.sigma > 0.05 or args.dt > 0.02:
        parser.error("--sigma must be at most 0.05 and --dt at most 0.02")
    if args.particles < 400:
        parser.error("--particles must be at least 400")

    options = [(rule, a) for a in RADII for rule in RULES]
    search = [(*k, length) for k in options for length in run_lengths(*k)]
    disk = [(name, w) for name in DISK_NOISE for w in DISK_CIRCLING if name == "Published noise" or 0.2 <= w < 1]
    # Each run has its own random stream. The chosen run lengths are run again with new
    # random numbers, because the smallest of several noisy times is too small on average.
    seeds = iter(np.random.SeedSequence(args.seed).spawn(len(search) + len(options) + len(QUIET) + len(disk)))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        few = args.particles // SEARCH
        jobs = {k: pool.submit(box_time, *k, args.sigma, few, args.diffusion, next(seeds)) for k in search}
        found = {k: job.result()[0] for k, job in jobs.items()}
        chosen = {k: min(run_lengths(*k), key=lambda length: found[*k, length]) for k in options}
        jobs = {k: pool.submit(box_time, *k, chosen[k], args.sigma, args.particles, args.diffusion, next(seeds)) for k in options}
        quiet = [
            pool.submit(box_time, "Push", a, QUIET_RUN, step_sigma(QUIET_DIFFUSION, QUIET_DT), args.particles, QUIET_DIFFUSION, next(seeds))
            for a in QUIET
        ]
        disks = {k: pool.submit(disk_time, k[1], *DISK_NOISE[k[0]], args.dt, args.particles, next(seeds)) for k in disk}
        times = {k: job.result() for k, job in jobs.items()}
        quiet = np.array([job.result() for job in quiet])
        disks = {k: job.result() for k, job in disks.items()}

    print("Disk: escape time in units of radius / speed")
    for name, w in disk:
        theory = f"  without noise {circling_disk_escape_time(DISK_OPENING, w):.2f}" if 0 < w < 1 else ""
        print(f"  {name:16} circling x radius / speed {w:4g}: {disks[name, w][0]:6.2f} +/- {disks[name, w][1]:.2f}{theory}")
    print("Box: speed x mean escape time at the best run length (in brackets)")
    print(f"{'circle radius':14}" + "".join(f"{rule:>38}" for rule in RULES) + "   gains of the guided rules")
    names = list(RULES)
    gains = {}
    for a in RADII:
        best = min((times[rule, a] for rule in names[:SINGLE]), key=lambda pair: pair[0])
        for rule in names[SINGLE:]:
            m, e = times[rule, a]
            gains[rule, a] = (best[0] / m, best[0] / m * np.hypot(best[1] / best[0], e / m))
        cells = "".join(f"{'{:.1f} +/- {:.1f} ({:g})'.format(*times[rule, a], chosen[rule, a]):>38}" for rule in names)
        print(f"{a:<14g}{cells}   " + "  ".join("{:.2f} +/- {:.2f}".format(*gains[rule, a]) for rule in names[SINGLE:]))
    print("Box, push, almost no noise: " + ", ".join(f"{a:g}: {m:.1f} +/- {e:.1f}" for a, (m, e) in zip(QUIET, quiet)))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {"particles": args.particles, "seed": args.seed}
    rows = np.array([(a, names.index(rule), chosen[rule, a], *times[rule, a]) for rule, a in options])
    write_csv(
        args.output_dir / "circling_swimmers.csv",
        shared | {"D": args.diffusion, "speed": SPEED, "sigma": args.sigma, "rules": ", ".join(f"{k} = {r.lower()}" for k, r in enumerate(names))},
        dict(zip(("circle_radius", "rule", "run_length", "speed_x_escape_time", "error"), rows.T)),
    )
    write_csv(
        args.output_dir / "circling_swimmers_quiet.csv",
        shared | {"D": QUIET_DIFFUSION, "speed": SPEED, "run length": QUIET_RUN, "dt": QUIET_DT, "rule": "push"},
        dict(zip(("circle_radius", "speed_x_escape_time", "error"), np.column_stack((QUIET, quiet)).T)),
    )
    rows = np.array([(w, *DISK_NOISE[name], *disks[name, w]) for name, w in disk])
    write_csv(
        args.output_dir / "circling_swimmers_disk.csv",
        shared | {"radius": 1, "speed": 1, "opening": f"{DISK_OPENING:.6g}", "dt": args.dt, "rule": "push"},
        dict(zip(("circling", "Dr", "D", "escape_time", "error"), rows.T)),
    )

    fig, (left, middle, right) = plt.subplots(1, 3, figsize=(14, 5.4), layout="constrained")
    for name, color, marker in zip(DISK_NOISE, (BLUE, AQUA), "o^"):
        w = np.array([k[1] for k in disk if k[0] == name])
        left.errorbar(w, *np.array([disks[name, k] for k in w]).T, fmt=marker + "-", color=color, linewidth=1.2, label=name)
    w = np.linspace(0.15, 0.999, 200)
    left.plot(w, circling_disk_escape_time(DISK_OPENING, w), "--", color=INK, linewidth=1.2, label="Theory without noise")
    left.set_ylim(0, None)
    left.set(xlabel="Chamber radius / radius of the swimming circle", ylabel="Speed x mean escape time / chamber radius",
             title="Circular chamber, push on all walls")
    left.legend()

    x = np.array([32.0, *RADII[1:]])
    for rule, color, marker in zip(RULES, (BLUE, ORANGE, INK, AQUA, AQUA), "osD^v"):
        middle.errorbar(x, *np.array([times[rule, a] for a in RADII]).T, fmt=marker + "-", color=color, linewidth=1.2,
                        markerfacecolor="white" if marker == "v" else color, label=rule)
    middle.errorbar(QUIET, *quiet.T, fmt="o:", color=MUTED, linewidth=1.2, markersize=4, label="Push, almost no noise")
    middle.set_yscale("log")
    middle.set_yticks((10, 20, 50, 100), ("10", "20", "50", "100"))
    middle.yaxis.minorticks_off()
    middle.set(ylabel="Speed x mean escape time (log scale)", title="Box, each rule at its best run length")
    fig.legend(*middle.get_legend_handles_labels(), loc="outside lower center", ncols=6)
    for rule, marker in zip(names[SINGLE:], "^v"):
        right.errorbar(x, *np.array([gains[rule, a] for a in RADII]).T, fmt=marker + "-", color=AQUA, linewidth=1.2,
                       markerfacecolor="white" if marker == "v" else AQUA)
    right.axhline(1, color=INK, linewidth=1, linestyle="--")
    right.set_ylim(0, None)
    right.set(ylabel="Times faster than the best single rule", title="Gain of the guided rules in the box")
    for ax in (middle, right):
        ax.set_xscale("log")
        ax.set_xticks((32, 16, 8, 4, 2, 1, 0.5), ("straight", "16", "8", "4", "2", "1", "0.5"))
        ax.xaxis.minorticks_off()
        ax.invert_xaxis()
        ax.set_xlabel("Radius of the swimming circle (log scale)")
    save_figure(fig, args.output_dir / "circling_swimmers.png")


if __name__ == "__main__":
    main()
