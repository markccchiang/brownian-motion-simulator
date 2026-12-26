"""Self-propelled particles: walls that swimmers leave at a set angle, between push and bounce."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import aligned_disk_escape_time, mean_and_error, write_csv
from cases.circular_chamber import FULL, disk_escapes, step_time
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.self_propelled import random_headings
from simulation import GATE, MAX_SIGMA, WALL_X, leave_at, step_dt, step_with_contacts, swim, turn_away, uniform_right

ANGLES = (0, 10, 20, 30, 45, 60, 90)  # degrees from the wall: 0 lines swimmers up with it
RULES = ("push", *ANGLES, "bounce")
TURNINGS = (0.005, 0.05)
# Circular chamber of radius 1, swimmers at speed 1
OPENING, DISK_D, DISK_DT = 0.05, 1e-4, 0.005
LENGTHS = (2.0, 5.0, 10.0, 30.0, 100.0, 1000.0)  # persistence length
DISK_RULES = {  # guiding arc in radians, and the leaving angle elsewhere (None = mirrored)
    "Push": (FULL, None),
    "Bounce": (0.0, None),
    "Lines up": (0.0, 0.0),
    "Leaves at 30 degrees": (0.0, np.radians(30)),
    "Push near exit, bounce elsewhere": (1.0, None),
}


def turn(heading, away, rule):
    """Return headings after walls act by a rule: "push", "bounce", or a leaving angle in degrees."""
    if rule == "push":
        return heading
    if rule == "bounce":
        return turn_away(heading, away)
    return leave_at(heading, away, np.radians(rule))


def escape_times(exit_rule, other_rule, speed, turning, sigma, particles, diffusion, seed):
    """Return the time each swimmer takes to leave, with one rule for the exit wall and one for the others."""
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    positions = uniform_right(particles, rng)
    heading = random_headings(particles, rng)
    times = []
    i = 0
    while len(positions):
        i += 1
        move, heading = swim(heading, speed, turning, dt, rng)
        positions, away = step_with_contacts(positions, sigma, rng, GATE, move)
        if exit_rule == other_rule:
            heading = turn(heading, away, exit_rule)
        else:
            # In a corner, both walls act, the exit wall first.
            exit_wall = away[:, 0] == 1
            heading = turn(heading, np.column_stack((np.where(exit_wall, 1, 0), np.zeros(len(away)))), exit_rule)
            heading = turn(heading, np.column_stack((np.where(exit_wall, 0, away[:, 0]), away[:, 1])), other_rule)
        inside = positions[:, 0] >= WALL_X
        if not inside.all():
            times.extend([i * dt] * np.count_nonzero(~inside))
            positions, heading = positions[inside], heading[inside]
    return np.array(times)


def box_run(exit_rule, other_rule, turning, speed, sigma, particles, diffusion, seed):
    """Return the mean escape time from the box, and its standard error."""
    return mean_and_error(escape_times(exit_rule, other_rule, speed, turning, sigma, particles, diffusion, seed))


def disk_run(name, length, particles, seed):
    """Return the mean escape time from the circular chamber, and its standard error."""
    guide, angle = DISK_RULES[name]
    dt = step_time(length, DISK_DT)
    return mean_and_error(disk_escapes(guide, 1.0, 1 / length, OPENING, dt, particles, DISK_D, seed, angle=angle))


def main():
    parser = make_parser(__doc__, particles=700)
    parser.add_argument("--speed", type=positive(float), default=0.08, help="swimming speed in the box")
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step in the box")
    args = parser.parse_args()
    dt = step_dt(args.diffusion, args.sigma)
    if args.sigma > MAX_SIGMA or max(TURNINGS) * dt > 0.2 or args.speed * dt > args.sigma:
        parser.error("--sigma is too large for this diffusion constant or speed")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    # Swimmers that push on the other walls, but not on the exit wall, take too long to run.
    box = [(e, o, t) for t in TURNINGS for e in RULES for o in RULES if o != "push" or e == "push"]
    # So do slow turners that push on the whole wall of the circle.
    disk = [(name, length) for name in DISK_RULES for length in LENGTHS if name != "Push" or length <= 100]
    # Each run has its own random stream, so results don't depend on scheduling.
    seeds = np.random.SeedSequence(args.seed).spawn(len(box) + len(disk))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        disk_jobs = {k: pool.submit(disk_run, *k, args.particles, s) for k, s in zip(disk, seeds[len(box):])}
        box_jobs = {k: pool.submit(box_run, *k, args.speed, args.sigma, args.particles, args.diffusion, s) for k, s in zip(box, seeds)}
        box_found = {k: job.result() for k, job in box_jobs.items()}
        disk_found = {k: job.result() for k, job in disk_jobs.items()}

    missing = (np.nan, np.nan)
    tables = np.array([[[box_found.get((e, o, t), missing) for o in RULES] for e in RULES] for t in TURNINGS])
    for turning, table in zip(TURNINGS, tables):
        print(f"Box, turning rate {turning:g}: mean escape time. Rows: rule of the exit wall. Columns: rule of the other walls")
        print("        " + "".join(f"{o!s:>12}" for o in RULES))
        for e, row in zip(RULES, table):
            print(f"{e!s:>8}" + "".join(f"{f'{m:.0f} +/- {s:.0f}':>12}" for m, s in row))
        means = table[:, :, 0]
        same = np.diag(means)
        e, o = np.unravel_index(np.nanargmin(means), means.shape)
        print(f"Fastest with one rule: {RULES[np.argmin(same)]}, {same.min():.0f}. Fastest overall: {RULES[e]} on the exit wall, {RULES[o]} elsewhere, {means[e, o]:.0f}")
    limit = aligned_disk_escape_time(OPENING, 1.0)
    print(f"Circle: mean escape time (lined up, limit for slow turners: {limit:.2f})")
    print("length  " + "  ".join(f"{name:>32}" for name in DISK_RULES))
    for length in LENGTHS:
        cells = (disk_found.get((name, length), missing) for name in DISK_RULES)
        print(f"{length:6g}  " + "  ".join(f"{f'{m:.2f} +/- {s:.2f}':>32}" for m, s in cells))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    code = {rule: k for k, rule in enumerate(RULES)}
    rows = np.array([(t, code[e], code[o], *box_found[e, o, t]) for e, o, t in box])
    write_csv(
        args.output_dir / "wall_angles_box.csv",
        {
            "particles": args.particles, "D": args.diffusion, "speed": args.speed, "sigma": args.sigma, "seed": args.seed,
            "rules": ", ".join(f"{k} = {rule if isinstance(rule, str) else f'leave at {rule} degrees'}" for rule, k in code.items()),
        },
        dict(zip(("turning", "exit_rule", "other_rule", "escape_time", "escape_time_error"), rows.T)),
    )
    names = list(DISK_RULES)
    rows = np.array([(names.index(name), length, *disk_found[name, length]) for name, length in disk])
    write_csv(
        args.output_dir / "wall_angles_circle.csv",
        {
            "particles": args.particles, "D": DISK_D, "speed": 1, "radius": 1, "opening": OPENING, "seed": args.seed,
            "rules": ", ".join(f"{k} = {name.lower()}" for k, name in enumerate(names)),
        },
        dict(zip(("rule", "persistence_length", "escape_time", "escape_time_error"), rows.T)),
    )

    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 5.2), layout="constrained", width_ratios=(1.15, 1))
    means = tables[0, :, :, 0]
    logs = np.log(means)
    # Shorter times are darker.
    left.imshow(logs, cmap="Blues_r", vmin=np.nanmin(logs) - 0.3, vmax=np.nanmax(logs))
    middle = (np.nanmin(logs) + np.nanmax(logs)) / 2
    for (i, j), value in np.ndenumerate(means):
        dark = logs[i, j] < middle
        text = "too slow" if np.isnan(value) else f"{value:.0f}"
        left.text(j, i, text, ha="center", va="center", fontsize=7 if np.isnan(value) else 9,
                  color=MUTED if np.isnan(value) else "white" if dark else INK, fontweight="bold" if i == j else "normal")
    ticks = [r if isinstance(r, str) else f"{r}\u00b0" for r in RULES]
    left.set_xticks(range(len(RULES)), ticks)
    left.set_yticks(range(len(RULES)), ticks)
    left.grid(False)
    left.set(xlabel="Rule of the other walls", ylabel="Rule of the exit wall",
             title=f"Box, turning rate {TURNINGS[0]:g}: mean escape time (bold: one rule for all walls)")
    for name, color, marker in zip(DISK_RULES, (BLUE, ORANGE, INK, MUTED, AQUA), "osDv^"):
        points = np.array([(length, *disk_found[name, length]) for length in LENGTHS if (name, length) in disk_found])
        right.errorbar(*points.T, fmt=marker + "-", color=color, linewidth=1.2, label=name)
    right.axhline(limit, color=INK, linewidth=1, linestyle=":", label="Lines up, limit (Angelani)")
    right.set_xscale("log")
    right.set_yscale("log")
    right.set_yticks((5, 10, 20, 50, 100, 200, 400), ("5", "10", "20", "50", "100", "200", "400"))
    right.yaxis.minorticks_off()
    right.set(xlabel="Persistence length / radius (log scale)", ylabel="Mean escape time x speed / radius (log scale)",
              ylim=(3, 1500), title="Circular chamber")
    right.legend(fontsize=8, ncols=2, loc="upper center")
    save_figure(fig, args.output_dir / "wall_angles.png")


if __name__ == "__main__":
    main()
