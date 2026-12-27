"""Better sorting of swimmers by the direction they turn: several boxes in a row, and boxes with two exits."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_checks import RULES, WIDTH, disk_step, turn_from
from cases.self_propelled import random_headings
from cases.sorting_swimmers import GUIDED, SPEED
from simulation import WALL_X, X_MAX, Y_MAX, Y_MIN, step_dt, swim

DEPTH = X_MAX - WALL_X
CORNER = 1.8  # height of an exit that ends at the corner
ONE_EXIT = (("Push", 1.0, 2.5), (GUIDED, 1.0, 1.0), (GUIDED, CORNER, 1.0))  # rule, height of the exit, circle radius
YIELDS = (0.5, 0.9)
BOXES = 4
TWO_EXITS = ((GUIDED, CORNER, 1.0), (GUIDED, 1.0, 1.0), ("Push", 1.0, 2.5), ("Lines up", 1.0, 2.5), ("Bounce", CORNER, 1.0))
RADII = (0.25, 0.5, 1.0, 1.5, 2.0, 4.0)
TWO_BOXES = 3
PARTS = 4  # runs per setting


def chain(rule, centre, circle, boxes, two_exits, run_length, sigma, diffusion, seed, enough=1.0):
    """Send swimmers through boxes in a row, and return speed times the time at which each leaves each box, and by which exit.

    circle holds the radius of each swimmer's circle, negative if it turns clockwise. The first box starts evenly
    filled. A swimmer that leaves goes on into the next box, through a door in its right wall at the same height, and
    cannot come back. Exits are at the height centre and, with two_exits, also at -centre; they are given as 1 and -1.
    Both lead to a box of the same kind. The run stops once this share of the first half of the swimmers is through.
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    exit_rule, other_rule = RULES[rule]
    circle = np.asarray(circle, dtype=float)
    number = len(circle)
    first = number // 2
    times = np.full((number, boxes), np.inf)
    exits = np.zeros((number, boxes), dtype=int)
    box = np.zeros(number, dtype=int)
    left = np.arange(number)  # the swimmers still in some box
    positions = rng.uniform((WALL_X, Y_MIN), (X_MAX, Y_MAX), size=(number, 2))
    heading = random_headings(number, rng)
    i = 0
    while len(left) and (enough == 1 or np.mean(box[:first] == boxes) < enough):
        i += 1
        move, heading = swim(heading, SPEED, SPEED / run_length, dt, rng, SPEED / circle[left])
        move += rng.normal(scale=sigma, size=positions.shape)
        # With two exits the lower half of the box is the mirror image of the upper one, so one exit is enough.
        mirror = np.ones_like(positions)
        if two_exits:
            mirror[positions[:, 1] < 0, 1] = -1
        moved = disk_step(positions * mirror, move * mirror, 0.0, (centre - WIDTH / 2, centre + WIDTH / 2))
        positions, exit_wall, others = (part * mirror for part in moved)
        heading = turn_from(heading, exit_wall, exit_rule)
        for axis in np.eye(2):
            heading = turn_from(heading, others * axis, other_rule)
        out = positions[:, 0] < WALL_X
        if out.any():
            who = left[out]
            times[who, box[who]] = SPEED * i * dt
            exits[who, box[who]] = mirror[out, 1]
            box[who] += 1
            positions[out, 0] += DEPTH
            stay = box[left] < boxes
            positions, heading, left = positions[stay], heading[stay], left[stay]
    return times, exits


def one_exit(rule, centre, radius, boxes, run_length, sigma, particles, diffusion, seed):
    """Return the times of the faster and of the slower kind. Counterclockwise swimmers are the faster ones under push."""
    turn = 1 if rule == "Push" else -1
    circle = np.repeat((turn * radius, -turn * radius), particles)
    times, _ = chain(rule, centre, circle, boxes, False, run_length, sigma, diffusion, seed, enough=0.95)
    return times[:particles], times[particles:]


def sorted_by_time(fast, slow, wanted):
    """Return what is out once this share of the faster kind is: the time, the share of the slower kind out, the purity and its error."""
    time = np.quantile(fast, wanted, method="higher")
    out = np.mean(slow <= time)
    pure = wanted / (wanted + out)
    relative = (1 - wanted) / (wanted * len(fast)) + (1 - out) / max(out * len(slow), 1)
    return time, out, pure, pure * (1 - pure) * np.sqrt(relative)


def spread_again(fast, slow, wanted, boxes):
    """Return the purity if those out are instead spread evenly in a new box each time, with this share of the faster kind left at the end."""
    each = wanted ** (1 / boxes)
    out = np.mean(slow <= np.quantile(fast, each, method="higher"))
    return wanted / (wanted + out**boxes)


def two_exits(rule, centre, radius, boxes, run_length, sigma, particles, diffusion, seed):
    """Return the times and exits of clockwise swimmers in boxes with two exits."""
    return chain(rule, centre, np.full(particles, -radius), boxes, True, run_length, sigma, diffusion, seed)


def sorted_by_exit(times, exits):
    """Return, after each box, the shares of swimmers that always took the exit preferred by their kind, or always the other, the purity
    with its error, and the mean time of the first group with its error.

    The mirror image of a clockwise swimmer that always goes down is a counterclockwise one that always goes up. So
    the second share is also that of the other kind behind the same doors.
    """
    kind = 1 if np.mean(exits[:, 0]) > 0 else -1
    rows = []
    for k in range(1, exits.shape[1] + 1):
        right, wrong = (np.all(exits[:, :k] == side, axis=1) for side in (kind, -kind))
        kept, other = right.mean(), wrong.mean()
        pure = kept / (kept + other)
        # The two shares come from the same swimmers, so the purity is a share of those in either group.
        rows.append((kept, other, pure, np.sqrt(pure * (1 - pure) / (right.sum() + wrong.sum())), *mean_and_error(times[right, k - 1])))
    return np.array(rows)


def main():
    parser = make_parser(__doc__, particles=4000)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step")
    parser.add_argument("--run-length", type=positive(float), default=25.0, help="speed / turning rate")
    args = parser.parse_args()
    if args.sigma > 0.05:
        parser.error("--sigma must be at most 0.05")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    split = list(dict.fromkeys(TWO_EXITS + tuple((GUIDED, CORNER, r) for r in RADII)))
    # Each run has its own random stream, so results don't depend on scheduling.
    seeds = iter(np.random.SeedSequence(args.seed).spawn(PARTS * (len(ONE_EXIT) + len(split))))
    settings = (args.run_length, args.sigma, args.particles, args.diffusion)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        single = {k: [pool.submit(one_exit, *k, BOXES, *settings, next(seeds)) for _ in range(PARTS)] for k in ONE_EXIT}
        double = {k: [pool.submit(two_exits, *k, TWO_BOXES, *settings, next(seeds)) for _ in range(PARTS)] for k in split}
        single, double = (
            {k: [np.concatenate(part) for part in zip(*(job.result() for job in jobs))] for k, jobs in runs.items()} for runs in (single, double)
        )

    rows = []
    print("One exit: an even mixture, once 50% or 90% of the faster kind is through all boxes")
    for number, k in enumerate(ONE_EXIT):
        for wanted in YIELDS:
            for boxes in range(1, BOXES + 1):
                found = sorted_by_time(single[k][0][:, boxes - 1], single[k][1][:, boxes - 1], wanted)
                again = spread_again(single[k][0][:, 0], single[k][1][:, 0], wanted, boxes)
                rows.append((number, wanted, boxes, *found, again))
                print(f"  {k[0]:26} exit at {k[1]:3g}, circle {k[2]:3g}, {wanted:.0%}, boxes {boxes}: speed x time {found[0]:5.1f}  slower kind out {found[1]:7.3%}"
                      f"  pure {found[2]:7.2%} +/- {found[3]:.2%}  if spread evenly before each box {again:.2%}")
    print("Two exits: swimmers that always took the exit of their kind (kept), and that always took the other")
    table = {k: sorted_by_exit(*double[k]) for k in split}
    double_rows = []
    for k in split:
        for boxes, row in enumerate(table[k], start=1):
            double_rows.append((list(RULES).index(k[0]), k[1], k[2], boxes, *row))
            print(f"  {k[0]:26} exits at {k[1]:3g}, circle {k[2]:4g}, boxes {boxes}: kept {row[0]:6.1%}  other {row[1]:7.3%}"
                  f"  pure {row[2]:7.2%} +/- {row[3]:.2%}  speed x time {row[4]:5.1f} +/- {row[5]:.1f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {"particles of each kind": PARTS * args.particles, "D": args.diffusion, "speed": SPEED, "run length": args.run_length,
              "sigma": args.sigma, "seed": args.seed}
    write_csv(
        args.output_dir / "sorting_chain_one_exit.csv",
        shared | {"options": ", ".join(f"{i} = {r.lower()} with exit at {c:g} and circle radius {a:g}" for i, (r, c, a) in enumerate(ONE_EXIT)),
                  "yield": "share of the faster kind that is through"},
        dict(zip(("option", "yield", "boxes", "speed_x_time", "slower_out", "purity", "purity_error", "purity_if_spread_again"), np.array(rows).T)),
    )
    write_csv(
        args.output_dir / "sorting_chain_two_exits.csv",
        shared | {"rules": ", ".join(f"{i} = {rule.lower()}" for i, rule in enumerate(RULES))},
        dict(zip(("rule", "exit_height", "circle_radius", "boxes", "kept", "other_kind", "purity", "purity_error", "speed_x_time", "time_error"),
                 np.array(double_rows).T)),
    )

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    rows = np.array(rows)
    for number, (k, color, marker) in enumerate(zip(ONE_EXIT, (BLUE, ORANGE, AQUA), "os^")):
        for wanted, line in zip(YIELDS, ("-", "--")):
            part = rows[(rows[:, 0] == number) & (rows[:, 1] == wanted) & (rows[:, 4] > 0)]
            a.errorbar(part[:, 2], 100 * (1 - part[:, 5]), 100 * part[:, 6], fmt=marker + line, color=color, linewidth=1.2,
                       markerfacecolor=color if line == "-" else "white",
                       label=f"{k[0].split(' (')[0]}, exit at {k[1]:g}, {wanted:.0%} through")
    a.set(title="One exit: stop at the right time")
    fast, slow = single[ONE_EXIT[1]]
    share = np.linspace(0.02, 0.95, 94)
    for boxes, color in zip((1, 2, 3), (INK, ORANGE, BLUE)):
        pure = [100 * sorted_by_time(fast[:, boxes - 1], slow[:, boxes - 1], s)[2] for s in share]
        b.plot(100 * share, pure, color=color, label=f"{boxes} box" + "es" * (boxes > 1))
        b.plot(100 * share, [100 * spread_again(fast[:, 0], slow[:, 0], s, boxes) for s in share], ":", color=color, linewidth=1.2)
    b.set(xlabel="Share of the faster kind that is through (%)", ylabel="Purity (%)", ylim=(65, 100.5),
          title="Guided, exit at 1 (dotted: spread evenly before each box)")
    b.legend()
    names = ("Guided, exits in the corners", "Guided, exits at 1", "Push, exits at 1", "Lines up, exits at 1", "Bounce, exits in the corners")
    for k, name, color, marker in zip(TWO_EXITS, names, (AQUA, ORANGE, BLUE, INK, MUTED), "^sovD"):
        part = table[k][table[k][:, 1] > 0]
        c.errorbar(range(1, len(part) + 1), 100 * (1 - part[:, 2]), 100 * part[:, 3], fmt=marker + "-", color=color, linewidth=1.2, label=name)
    c.set(title="Two exits: no timing needed")
    for ax in (a, c):
        ax.set_yscale("log")
        ax.set_ylim(0.005, 70)
        ax.set_yticks((0.01, 0.1, 1, 10, 50), ("0.01", "0.1", "1", "10", "50"))
        ax.yaxis.minorticks_off()
        ax.set(xlabel="Boxes in a row", ylabel="Wrong kind among those through (%, log scale)")
        ax.legend(fontsize=8)
    a.set_xticks(range(1, BOXES + 1))
    c.set_xticks(range(1, TWO_BOXES + 1))
    for boxes, color, marker in zip((1, 2, 3), (INK, ORANGE, BLUE), "Dso"):
        part = np.array([table[GUIDED, CORNER, r][boxes - 1] for r in RADII])
        d.errorbar(RADII, 100 * part[:, 2], 100 * part[:, 3], fmt=marker + "-", color=color, linewidth=1.2, label=f"Pure, {boxes} box" + "es" * (boxes > 1))
        d.plot(RADII, 100 * part[:, 0], marker + ":", color=color, linewidth=1.2, markerfacecolor="white", label=f"Kept, {boxes} box" + "es" * (boxes > 1))
    d.set_xscale("log")
    d.set_xticks(RADII, [f"{r:g}" for r in RADII])
    d.xaxis.minorticks_off()
    d.set(xlabel="Radius of the swimming circle (log scale)", ylabel="Share (%)", title="Two exits in the corners, guided")
    d.legend(fontsize=8)
    save_figure(fig, args.output_dir / "sorting_chain.png")


if __name__ == "__main__":
    main()
