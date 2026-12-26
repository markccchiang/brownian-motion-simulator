"""Self-propelled particles: how much of the guided rule's gain survives when the walls are imperfect."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_checks import disk_step, escape_times
from cases.self_propelled import random_headings
from simulation import WALL_X, X_MAX, Y_MAX, Y_MIN, step_dt, swim

SPEED = 0.08
GATE = (-0.2, 0.2)
AWAY = 45.0  # angle at which swimmers leave the other walls
VISIT = 0.2  # a visit to a wall ends when a swimmer is this far from it and heading away
# Directions pointing away from the exit wall, the far wall, the bottom and the top.
NORMALS = np.array([(1, 0), (-1, 0), (0, 1), (0, -1)], dtype=float)

# Each imperfection, at the values tried. The first value is a perfect wall, if there is one.
PERFECT = {"missed": 0.0, "hold": np.inf, "leak": 0.0, "angle": None, "scatter": 0.0}
MISSED = (0.0, 0.1, 0.2, 0.4, 0.6, 0.8, 0.9, 1.0)
HOLDS = (np.inf, 16.0, 8.0, 4.0, 2.0, 1.0, 0.5, 0.25)
LEAKS = (0.0, 0.05, 0.1, 0.2, 0.4, 0.6, 1.0)
ANGLES = (0.0, 20.0, 40.0)
SCATTERS = (0.0, 5.0, 10.0, 20.0, 40.0)
TOGETHER = ((0.1, 16.0, 0.1), (0.2, 8.0, 0.2), (0.4, 4.0, 0.4))  # missed, hold, leak

SINGLE = {"Push": (1.6, 4.0), "Bounce": (4.0, 10.0), "Lines up": (4.0, 10.0, 25.0)}


def wall(**changes):
    """Return the settings of perfect walls with these changes, as a tuple that can be a dictionary key."""
    return tuple((PERFECT | changes).items())


def run_lengths(settings):
    """Return the run lengths to try. Walls that trap swimmers need short runs."""
    return (1.6, 4.0, 10.0, 25.0) if dict(settings)["leak"] else (10.0, 25.0, 100.0, 400.0)


def turn_to(heading, normal, angles):
    """Turn headings to these angles from a wall, in degrees, keeping their direction along it."""
    along = np.array([-normal[1], normal[0]])
    side = np.copysign(1.0, np.cos(heading) * along[0] + np.sin(heading) * along[1])
    angles = np.radians(angles)
    x, y = (np.sin(angles) * normal[:, None] + np.cos(angles) * side * along[:, None])
    return np.arctan2(y, x)


def imperfect_times(missed, hold, leak, angle, scatter, run_length, sigma, particles, diffusion, seed, visit=VISIT):
    """Return each swimmer's escape time from the right chamber.

    What a wall does is decided once per visit. The exit wall turns away a share missed
    of its visitors, at random angles, and holds the others while they push on it. It lets
    go of them at random, after swimming the distance hold on average. If an angle is given,
    visitors instead turn to an angle from the wall drawn from a normal distribution with this
    mean and standard deviation scatter, and those with negative angles keep pushing.
    The other walls turn visitors away, but hold a share leak of them.
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    let_go = -np.expm1(-SPEED * dt / hold)
    positions = rng.uniform((WALL_X, Y_MIN), (X_MAX, Y_MAX), size=(particles, 2))
    heading = random_headings(particles, rng)
    visiting, held = np.zeros((2, particles, 4), dtype=bool)
    times = []
    i = 0
    while len(positions):
        i += 1
        move, heading = swim(heading, SPEED, SPEED / run_length, dt, rng)
        positions, exit_wall, others = disk_step(positions, move + rng.normal(scale=sigma, size=positions.shape), 0.0, GATE)
        if let_go:
            # The chance grows with the time spent pushing, whether or not this step touches the wall.
            loose = np.flatnonzero(held[:, 0] & (np.cos(heading) < 0) & (rng.random(len(heading)) < let_go))
            held[loose, 0] = False
            heading[loose] = turn_to(heading[loose], NORMALS[0], rng.uniform(0, 90, len(loose)))
        hits = np.column_stack((exit_wall[:, 0] > 0, others[:, 0] < 0, others[:, 1] > 0, others[:, 1] < 0))
        for wall in np.flatnonzero(hits.any(axis=0)):
            normal, hit = NORMALS[wall], hits[:, wall]
            into = np.cos(heading) * normal[0] + np.sin(heading) * normal[1] < 0
            new = hit & ~visiting[:, wall]
            visiting[new, wall] = True
            if wall == 0 and angle is not None:
                # Those that are not held get a new angle each time they head into the wall.
                turn = np.flatnonzero(hit & into & ~held[:, 0])
                angles = rng.normal(angle, scatter, len(turn)) if scatter else np.full(len(turn), angle)
                held[turn, 0] = angles < 0
                heading[turn] = turn_to(heading[turn], normal, angles)
                continue
            held[new, wall] = rng.random(np.count_nonzero(new)) >= (missed if wall == 0 else 1 - leak)
            turn = np.flatnonzero(hit & into & ~held[:, wall])
            heading[turn] = turn_to(heading[turn], normal, rng.uniform(0, 90, len(turn)) if wall == 0 else AWAY)
        x, y = positions.T
        far = np.column_stack((x - WALL_X, X_MAX - x, y - Y_MIN, Y_MAX - y)) > visit
        far &= np.column_stack((np.cos(heading), np.sin(heading))) @ NORMALS.T > 0
        visiting &= ~far
        held &= ~far
        inside = x >= WALL_X
        if not inside.all():
            times.extend([i * dt] * np.count_nonzero(~inside))
            positions, heading, visiting, held = positions[inside], heading[inside], visiting[inside], held[inside]
    return np.array(times)


def run(settings, run_length, sigma, particles, diffusion, seed):
    """Return speed times the mean escape time and its standard error, for wall settings or the name of a single rule."""
    if settings in SINGLE:
        times = escape_times(settings, run_length, SPEED, 0.0, 0.0, False, sigma, particles, diffusion, seed)
    else:
        times = imperfect_times(**dict(settings), run_length=run_length, sigma=sigma, particles=particles, diffusion=diffusion, seed=seed)
    return tuple(SPEED * np.array(mean_and_error(times)))


def main():
    parser = make_parser(__doc__, particles=2000)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step")
    args = parser.parse_args()
    if args.sigma > 0.05:
        parser.error("--sigma must be at most 0.05")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    panels = {
        "missed": [wall(missed=m) for m in MISSED],
        "hold": [wall(hold=h) for h in HOLDS],
        "leak": [wall(leak=g) for g in LEAKS],
        **{f"angle {a:g}": [wall(angle=a, scatter=s) for s in SCATTERS] for a in ANGLES},
        "together": [wall(missed=m, hold=h, leak=g) for m, h, g in TOGETHER],
    }
    walls = list(dict.fromkeys(k for panel in panels.values() for k in panel))
    options = SINGLE | {k: run_lengths(k) for k in walls}
    search = [(k, length) for k, lengths in options.items() for length in lengths]
    # Each run has its own random stream. The chosen run lengths are run again with new
    # random numbers, so that picking the best of several does not favour a rule.
    seeds = iter(np.random.SeedSequence(args.seed).spawn(len(search) + len(options)))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = {k: pool.submit(run, *k, args.sigma, 400, args.diffusion, next(seeds)) for k in search}
        tried = {k: job.result()[0] for k, job in jobs.items()}
        chosen = {k: min(lengths, key=lambda length: tried[k, length]) for k, lengths in options.items()}
        jobs = {k: pool.submit(run, k, chosen[k], args.sigma, args.particles, args.diffusion, next(seeds)) for k in options}
        found = {k: job.result() for k, job in jobs.items()}

    print("Speed x mean escape time at the best run length (in brackets)")
    for rule in SINGLE:
        print(f"  {rule:9} {found[rule][0]:5.1f} +/- {found[rule][1]:.1f} ({chosen[rule]:g})")
    best = min((found[rule] for rule in SINGLE), key=lambda pair: pair[0])
    gains = {k: (best[0] / m, best[0] / m * np.hypot(best[1] / best[0], e / m)) for k, (m, e) in found.items()}
    for name, panel in panels.items():
        print(f"{name}: gain over the best single rule with perfect walls")
        for k in panel:
            changes = ", ".join(f"{key} {value:g}" for key, value in k if value is not None and value != PERFECT[key]) or "perfect"
            print(f"  {changes:32} {found[k][0]:5.1f} +/- {found[k][1]:.1f} ({chosen[k]:g})  gain {gains[k][0]:.2f} +/- {gains[k][1]:.2f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    rows = np.array([
        [np.nan if value is None else value for _, value in k] + [chosen[k], *found[k], *gains[k]] for k in walls
    ], dtype=float)
    write_csv(
        args.output_dir / "imperfect_walls.csv",
        {
            "particles": args.particles, "D": args.diffusion, "speed": SPEED, "sigma": args.sigma, "seed": args.seed,
            "best single rule (speed x escape time)": f"{best[0]:.4g} +/- {best[1]:.2g}",
            "missed": "share of visitors that the exit wall turns away", "hold": "mean swimming distance before it lets go",
            "leak": "share of visitors that the other walls hold", "angle": "mean leaving angle of the exit wall in degrees (nan = not used), with standard deviation scatter",
        },
        dict(zip((*PERFECT, "run_length", "speed_x_escape_time", "error", "gain", "gain_error"), rows.T)),
    )

    fig, axes = plt.subplots(2, 2, figsize=(11, 8), layout="constrained", sharey=True)
    draw = {"linewidth": 1.2, "color": BLUE, "fmt": "o-"}
    (a, b), (c, d) = axes
    a.errorbar(100 * np.array(MISSED), *np.array([gains[k] for k in panels["missed"]]).T, **draw)
    a.set(xlabel="Visitors that the exit wall turns away (%)", title="Exit wall misses some swimmers")
    x = np.array([32.0, *HOLDS[1:]])
    b.errorbar(x, *np.array([gains[k] for k in panels["hold"]]).T, **draw)
    b.set_xscale("log")
    b.set_xticks(x, ["no\nlimit", *(f"{h:g}" for h in HOLDS[1:])])
    b.minorticks_off()
    b.axvline(Y_MAX - Y_MIN, color=MUTED, linewidth=1, linestyle=":")
    b.annotate("Length of the wall", (Y_MAX - Y_MIN, 0.95), xycoords=("data", "axes fraction"), xytext=(-4, 0),
               textcoords="offset points", ha="right", color=MUTED)
    b.set(xlabel="Mean swimming distance before it lets go (log scale)", title="Exit wall lets go early")
    c.errorbar(100 * np.array(LEAKS), *np.array([gains[k] for k in panels["leak"]]).T, **draw)
    c.set(xlabel="Visitors that the other walls trap (%)", title="Other walls trap some swimmers")
    for angle, color, marker in zip(ANGLES, (BLUE, ORANGE, AQUA), "os^"):
        d.errorbar(SCATTERS, *np.array([gains[k] for k in panels[f"angle {angle:g}"]]).T, fmt=marker + "-", color=color,
                   linewidth=1.2, label=f"{angle:g} degrees")
    d.legend(title="Mean leaving angle")
    d.set(xlabel="Scatter of the leaving angle (standard deviation, degrees)", title="Exit wall turns swimmers to scattered angles")
    for ax in axes.flat:
        ax.axhline(1, color=INK, linewidth=1, linestyle="--")
        ax.set_ylim(0, None)
    for ax in axes[:, 0]:
        ax.set_ylabel("Times faster than the best single rule")
    save_figure(fig, args.output_dir / "imperfect_walls.png")


if __name__ == "__main__":
    main()
