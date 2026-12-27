"""Sorting swimmers by the direction they turn when the doors between the boxes let some of them back."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import mean_and_error, swimming_work, write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_checks import RULES, WIDTH, disk_step, turn_from
from cases.self_propelled import random_headings
from cases.sorting_chain import CORNER, DEPTH
from cases.sorting_swimmers import GUIDED, SPEED
from simulation import WALL_X, X_MAX, Y_MAX, Y_MIN, step_dt, swim

OPTIONS = ((GUIDED, CORNER, 1.0), (GUIDED, 1.0, 1.0), ("Push", 1.0, 2.5))  # rule, height of the exits, circle radius
LEAKS = (0.0, 0.1, 0.25, 0.5, 1.0)  # width of the way back / width of the way in; 0 is a one-way door and 1 a plain hole
BOXES = (2, 3)
CLOSED_LEAKS = (0.0, 0.25, 1.0)
CIRCLES = tuple(("Push", 1.0, a) for a in (0.5, 1.0, 1.5, 2.0, 4.0, 8.0))  # more circles for the closed device with plain holes
PARTS = 8  # runs per setting
CLOSED_PARTS = 2
RECORDS = 40


def leaky_rows(rule, centre, circle, leak, boxes, run_length, sigma, particles, diffusion, seed, closed=None, cost=False):
    """Follow clockwise swimmers through boxes with two exits, joined by doors that leak.

    Each exit of the first box, at the heights centre and -centre, leads to its own row of boxes. A swimmer comes out at the
    end of a row, or is taken out where it leaves a later box by the exit that is not the row's. On the way back, a door
    is a hole in the right wall whose width is this share of that of the exit, with the same centre.

    Returns for each swimmer the row that it entered first and the row at whose end it came out (1 upper, -1 lower, 0 if it was
    taken out), and speed times the time. With closed, the last boxes have no exits, so that swimmers collect there and can only
    leak back. Then the run stops once each has swum this distance, and it returns the rows of those
    in the last boxes, 0 for the others, at RECORDS equal intervals. With cost, it also returns the work of each swimmer's
    swimming force in units of kT: in all, or up to each of the intervals.
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    exit_rule, other_rule = RULES[rule]
    first, end, times = np.zeros(particles, dtype=int), np.zeros(particles, dtype=int), np.zeros(particles)
    left = np.arange(particles)  # the swimmers still in some box
    stage, row = np.zeros(particles, dtype=int), np.zeros(particles, dtype=int)
    positions = rng.uniform((WALL_X, Y_MIN), (X_MAX, Y_MAX), size=(particles, 2))
    heading = random_headings(particles, rng)
    steps = round(closed / (SPEED * dt)) if closed else np.inf
    collected, worked = [], []
    work = np.zeros(particles)
    i = 0
    while len(left) and i < steps:
        i += 1
        swum, heading = swim(heading, SPEED, SPEED / run_length, dt, rng, -SPEED / circle)
        move = swum + rng.normal(scale=sigma, size=positions.shape)
        over = positions[:, 0] + move[:, 0] - X_MAX
        # Height at which the path meets the right wall.
        height = positions[:, 1] + move[:, 1] * (1 - over / np.where(over > 0, move[:, 0], 1.0))
        back = (over > 0) & (stage > 0) & (np.abs(height - row * centre) < leak * WIDTH / 2)
        # The lower half of the box is the mirror image of the upper one, so one exit is enough.
        mirror = np.ones_like(positions)
        mirror[positions[:, 1] < 0, 1] = -1
        bottom = np.where(closed and stage == boxes - 1, np.inf, centre - WIDTH / 2)
        moved = disk_step(positions * mirror, move * mirror, 0.0, (bottom, centre + WIDTH / 2))
        before = positions
        positions, exit_wall, others = (part * mirror for part in moved)
        if cost:
            # Those that go back through a door were not stopped by the wall.
            work[left] += swimming_work(np.where((back & [[True], [False]]).T, move, positions - before), swum, dt, diffusion)
        others[back, 0] = 0
        positions[back, 0] = WALL_X + over[back]
        heading = turn_from(heading, exit_wall, exit_rule)
        for axis in np.eye(2):
            heading = turn_from(heading, others * axis, other_rule)
        out = (positions[:, 0] < WALL_X) & ~back
        if out.any() or back.any():
            side = mirror[:, 1].astype(int)
            fresh = out & (first[left] == 0)
            first[left[fresh]] = side[fresh]
            stage[back] -= 1
            row = np.where(stage > 0, row, np.where(out, side, 0))
            wrong = out & (side != row)
            stage[out] += 1
            positions[out, 0] += DEPTH
            done = wrong | (stage == boxes)
            end[left[done]] = np.where(wrong, 0, row)[done]
            times[left[done]] = SPEED * i * dt
            positions, heading, left, stage, row = (part[~done] for part in (positions, heading, left, stage, row))
        if closed and i * RECORDS // steps > (i - 1) * RECORDS // steps:
            collected.append(np.where(stage == boxes - 1, row, 0))
            worked.append(work.copy())
    if closed:
        return (np.array(collected), np.array(worked)) if cost else np.array(collected)
    return (first, end, times, work) if cost else (first, end, times)


def own_side(rule):
    """Return the exit that clockwise swimmers prefer: 1 for the upper one, -1 for the lower one."""
    return -1 if rule == "Push" else 1


def shares(ends, kind):
    """Return the shares of a kind at its own end and at the other, the purity and its error.

    By symmetry, the second share is also that of the other kind at the same end.
    """
    kept, other = np.mean(ends == kind), np.mean(ends == -kind)
    pure = kept / (kept + other)
    return kept, other, pure, np.sqrt(pure * (1 - pure) / ((kept + other) * len(ends)))


def switching(collected, kind, interval):
    """Return the rates per distance swum at which swimmers switch from their own collecting box to the other, and back.

    A swimmer in the first box counts for the collecting box that it was in last, so that those on their way are not missed.
    interval is the distance between two looks at the swimmers. If the rates stay the same, the purity settles at
    back / (away + back).
    """
    last = collected.copy()
    for k in range(1, len(last)):
        last[k] = np.where(last[k] == 0, last[k - 1], last[k])
    before, after = last[:-1], last[1:]
    away, back = (np.sum((before == side) & (after == -side)) / max(1, np.sum(before == side)) / interval for side in (kind, -kind))
    return away, back


def main():
    parser = make_parser(__doc__, particles=4000)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step")
    parser.add_argument("--run-length", type=positive(float), default=25.0, help="speed / turning rate")
    parser.add_argument("--distance", type=positive(float), default=1000.0, help="distance that each swims in a closed device")
    args = parser.parse_args()
    if args.sigma > 0.05:
        parser.error("--sigma must be at most 0.05")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    settings = [(o, leak, boxes) for o in OPTIONS for leak in LEAKS for boxes in BOXES]
    devices = [(o, leak) for o in OPTIONS for leak in CLOSED_LEAKS] + [(o, 1.0) for o in CIRCLES]
    seeds = iter(np.random.SeedSequence(args.seed).spawn(PARTS * len(settings) + CLOSED_PARTS * len(devices)))
    shared = (args.run_length, args.sigma, args.particles, args.diffusion)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        closed = {(o, leak): [pool.submit(leaky_rows, *o, leak, 2, *shared, next(seeds), closed=args.distance) for _ in range(CLOSED_PARTS)] for o, leak in devices}
        runs = {(o, leak, boxes): [pool.submit(leaky_rows, *o, leak, boxes, *shared, next(seeds)) for _ in range(PARTS)] for o, leak, boxes in settings}
        closed = {k: np.concatenate([job.result() for job in jobs], axis=1) for k, jobs in closed.items()}
        runs = {k: [np.concatenate(part) for part in zip(*(job.result() for job in jobs))] for k, jobs in runs.items()}

    rows, table = [], {}
    for (option, leak, boxes), (first, end, times) in runs.items():
        kind = own_side(option[0])
        time = mean_and_error(times[end == kind])
        saved = np.mean(end[first == -kind] == kind)  # of those that first took the wrong exit, those that still came out right
        table[option, leak, boxes] = found = (*shares(end, kind), *time, saved)
        rows.append((list(RULES).index(option[0]), *option[1:], leak, boxes, *found))
        print(f"{option[0]:26} exits at {option[1]:3g}, leak {leak:4g}, boxes {boxes}: kept {found[0]:6.1%}  pure {found[2]:7.2%} +/- {found[3]:.2%}"
              f"  speed x time {found[4]:5.1f} +/- {found[5]:.1f}  put right {found[6]:6.1%}")
    print("Closed device: a box and a collecting box behind each exit")
    distances = args.distance * np.arange(1, RECORDS + 1) / RECORDS
    closed_rows, switches = [], []
    for (option, leak), collected in closed.items():
        for distance, ends in zip(distances, collected):
            closed_rows.append((list(RULES).index(option[0]), *option[1:], leak, distance, *shares(ends, own_side(option[0]))))
        print(f"{option[0]:26} exits at {option[1]:3g}, circle {option[2]:3g}, leak {leak:4g}: " + ", ".join(
            f"after {r[4]:.0f} collected {r[5] + r[6]:6.1%} pure {r[7]:6.1%} +/- {r[8]:.1%}" for r in closed_rows[-RECORDS:][3::12]))
        if leak:
            away, back = switching(collected, own_side(option[0]), distances[0])
            switches.append((list(RULES).index(option[0]), *option[1:], leak, away, back, back / (away + back)))
            print(f"{'':10}switches per distance of 1000: {1000 * away:.2f} to the wrong box and {1000 * back:.2f} back, so the purity settles at {back / (away + back):.1%}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    header = {"D": args.diffusion, "speed": SPEED, "run length": args.run_length, "sigma": args.sigma, "seed": args.seed,
              "rules": ", ".join(f"{i} = {rule.lower()}" for i, rule in enumerate(RULES)), "leak": "width of the way back / width of the way in"}
    write_csv(
        args.output_dir / "sorting_leaks.csv", {"particles": PARTS * args.particles} | header,
        dict(zip(("rule", "exit_height", "circle_radius", "leak", "boxes", "kept", "other_kind", "purity", "purity_error", "speed_x_time", "time_error", "put_right"),
                 np.array(rows).T)),
    )
    write_csv(
        args.output_dir / "sorting_leaks_closed.csv", {"particles": CLOSED_PARTS * args.particles} | header,
        dict(zip(("rule", "exit_height", "circle_radius", "leak", "distance", "right_end", "wrong_end", "purity", "purity_error"), np.array(closed_rows).T)),
    )

    write_csv(
        args.output_dir / "sorting_leaks_switching.csv", {"particles": CLOSED_PARTS * args.particles, "distance": args.distance} | header,
        dict(zip(("rule", "exit_height", "circle_radius", "leak", "rate_away", "rate_back", "purity_in_the_end"), np.array(switches).T)),
    )

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    names = ("Guided, exits in the corners", "Guided, exits at 1", "Push, exits at 1")
    for o, name, color, marker in zip(OPTIONS, names, (AQUA, ORANGE, BLUE), "^so"):
        for boxes, line in zip(BOXES, ("-", ":")):
            part = np.array([table[o, leak, boxes] for leak in LEAKS])
            seen = part[:, 1] > 0
            look = {"fmt": marker + line, "color": color, "linewidth": 1.2, "markerfacecolor": color if line == "-" else "white", "label": f"{name}, {boxes} boxes"}
            a.errorbar(np.array(LEAKS)[seen], 100 * (1 - part[seen, 2]), 100 * part[seen, 3], **look)
            b.errorbar(LEAKS, part[:, 4], part[:, 5], **look)
    a.set_yscale("log")
    a.set_ylim(0.002, 60)
    a.set_yticks((0.01, 0.1, 1, 10, 50), ("0.01", "0.1", "1", "10", "50"))
    a.yaxis.minorticks_off()
    a.set(ylabel="Wrong kind among those through (%, log scale)", title="Purity hardly suffers")
    b.set(ylabel="Speed x mean time to come out", title="Leaks cost time")
    b.set_ylim(0, 100)
    for ax in (a, b):
        ax.set_xlabel("Leak: width of the way back / way in (0: one-way door, 1: plain hole)")
        ax.legend(fontsize=8)
    closed_rows = np.array(closed_rows[:len(OPTIONS) * len(CLOSED_LEAKS) * RECORDS]).reshape(len(OPTIONS), len(CLOSED_LEAKS), RECORDS, -1)
    for option, name, color in zip(closed_rows, names, (AQUA, ORANGE, BLUE)):
        for part, leak, line in zip(option, CLOSED_LEAKS, ("-", "--", ":")):
            for ax, value in ((c, part[:, 7]), (d, part[:, 5] + part[:, 6])):
                ax.plot(part[:, 4], 100 * value, line, color=color, linewidth=1.5, label=f"{name}, leak {leak:g}")
    c.set(ylabel="Purity of the collected swimmers (%)", ylim=(0, 100), title="Closed device: purity")
    d.set(ylabel="Swimmers in the collecting boxes (%)", ylim=(0, 102), title="Closed device: how many are collected")
    for ax in (c, d):
        ax.set_xlabel("Distance swum")
        ax.legend(fontsize=8, loc="lower left")
    save_figure(fig, args.output_dir / "sorting_leaks.png")


if __name__ == "__main__":
    main()
