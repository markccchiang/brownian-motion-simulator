"""Self-propelled particles: how walls trap swimmers and guide them to the gate."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.self_propelled import random_headings
from simulation import (
    BOX,
    CLOSED,
    GATE,
    MAX_SIGMA,
    WALL_X,
    X_MAX,
    Y_MAX,
    Y_MIN,
    step_dt,
    step_with_contacts,
    swim,
    turn_away,
    uniform_right,
)

TURNINGS = (0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5)
# Which walls turn swimmers away: (dividing wall, outer walls). The others only stop them.
RULES = {
    "push": (False, False),
    "bounce": (True, True),
    "push on dividing wall only": (False, True),
    "bounce on dividing wall only": (True, False),
}
# Slower turners take so long to escape under this rule that they are left out.
SLOWEST = {"bounce on dividing wall only": 0.02}
NEAR = 0.1  # a swimmer this close to a wall counts as being at it
AWAY = 0.3  # and has left once it is this far from every wall
APPROACH = 0.6  # radius of the half circle around the gate where arrivals are recorded
GROUPS = 20


def turn_at_walls(heading, away, rule):
    """Return the headings after the walls that turn swimmers have done so.

    Only valid in the right chamber, where the dividing wall is the one on the left.
    """
    dividing, outer = RULES[rule]
    if not (dividing or outer):
        return heading
    turns = np.where(away[:, 0] == 1, dividing, outer)
    return turn_away(heading, np.column_stack((away[:, 0] * turns, away[:, 1] * outer)))


def escapes(rule, speed, turning, sigma, particles, diffusion, seed, gate=GATE, box=BOX):
    """Return each swimmer's escape time and how it came to the gate.

    The second array holds the distance from the dividing wall at which the swimmer
    last entered the half circle around the gate. It is NaN for swimmers that started
    inside the half circle and never left it.
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    positions = uniform_right(particles, rng, box)
    heading = random_headings(particles, rng)
    entry = np.full(particles, np.nan)
    was_close = np.hypot(positions[:, 0] - WALL_X, positions[:, 1]) < APPROACH
    times, entries = [], []
    i = 0
    while len(positions):
        i += 1
        move, heading = swim(heading, speed, turning, dt, rng)
        positions, away = step_with_contacts(positions, sigma, rng, gate, move, box)
        heading = turn_at_walls(heading, away, rule)
        depth = positions[:, 0] - WALL_X
        close = np.hypot(depth, positions[:, 1]) < APPROACH
        entry = np.where(close & ~was_close, depth, entry)
        was_close = close
        inside = depth >= 0
        if not inside.all():
            times.extend([i * dt] * np.count_nonzero(~inside))
            entries.extend(entry[~inside])
            positions, heading, entry, was_close = (a[inside] for a in (positions, heading, entry, was_close))
    return np.array(times), np.array(entries)


def share_along_wall(entries):
    """Return the share of arrivals along the dividing wall, and its standard error."""
    return mean_and_error(entries[~np.isnan(entries)] < NEAR)


def wall_stays(rule, speed, turning, sigma, particles, diffusion, seed):
    """Return the mean length of a stay at the walls of the closed chamber, and its error.

    A stay starts when a swimmer comes within NEAR of a wall and ends when it is more
    than AWAY from every wall. The mean is the total time in stays over the number that
    ended, in a long run after a settling period. The error is a jackknife over groups.
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    settle = round(max(500, 3 / turning) / dt)
    measure = round(max(2000, 20 / turning) / dt)
    positions = uniform_right(particles, rng)
    heading = random_headings(particles, rng)
    staying = np.zeros(particles, dtype=bool)
    time, ended = np.zeros(particles), np.zeros(particles)
    for i in range(settle + measure):
        move, heading = swim(heading, speed, turning, dt, rng)
        positions, away = step_with_contacts(positions, sigma, rng, CLOSED, move)
        heading = turn_at_walls(heading, away, rule)
        x, y = positions.T
        distance = np.minimum(np.minimum(x - WALL_X, X_MAX - x), np.minimum(y - Y_MIN, Y_MAX - y))
        now = np.where(staying, distance <= AWAY, distance < NEAR)
        if i >= settle:
            time += now * dt
            ended += staying & ~now
        staying = now
    groups = np.array([(t.sum(), e.sum()) for t, e in zip(np.array_split(time, GROUPS), np.array_split(ended, GROUPS))])
    left_out = (groups.sum(axis=0) - groups).T
    means = left_out[0] / left_out[1]
    error = np.sqrt((GROUPS - 1) * ((means - means.mean()) ** 2).mean())
    return time.sum() / ended.sum(), error


def main():
    parser = make_parser(__doc__, particles=8000)
    parser.add_argument("--speed", type=positive(float), default=0.08, help="swimming speed")
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step")
    parser.add_argument("--stay-particles", type=positive(int), default=400, help="number of particles for the wall stays")
    args = parser.parse_args()
    dt = step_dt(args.diffusion, args.sigma)
    if args.sigma > MAX_SIGMA or max(TURNINGS) * dt > 0.2 or args.speed * dt > args.sigma:
        parser.error("--sigma is too large for this diffusion constant or speed")
    if args.particles < 100 or args.stay_particles < GROUPS:
        parser.error(f"--particles must be at least 100, and --stay-particles at least {GROUPS}")

    # Each run has its own random stream, so results don't depend on scheduling.
    common = (args.sigma, args.particles, args.diffusion)
    stay_common = (args.sigma, args.stay_particles, args.diffusion)
    escape_runs = [(rule, turning) for rule in RULES for turning in TURNINGS if turning >= SLOWEST.get(rule, 0)]
    # Start the longest runs first, so that they don't hold up the end.
    escape_runs.sort(key=lambda run: (run[0] not in SLOWEST, run[1]))
    stay_runs = [(rule, turning) for rule in ("push", "bounce") for turning in TURNINGS]
    seeds = iter(np.random.SeedSequence(args.seed).spawn(len(escape_runs) + len(stay_runs) + 2))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        escape_jobs = {(r, t): pool.submit(escapes, r, args.speed, t, *common, next(seeds)) for r, t in escape_runs}
        stay_jobs = {(r, t): pool.submit(wall_stays, r, args.speed, t, *stay_common, next(seeds)) for r, t in stay_runs}
        # Without swimming, the turning rate and the wall rule make no difference.
        still_job = pool.submit(escapes, "push", 0.0, 0.1, *common, next(seeds))
        still_stay_job = pool.submit(wall_stays, "push", 0.0, 0.01, *stay_common, next(seeds))
        found = {key: job.result() for key, job in escape_jobs.items()}
        stays = np.array([[stay_jobs[r, t].result() for t in TURNINGS] for r in ("push", "bounce")])
        still_times, still_entries = still_job.result()
        still_stay, still_stay_error = still_stay_job.result()

    # Runs that were left out become NaN.
    times = np.full((len(RULES), len(TURNINGS), 2), np.nan)
    shares = times.copy()
    for (rule, turning), (escape, entries) in found.items():
        k = list(RULES).index(rule), TURNINGS.index(turning)
        times[k], shares[k] = mean_and_error(escape), share_along_wall(entries)
    still_time, still_time_error = mean_and_error(still_times)
    still_share, still_share_error = share_along_wall(still_entries)

    print(f"Without swimming: escape time {still_time:.0f} +/- {still_time_error:.0f}, "
          f"along the wall {still_share:.3f} +/- {still_share_error:.3f}, "
          f"wall stay {still_stay:.1f} +/- {still_stay_error:.1f}")
    print("Mean stay at a wall")
    print("turning    push               bounce")
    for k, turning in enumerate(TURNINGS):
        print(f"{turning:7g}  " + "  ".join(f"{m:7.1f} +/- {e:5.1f}" for m, e in stays[:, k]))
    for title, table, digits in (("Mean escape time", times, 0), ("Share arriving along the dividing wall", shares, 3)):
        print(title)
        print("turning  " + "  ".join(f"{rule:>28}" for rule in RULES))
        for k, turning in enumerate(TURNINGS):
            print(f"{turning:7g}  " + "  ".join(f"{f'{m:.{digits}f} +/- {e:.{digits}f}':>28}" for m, e in table[:, k]))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    parameters = {"D": args.diffusion, "speed": args.speed, "sigma": args.sigma, "dt": dt, "seed": args.seed}
    r, k = np.nonzero(~np.isnan(times[:, :, 0]))
    dividing, outer = np.array(list(RULES.values()), dtype=int).T
    write_csv(
        args.output_dir / "wall_sliding_escape.csv",
        {"particles": args.particles}
        | parameters
        | {
            "dividing_turns, outer_turns": "1 if those walls turn swimmers away, 0 if they only stop them",
            "without swimming, escape time": f"{still_time:.5g} +/- {still_time_error:.2g}",
            "without swimming, along-wall share": f"{still_share:.3g} +/- {still_share_error:.2g}",
        },
        {
            "dividing_turns": dividing[r],
            "outer_turns": outer[r],
            "turning": np.array(TURNINGS)[k],
            "escape_time": times[r, k, 0],
            "escape_time_error": times[r, k, 1],
            "along_wall_share": shares[r, k, 0],
            "along_wall_share_error": shares[r, k, 1],
        },
    )
    write_csv(
        args.output_dir / "wall_sliding_stays.csv",
        {"particles": args.stay_particles}
        | parameters
        | {"without swimming, stay": f"{still_stay:.4g} +/- {still_stay_error:.2g}"},
        {
            "turning": TURNINGS,
            "push_stay": stays[0, :, 0],
            "push_stay_error": stays[0, :, 1],
            "bounce_stay": stays[1, :, 0],
            "bounce_stay_error": stays[1, :, 1],
        },
    )

    fig, (left, middle, right) = plt.subplots(1, 3, figsize=(14, 4.8), layout="constrained")
    styles = list(zip((BLUE, ORANGE, AQUA, INK), "os^D"))
    for s, rule in enumerate(("push", "bounce")):
        color, marker = styles[s]
        left.errorbar(TURNINGS, *stays[s].T, fmt=marker + "-", color=color, linewidth=1.2)
    slow = np.array(TURNINGS[:5])
    left.plot(slow, stays[0, 0, 0] * slow[0] / slow, ":", color=MUTED)
    left.annotate("1 / turning rate", (slow[3], stays[0, 0, 0] / 10), xytext=(-8, -8), textcoords="offset points", color=MUTED, ha="right")
    left.set_yscale("log")
    left.set(ylabel="Mean stay at a wall (log scale)", title="Time stuck at walls, gate closed")
    for (rule, _), table_s, table_t, (color, marker) in zip(RULES.items(), shares, times, styles):
        middle.errorbar(TURNINGS, *table_s.T, fmt=marker + "-", color=color, linewidth=1.2)
        right.errorbar(TURNINGS, *table_t.T, fmt=marker + "-", color=color, linewidth=1.2, label=rule.capitalize())
    middle.axhline(still_share, color=MUTED, linewidth=1, linestyle="--")
    middle.annotate("No swimming", (TURNINGS[0], still_share), xytext=(0, 4), textcoords="offset points", color=MUTED)
    middle.set(ylabel="Share of arrivals", ylim=(0, 1), title="Reaching the gate along the dividing wall")
    right.set_yscale("log")
    right.set(ylabel="Mean escape time (log scale)", title="Escape time")
    for ax in (left, middle, right):
        ax.set_xscale("log")
        ax.set_xlabel("Turning rate (log scale)")
    fig.legend(*right.get_legend_handles_labels(), loc="outside lower center", ncols=len(RULES))
    save_figure(fig, args.output_dir / "wall_sliding.png")


if __name__ == "__main__":
    main()
