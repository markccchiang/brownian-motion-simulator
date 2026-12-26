"""Self-propelled particles that swim in circles: an exit off centre sorts them by the direction they turn."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import mean_and_error, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_checks import RULES, disk_step, escape_times, turn_from
from cases.self_propelled import random_headings
from simulation import CLOSED, WALL_X, X_MAX, Y_MAX, Y_MIN, step_dt, swim

SPEED = 0.08
RADII = (8.0, 4.0, 2.5, 2.0, 1.5, 1.0, 0.5)  # radius of the swimming circle
CENTRE = 1.0  # height of the exit, halfway between the middle and the upper corner
CENTRES = (0.0, 0.5, 1.0, 1.4, 1.8)
GUIDED = "Guided (bounce elsewhere)"
MIXTURES = (("Push", 2.5), (GUIDED, 1.0))  # shown in detail
LEFT, RIGHT = 1, -1  # counterclockwise and clockwise
CLOSED_RADIUS, CLOSED_DISTANCE = 1.0, 60.0  # for the closed box: circle radius, and distance swum


def leaving_times(rule, centre, circle, run_length, sigma, particles, diffusion, seed):
    """Return speed times the escape time of each swimmer. It turns clockwise if circle, its circle's radius, is negative."""
    return SPEED * escape_times(rule, run_length, SPEED, 0.0, centre, False, sigma, particles, diffusion, seed, SPEED / circle)


def corner_shares(rule, circle, run_length, sigma, particles, diffusion, seed):
    """Return the shares of swimmers in the 1 x 1 upper and lower corners at the exit wall, with the exit closed.

    They are averaged over the second half of the run, in which each swims CLOSED_DISTANCE.
    """
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, sigma)
    exit_rule, other_rule = RULES[rule]
    positions = rng.uniform((WALL_X, Y_MIN), (X_MAX, Y_MAX), size=(particles, 2))
    heading = random_headings(particles, rng)
    steps = round(CLOSED_DISTANCE / (SPEED * dt))
    shares = []
    for i in range(steps):
        move, heading = swim(heading, SPEED, SPEED / run_length, dt, rng, SPEED / circle)
        positions, exit_wall, others = disk_step(positions, move + rng.normal(scale=sigma, size=positions.shape), 0.0, CLOSED)
        heading = turn_from(heading, exit_wall, exit_rule)
        for axis in np.eye(2):
            heading = turn_from(heading, others * axis, other_rule)
        if i >= steps // 2:
            near = positions[:, 0] < WALL_X + 1
            shares.append((np.mean(near & (positions[:, 1] > Y_MAX - 1)), np.mean(near & (positions[:, 1] < Y_MIN + 1))))
    return tuple(np.mean(shares, axis=0))


def ratio(top, bottom):
    """Return the ratio of two mean times and its standard error."""
    (a, da), (b, db) = mean_and_error(top), mean_and_error(bottom)
    return a / b, a / b * np.hypot(da / a, db / b)


def purity(fast, slow, share):
    """Return how pure an even mixture is once this share of the fast kind has left.

    The first value is the share of the fast kind among those out, the second that of the slow kind among those still inside.
    """
    out = np.mean(slow <= np.quantile(fast, share))
    return share / (share + out), (1 - out) / (2 - share - out)


def main():
    parser = make_parser(__doc__, particles=2000)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step")
    parser.add_argument("--run-length", type=positive(float), default=25.0, help="speed / turning rate")
    args = parser.parse_args()
    if args.sigma > 0.05:
        parser.error("--sigma must be at most 0.05")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    pairs = [(rule, CENTRE, a) for rule in RULES for a in RADII]
    pairs = list(dict.fromkeys(pairs + [(rule, c, a) for rule, a in MIXTURES for c in CENTRES]))
    # Each run has its own random stream, so results don't depend on scheduling.
    seeds = iter(np.random.SeedSequence(args.seed).spawn(2 * len(pairs) + len(RULES)))
    settings = (args.run_length, args.sigma, args.particles, args.diffusion)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = {(*k, turn): pool.submit(leaving_times, k[0], k[1], turn * k[2], *settings, next(seeds)) for k in pairs for turn in (LEFT, RIGHT)}
        closed = {rule: pool.submit(corner_shares, rule, CLOSED_RADIUS, *settings, next(seeds)) for rule in RULES}
        times = {k: job.result() for k, job in jobs.items()}
        closed = {rule: job.result() for rule, job in closed.items()}

    ratios = {k: ratio(times[*k, RIGHT], times[*k, LEFT]) for k in pairs}
    rows = []
    print("Speed x mean escape time of counterclockwise (ccw) and clockwise (cw) swimmers, and, for an even")
    print("mixture, the share of the faster kind outside / of the slower kind inside, once 50% and 90% of the faster have left")
    for k in pairs:
        rule, centre, a = k
        left, right = times[*k, LEFT], times[*k, RIGHT]
        fast, slow = (left, right) if left.mean() < right.mean() else (right, left)
        pure = [value for share in (0.5, 0.9) for value in purity(fast, slow, share)]
        (m, dm), (n, dn) = mean_and_error(left), mean_and_error(right)
        rows.append((list(RULES).index(rule), centre, a, m, dm, n, dn, *ratios[k], *pure))
        print(f"  {rule:36} exit at {centre:3g}, circle {a:3g}: ccw {m:5.1f} +/- {dm:.1f}  cw {n:5.1f} +/- {dn:.1f}"
              f"  cw / ccw {ratios[k][0]:5.2f} +/- {ratios[k][1]:.2f}  pure {pure[0]:.0%} / {pure[1]:.0%}, {pure[2]:.0%} / {pure[3]:.0%}")
    print(f"Closed box, ccw, circle {CLOSED_RADIUS:g}: share in the upper and lower corner at the exit wall (evenly spread: 8.3%)")
    for rule, (upper, lower) in closed.items():
        print(f"  {rule:36} {upper:.1%} {lower:.1%}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shared = {
        "particles of each kind": args.particles, "D": args.diffusion, "speed": SPEED, "run length": args.run_length,
        "sigma": args.sigma, "seed": args.seed, "rules": ", ".join(f"{i} = {rule.lower()}" for i, rule in enumerate(RULES)),
    }
    write_csv(
        args.output_dir / "sorting_swimmers.csv",
        shared | {"times": "speed x mean escape time", "out": "share of the faster kind among those out, once 50% or 90% of it have left", "in": "share of the slower kind among those still inside"},
        dict(zip(("rule", "exit_centre", "circle_radius", "counterclockwise", "counterclockwise_error", "clockwise", "clockwise_error",
                  "ratio", "ratio_error", "out_50", "in_50", "out_90", "in_90"), np.array(rows).T)),
    )
    write_csv(
        args.output_dir / "sorting_swimmers_closed.csv",
        shared | {"circle radius": CLOSED_RADIUS, "turning": "counterclockwise"},
        dict(zip(("rule", "upper_corner", "lower_corner"), np.array([(i, *closed[rule]) for i, rule in enumerate(RULES)]).T)),
    )

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    for rule, color in (("Push", BLUE), (GUIDED, AQUA)):
        for turn, marker, line, name in ((LEFT, "o", "-", "counterclockwise"), (RIGHT, "s", "--", "clockwise")):
            a.errorbar(RADII, *np.array([mean_and_error(times[rule, CENTRE, r, turn]) for r in RADII]).T, fmt=marker + line, color=color,
                       linewidth=1.2, markerfacecolor=color if turn == LEFT else "white", label=f"{rule.split(' (')[0]}, {name}")
    a.set_yscale("log")
    a.set_yticks((10, 20, 50, 100, 200), ("10", "20", "50", "100", "200"))
    a.set(ylabel="Speed x mean escape time (log scale)", title=f"Exit {CENTRE:g} above the middle")
    a.legend()
    for rule, color, marker in zip(RULES, (BLUE, ORANGE, INK, AQUA, AQUA), "osD^v"):
        b.errorbar(RADII, *np.array([ratios[rule, CENTRE, r] for r in RADII]).T, fmt=marker + "-", color=color, linewidth=1.2,
                   markerfacecolor="white" if marker == "v" else color, label=rule)
    b.set(title=f"Which kind leaves first, exit {CENTRE:g} above the middle")
    b.legend(fontsize=8)
    for ax in (a, b):
        ax.set_xscale("log")
        ax.set_xticks((8, 4, 2, 1, 0.5), ("8", "4", "2", "1", "0.5"))
        ax.xaxis.minorticks_off()
        ax.invert_xaxis()
        ax.set_xlabel("Radius of the swimming circle (log scale)")
    for (rule, radius), color, marker in zip(MIXTURES, (BLUE, AQUA), "o^"):
        name = f"{rule.split(' (')[0]}, circle radius {radius:g}"
        c.errorbar(CENTRES, *np.array([ratios[rule, y, radius] for y in CENTRES]).T, fmt=marker + "-", color=color, linewidth=1.2, label=name)
        left, right = times[rule, CENTRE, radius, LEFT], times[rule, CENTRE, radius, RIGHT]
        fast, slow = (left, right) if left.mean() < right.mean() else (right, left)
        share = np.linspace(0.05, 0.99, 95)
        outside, inside = 100 * np.array([purity(fast, slow, s) for s in share]).T
        d.plot(100 * share, outside, color=color, label=f"{name}: faster kind outside")
        d.plot(100 * share, inside, "--", color=color, label=f"{name}: slower kind inside")
    c.set(xlabel="Height of the exit above the middle (the corner is at 2)", title="Effect of the exit's position")
    c.legend()
    for ax in (b, c):
        ax.set_yscale("log")
        ax.set_yticks((0.05, 0.1, 0.2, 0.5, 1, 2, 5), ("0.05", "0.1", "0.2", "0.5", "1", "2", "5"))
        ax.yaxis.minorticks_off()
        ax.axhline(1, color=MUTED, linewidth=1, linestyle=":")
        ax.set_ylabel("Clockwise / counterclockwise time (log scale)")
    d.axhline(50, color=MUTED, linewidth=1, linestyle=":")
    d.set_ylim(45, 100)
    d.set(xlabel="Share of the faster kind that has left (%)", ylabel="Purity (%)",
          title=f"Sorting an even mixture, exit {CENTRE:g} above the middle")
    d.legend(fontsize=8)
    save_figure(fig, args.output_dir / "sorting_swimmers.png")


if __name__ == "__main__":
    main()
