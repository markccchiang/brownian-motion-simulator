"""Self-propelled particles: one example path to the gate for each wall rule."""

import numpy as np

from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, save_figure
from cases.guided_escape import GUIDED
from cases.wall_sliding import RULES, turn_at_walls
from simulation import GATE, WALL_X, X_MAX, Y_MAX, Y_MIN, step_dt, step_with_contacts, swim

SPEED, TURNING, SIGMA = 0.08, 0.005, 0.05
START, HEADING = (2.5, 0.8), np.radians(40)
# Mean escape times of slow turners through this gate, from cases.guided_escape
TYPICAL = {"push": 1252, "bounce": 832, GUIDED: 153}
TITLES = {"push": "Push", "bounce": "Bounce", GUIDED: "Guided"}


def path(rule, diffusion, seed):
    """Return one swimmer's positions from the start until it leaves, and its escape time."""
    rng = np.random.default_rng(seed)
    dt = step_dt(diffusion, SIGMA)
    positions, heading = np.array([START]), np.array([HEADING])
    points = [positions[0]]
    while positions[0, 0] >= WALL_X:
        move, heading = swim(heading, SPEED, TURNING, dt, rng)
        positions, away = step_with_contacts(positions, SIGMA, rng, GATE, move)
        heading = turn_at_walls(heading, away, rule)
        points.append(positions[0])
    return np.array(points), (len(points) - 1) * dt


def typical_path(rule, diffusion, seed, tries):
    """Return the path, out of several, whose escape time is closest to the mean."""
    seeds = np.random.SeedSequence(seed).spawn(tries)
    return min((path(rule, diffusion, s) for s in seeds), key=lambda p: abs(np.log(p[1] / TYPICAL[rule])))


def main():
    parser = make_parser(__doc__, particles=40)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 4.9), layout="constrained", sharey=True)
    for ax, (rule, title), color in zip(axes, TITLES.items(), (BLUE, ORANGE, AQUA)):
        points, time = typical_path(rule, args.diffusion, args.seed, args.particles)
        print(f"{title}: escapes at {time:.0f}, mean {TYPICAL[rule]}")
        dividing, outer = RULES[rule]
        wall = {False: {"color": INK, "linewidth": 4}, True: {"color": MUTED, "linewidth": 2, "linestyle": (0, (3, 2))}}
        ax.plot([WALL_X, X_MAX, X_MAX, WALL_X], [Y_MAX, Y_MAX, Y_MIN, Y_MIN], **wall[outer], clip_on=False)
        for ends in ((Y_MIN, GATE[0]), (GATE[1], Y_MAX)):
            ax.plot([WALL_X, WALL_X], ends, **wall[dividing], clip_on=False)
        ax.plot(*points.T, color=color, linewidth=0.7)
        ax.plot(*START, "o", color=INK, markersize=7, markeredgecolor="white")
        ax.annotate("exit", (WALL_X - 0.08, 0), ha="right", va="center", color=INK)
        ax.set(xlim=(WALL_X - 0.5, X_MAX + 0.1), ylim=(Y_MIN - 0.1, Y_MAX + 0.1), aspect="equal", title=f"{title}: out after {time:.0f}")
        ax.axis("off")
    solid = plt.Line2D([], [], **wall[False], label="Wall that only stops swimmers")
    dashed = plt.Line2D([], [], **wall[True], label="Wall that turns swimmers away")
    start = plt.Line2D([], [], color=INK, marker="o", linestyle="", label="Start")
    fig.legend(handles=[solid, dashed, start], loc="outside lower center", ncols=3)
    save_figure(fig, args.output_dir / "example_paths.png")


if __name__ == "__main__":
    main()
