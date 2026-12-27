"""Self-propelled particles: does the guided rule still win in the box when the model changes?"""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import mean_and_error, swimming_work, write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.run_length import step_size
from cases.self_propelled import random_headings
from simulation import WALL_X, X_MAX, Y_MAX, Y_MIN, step_dt, swim

WIDTH = 0.4
# Rule of the exit wall, and of the other walls. A number is the angle at which swimmers leave.
RULES = {
    "Push": ("push", "push"),
    "Bounce": ("bounce", "bounce"),
    "Lines up": (0, 0),
    "Guided (bounce elsewhere)": ("push", "bounce"),
    "Guided (leave others at 45 degrees)": ("push", 45),
}
# Speed / turning rate, or speed / tumbling rate. Long runs trap swimmers that push on
# all walls, and make little difference to those that bounce.
SHORT, LONG = (1.6, 4.0, 10.0), (25.0, 64.0, 160.0, 400.0)
RUN_LENGTHS = {rule: SHORT if rule in ("Push", "Bounce") else SHORT + LONG for rule in RULES}
SINGLE = 3  # the first rules treat all walls alike
STANDARD = {"speed": 0.08, "radius": 0.0, "centre": 0.0, "tumble": False}
CASES = {
    "Standard": {},
    "Radius 0.05": {"radius": 0.05},
    "Radius 0.1": {"radius": 0.1},
    "Radius 0.15": {"radius": 0.15},
    "Exit off centre": {"centre": 1.0},
    "Exit in corner": {"centre": 1.8},
    "8 times faster": {"speed": 0.64},
    "Tumbling": {"tumble": True},
}


def disk_step(positions, move, radius, gate):
    """Move disks in the right chamber, keeping them off the walls and the edges of the exit.

    Returns the positions of their centres, and for the exit wall and the other walls
    the directions pointing away from the wall, or 0 for disks that did not hit it.
    A disk has left once its centre is beyond the exit wall.
    """
    x_old, y_old = positions.T
    x, y = (positions + move).T
    others = np.zeros_like(positions)
    others[:, 0] = np.where(x > X_MAX - radius, -1, 0)
    others[:, 1] = np.where(y < Y_MIN + radius, 1, np.where(y > Y_MAX - radius, -1, 0))
    x = np.where(others[:, 0] != 0, 2 * (X_MAX - radius) - x, x)
    y = np.where(others[:, 1] > 0, 2 * (Y_MIN + radius) - y, np.where(others[:, 1] < 0, 2 * (Y_MAX - radius) - y, y))

    exit_wall = np.zeros_like(positions)
    near = x < WALL_X + radius
    through = x < WALL_X
    # Height at which the path meets the wall, or of the disk if it has not reached it.
    part = np.where(through, (x_old - WALL_X) / np.where(through, x_old - x, 1.0), 1.0)
    height = np.where(through, y_old + part * (y - y_old), y)
    solid = near & ((height < gate[0]) | (height > gate[1]))
    exit_wall[solid, 0] = 1
    x = np.where(solid, 2 * (WALL_X + radius) - x, x)
    if radius:
        for edge in gate:
            dx, dy = x - WALL_X, y - edge
            distance = np.hypot(dx, dy)
            touch = near & ~solid & ~through & (distance < radius)
            normal = np.column_stack((dx, dy))[touch] / distance[touch, None]
            exit_wall[touch] = normal
            x[touch], y[touch] = (np.array([WALL_X, edge]) + (2 * radius - distance[touch, None]) * normal).T
            # Disks that would clip the edge on their way out are stopped beside it.
            clip = near & ~solid & through & (np.abs(height - edge) < radius)
            side = np.sign(height[clip] - edge)
            exit_wall[clip] = np.column_stack((np.zeros(len(side)), side))
            x[clip], y[clip] = WALL_X, edge + side * radius
    return np.column_stack((x, y)), exit_wall, others


def turn_from(heading, normal, rule):
    """Return headings after a wall with this direction pointing away from it acts by a rule."""
    if rule == "push":
        return heading
    direction = np.column_stack((np.cos(heading), np.sin(heading)))
    into = (direction * normal).sum(axis=1)
    if rule == "bounce":
        turned = direction - 2 * into[:, None] * normal
    else:
        along = np.column_stack((-normal[:, 1], normal[:, 0]))
        side = np.copysign(1.0, (direction * along).sum(axis=1))
        turned = np.sin(np.radians(rule)) * normal + np.cos(np.radians(rule)) * side[:, None] * along
    return np.where(into < 0, np.arctan2(turned[:, 1], turned[:, 0]), heading)


def escape_times(
    rule, run_length, speed, radius, centre, tumble, sigma, particles, diffusion, seed,
    circling=0.0, limit=np.inf, start=None, resetting=0.0, return_speed=np.inf, watch=None,
    cost=False,
):
    """Return the time each swimmer takes to leave the right chamber.

    Headings diffuse, or with tumble jump to a random direction, at rate speed / run_length.
    They also turn steadily at the rate circling. Those still inside after the time limit get
    an infinite time. All start at the point start, if it is given, or else spread evenly. Each goes
    back to a new start, with a random heading, at the rate resetting. The way back is straight, and takes
    no time unless a return_speed is given. After each step, watch is called with the time, the positions
    and which swimmers are still inside; the others are then removed. With cost, also return the work of
    swimming, in units of kT, without the way back, and the total length of the ways back, for each swimmer.
    All must leave in this case.
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    rate = speed / run_length
    gate = (centre - WIDTH / 2, centre + WIDTH / 2)
    exit_rule, other_rule = RULES[rule]

    def starts(number):
        if start is None:
            return rng.uniform((WALL_X + radius, Y_MIN + radius), (X_MAX - radius, Y_MAX - radius), size=(number, 2))
        return np.tile(np.array(start, dtype=float), (number, 1))

    positions = starts(particles)
    heading = random_headings(particles, rng)
    returning = np.zeros(particles)  # time spent on the way back
    work, way = np.zeros((2, particles))
    times, works, ways = [], [], []
    i = 0
    while len(positions) and i * dt < limit:
        i += 1
        if tumble:
            heading = np.where(rng.random(len(heading)) < -np.expm1(-rate * dt), random_headings(len(heading), rng), heading)
        move, heading = swim(heading, speed, 0.0 if tumble else rate, dt, rng, circling)
        before = positions
        positions, exit_wall, others = disk_step(positions, move + rng.normal(scale=sigma, size=positions.shape), radius, gate)
        heading = turn_from(heading, exit_wall, exit_rule)
        for axis in np.eye(2):
            heading = turn_from(heading, others * axis, other_rule)
        if cost:
            work += swimming_work(positions - before, move, dt, diffusion)
        inside = positions[:, 0] >= WALL_X
        if watch:
            watch(i * dt, positions, inside)
        if not inside.all():
            times.extend(i * dt + returning[~inside])
            works.extend(work[~inside])
            ways.extend(way[~inside])
            positions, heading, returning, work, way = (a[inside] for a in (positions, heading, returning, work, way))
        if resetting:
            again = np.flatnonzero(rng.random(len(positions)) < -np.expm1(-resetting * dt))
            new = starts(len(again))
            back = np.linalg.norm(positions[again] - new, axis=1)
            returning[again] += back / return_speed
            way[again] += back
            positions[again], heading[again] = new, random_headings(len(again), rng)
    times = np.array(times + [np.inf] * len(positions))
    return (times, np.array(works), np.array(ways)) if cost else times


def run(case, rule, run_length, sigma, particles, diffusion, seed):
    """Return speed times the mean escape time for a case, and its standard error."""
    settings = STANDARD | CASES[case]
    sigma = step_size(settings["speed"], sigma, 0.04, diffusion)
    if settings["radius"]:
        sigma *= 0.7  # small steps, so that disks feel the edges of the exit
    times = escape_times(rule, run_length, **settings, sigma=sigma, particles=particles, diffusion=diffusion, seed=seed)
    return tuple(settings["speed"] * np.array(mean_and_error(times)))


def main():
    parser = make_parser(__doc__, particles=300)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="largest standard deviation of a diffusive step (0.7 times this for disks)")
    args = parser.parse_args()
    if args.sigma > 0.05:
        parser.error("--sigma must be at most 0.05")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    runs = [(c, r, k) for c in CASES for r in RULES for k in RUN_LENGTHS[r]]
    # Each run has its own random stream, so results don't depend on scheduling.
    seeds = np.random.SeedSequence(args.seed).spawn(len(runs))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = {k: pool.submit(run, *k, args.sigma, args.particles, args.diffusion, s) for k, s in zip(runs, seeds)}
        found = {k: job.result() for k, job in jobs.items()}

    best = {}
    print("Speed x mean escape time at the best run length (in brackets)")
    print(f"{'':16}" + "".join(f"{rule:>38}" for rule in RULES) + "   gain of the slower and faster guided rule")
    for case in CASES:
        for rule in RULES:
            length = min(RUN_LENGTHS[rule], key=lambda k: found[case, rule, k][0])
            best[case, rule] = (*found[case, rule, length], length)
        times = np.array([best[case, rule][0] for rule in RULES])
        gains = times[:SINGLE].min() / times[SINGLE:]
        cells = "".join(f"{'{:.1f} +/- {:.1f} ({:g})'.format(*best[case, rule]):>38}" for rule in RULES)
        print(f"{case:16}{cells}   {gains.min():.1f}  {gains.max():.1f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    cases, rules = list(CASES), list(RULES)
    rows = np.array([(cases.index(c), rules.index(r), k, *found[c, r, k]) for c, r, k in runs])
    write_csv(
        args.output_dir / "guided_checks.csv",
        {
            "particles": args.particles, "D": args.diffusion, "largest sigma": args.sigma, "seed": args.seed, "exit width": WIDTH,
            "cases": ", ".join(f"{k} = {c.lower()}" for k, c in enumerate(cases)),
            "rules": ", ".join(f"{k} = {r.lower()}" for k, r in enumerate(rules)),
        },
        dict(zip(("case", "rule", "run_length", "speed_x_escape_time", "error"), rows.T)),
    )

    fig, ax = plt.subplots(figsize=(9.5, 5), layout="constrained")
    y = np.arange(len(CASES))[::-1]
    for rule, color, marker in zip(RULES, (BLUE, ORANGE, INK, AQUA, AQUA), "osD^v"):
        points = np.array([best[case, rule][:2] for case in CASES])
        ax.errorbar(points[:, 0], y, xerr=points[:, 1], fmt=marker, color=color, markersize=8,
                    markerfacecolor="white" if marker == "v" else color, label=rule)
    ax.set_xscale("log")
    ax.set_xticks((5, 10, 20, 50, 100, 200), ("5", "10", "20", "50", "100", "200"))
    ax.xaxis.minorticks_off()
    ax.set_yticks(y, CASES)
    ax.grid(axis="y", visible=False)
    ax.set(xlabel="Speed x mean escape time, at each rule's best run length (log scale)", title="Escape from the box when the model changes")
    fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncols=3)
    save_figure(fig, args.output_dir / "guided_checks.png")


if __name__ == "__main__":
    main()
