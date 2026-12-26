"""Self-propelled particles: why do single wall rules let swimmers out faster in a crowd?"""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import hard_disk_pressure, mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.crowded_swimmers import AREA, BLOCKS, RADIUS, SETTLE, SPEED, push_apart
from cases.guided_checks import RULES, WIDTH, disk_step, turn_from
from cases.self_propelled import random_headings
from simulation import WALL_X, X_MAX, Y_MAX, Y_MIN, step_dt, swim

LOW, HIGH = np.array((WALL_X + RADIUS, Y_MIN + RADIUS)), np.array((X_MAX - RADIUS, Y_MAX - RADIUS))
RUN_LENGTH = 4.0  # best or nearly best for all three rules
COVERAGES = (0.0, 0.1, 0.2, 0.35, 0.5)
DENSE = COVERAGES[-1]
PASSIVE = "Not swimming"
KINDS = ("Push", "Bounce", "Lines up", PASSIVE)
# Effects of the crowd that can be switched off.
KNOCKS = "no knocks at walls"
ROOM = "unlimited room at walls"
SHOVES = "no shoves out"
CHANGES = {"Push": ((KNOCKS,), (ROOM,), (SHOVES,), (ROOM, SHOVES)), "Bounce": ((SHOVES,),), "Lines up": ((SHOVES,),)}


def held_at_wall(positions, heading):
    """Tell which swimmers are within half a radius of a wall and head into it."""
    along = np.column_stack((np.cos(heading), np.sin(heading)))
    low = (positions < LOW + RADIUS / 2) & (along < 0)
    high = (positions > HIGH - RADIUS / 2) & (along > 0)
    low[:, 0] &= np.abs(positions[:, 1]) > WIDTH / 2  # the exit is not a wall
    return (low | high).any(axis=1)


def crowd(kind, coverage, off, distance, sigma, swimmers, diffusion, seed):
    """Return speed times the mean escape time, its standard error, and the share of swimmers held at walls.

    The number of swimmers stays constant: one that leaves is put back anywhere in the chamber, and pushed
    off others in the next steps. The effects in off are switched off:
    KNOCKS: collisions don't move swimmers held at a wall. ROOM: swimmers held at a wall pass through all others.
    SHOVES: collisions don't move swimmers in the exit outwards.
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    exit_rule, other_rule = RULES["Push" if kind == PASSIVE else kind]
    speed = 0.0 if kind == PASSIVE else SPEED
    number = max(1, round(coverage * AREA / (np.pi * RADIUS**2)))
    chambers = -(-swimmers // number) if number > 1 else 4 * swimmers
    pairs = np.triu_indices(number, 1)
    pairs = [(k + number * np.arange(chambers)[:, None]).ravel() for k in pairs]
    positions = rng.uniform(LOW, HIGH, size=(number * chambers, 2))
    for _ in range(300):
        positions = np.clip(push_apart(positions, pairs, RADIUS, 1), LOW, HIGH)
    heading = random_headings(len(positions), rng)
    steps = round(distance / (SPEED * dt))
    escapes, held = np.zeros(steps), np.zeros(steps)
    for k in range(steps):
        at_wall = held_at_wall(positions, heading)
        held[k] = at_wall.mean()
        move, heading = swim(heading, speed, SPEED / RUN_LENGTH, dt, rng)
        move = move + rng.normal(scale=sigma, size=positions.shape)
        if number > 1:
            wanted = positions + move
            if ROOM in off:  # far away from all others
                wanted[at_wall] = np.column_stack((100 + np.flatnonzero(at_wall), np.zeros(np.count_nonzero(at_wall))))
            shove = push_apart(wanted, pairs, RADIUS) - wanted
            if KNOCKS in off:
                shove[at_wall] = 0
            if SHOVES in off:
                in_exit = (positions[:, 0] < LOW[0]) & (np.abs(positions[:, 1]) < WIDTH / 2)
                shove[in_exit, 0] = np.maximum(shove[in_exit, 0], 0)
            move += shove
        positions, exit_wall, others = disk_step(positions, move, RADIUS, (-WIDTH / 2, WIDTH / 2))
        heading = turn_from(heading, exit_wall, exit_rule)
        for axis in np.eye(2):
            heading = turn_from(heading, others * axis, other_rule)
        left = np.flatnonzero(positions[:, 0] < WALL_X)
        escapes[k] = len(left)
        positions[left] = rng.uniform(LOW, HIGH, size=(len(left), 2))
        heading[left] = random_headings(len(left), rng)
    start = int(SETTLE * steps)
    rate, error = mean_and_error([block.mean() for block in np.array_split(escapes[start:] / (len(positions) * dt), BLOCKS)])
    return SPEED / rate, SPEED / rate * error / rate, held[start:].mean()


def combine(runs):
    """Return the mean time of several runs, its standard error, and the mean share at walls."""
    times, errors, held = np.array(runs).T
    return times.mean(), np.sqrt((errors**2).sum()) / len(runs), held.mean()


def main():
    parser = make_parser(__doc__, particles=150)
    parser.add_argument("--sigma", type=positive(float), default=0.175, help="standard deviation of a diffusive step / radius of the swimmers")
    parser.add_argument("--distance", type=positive(float), default=200.0, help="distance that each swimmer swims in a run")
    args = parser.parse_args()
    if args.sigma > 0.35:
        parser.error("--sigma must be at most 0.35")
    if args.particles < 50 or args.distance < 20:
        parser.error("--particles must be at least 50 and --distance at least 20")

    options = [(kind, DENSE, off) for kind in CHANGES for off in CHANGES[kind]] + [(kind, c, ()) for c in COVERAGES[::-1] for kind in KINDS]
    jobs = [(option, k) for option in options for k in range(4 if option[1] == DENSE else 2)]
    # Each run has its own random stream, so results don't depend on scheduling.
    seeds = np.random.SeedSequence(args.seed).spawn(len(jobs))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        futures = [
            pool.submit(crowd, *option, args.distance, args.sigma * RADIUS, args.particles, args.diffusion, seed)
            for (option, _), seed in zip(jobs, seeds)
        ]
        runs = {}
        for (option, _), future in zip(jobs, futures):
            runs.setdefault(option, []).append(future.result())
    found = {option: combine(results) for option, results in runs.items()}

    print("Speed x mean escape time, and share of swimmers held at walls")
    for (kind, c, off), (m, e, held) in sorted(found.items(), key=lambda item: (KINDS.index(item[0][0]), item[0][1], len(item[0][2]))):
        print(f"  {kind:12} coverage {c:4g} {', '.join(off) or 'all effects':40} {m:6.1f} +/- {e:4.1f}  held {held:.3f}  time not held {m * (1 - held):.1f}")
    alone = found[PASSIVE, 0.0, ()][0]
    print("Not swimming, estimate from the pressure:", ", ".join(f"{c:g}: {alone / hard_disk_pressure(c):.1f}" for c in COVERAGES))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    effects = (KNOCKS, ROOM, SHOVES)
    rows = np.array([(KINDS.index(kind), c, *(effect in off for effect in effects), *found[kind, c, off]) for kind, c, off in options])
    write_csv(
        args.output_dir / "crowd_causes.csv",
        {
            "swimmers (at least)": args.particles, "D": args.diffusion, "speed": SPEED, "radius": RADIUS, "sigma / radius": args.sigma,
            "distance swum": args.distance, "run length": RUN_LENGTH, "seed": args.seed, "exit width": WIDTH,
            "kinds": ", ".join(f"{i} = {kind.lower()}" for i, kind in enumerate(KINDS)),
        },
        dict(zip(("kind", "coverage", "no_knocks", "unlimited_room", "no_shoves", "speed_x_escape_time", "error", "share_held_at_walls"), rows.T)),
    )

    fig, (a, b, c) = plt.subplots(1, 3, figsize=(15, 4.8), layout="constrained", width_ratios=(1, 0.9, 1.1))
    x = 100 * np.array(COVERAGES)
    for kind, color, marker in zip(KINDS, (BLUE, ORANGE, INK, AQUA), "osD^"):
        times = np.array([found[kind, k, ()] for k in COVERAGES]).T
        a.errorbar(x, times[0] / times[0, 0], times[1] / times[0, 0], fmt=marker + "-", color=color, linewidth=1.2, label=kind)
        b.plot(x, 100 * times[2], marker + "-", color=color, linewidth=1.2, label=kind)
    fine = np.linspace(0, DENSE, 100)
    a.plot(100 * fine, 1 / hard_disk_pressure(fine), "--", color=MUTED, linewidth=1.2, label="Estimate from the pressure")
    a.set_ylim(0, 1.2)
    a.set(xlabel="Share of the floor covered (%)", ylabel="Escape time / escape time alone", title="All leave faster in a crowd")
    a.legend(fontsize=8, loc="lower left")
    b.set_ylim(0, None)
    b.set(xlabel="Share of the floor covered (%)", ylabel="Share of swimmers held at walls (%)", title="Walls fill up")
    b.legend(fontsize=8)
    bars = [("Push", 0.0, (), "Alone"), ("Push", DENSE, (), "In the crowd")] + [
        ("Push", DENSE, off, " and ".join(off).capitalize().replace(" and ", " and\n")) for off in CHANGES["Push"]
    ]
    values = np.array([found[bar[:3]][:2] for bar in bars]).T
    c.barh(range(len(bars)), values[0], xerr=values[1], color=[MUTED, BLUE] + [ORANGE] * 4, height=0.65)
    c.set_yticks(range(len(bars)), [bar[3] for bar in bars])
    c.invert_yaxis()
    c.set(xlabel="Speed x mean escape time", title=f"Push, {DENSE:.0%} covered, with effects switched off")
    save_figure(fig, args.output_dir / "crowd_causes.png")


if __name__ == "__main__":
    main()
