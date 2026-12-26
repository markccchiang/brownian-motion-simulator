"""Self-propelled particles: where the gain of guiding walls disappears between a square and a circle."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import aligned_disk_escape_time, mean_and_error, touch_chance, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_checks import turn_from
from cases.self_propelled import random_headings
from simulation import step_sigma, swim

# All chambers have the area of a circle of radius 1, and the speed is 1.
AREA = np.pi
EXIT = 0.2
NOISES = (1e-4, 0.032)  # diffusion constants; the second matches the box of the other studies
SINGLE = {"push": "push", "bounce": "bounce", "line up": 0}
AWAY = 45  # angle at which swimmers leave the walls that don't guide them
# Persistence lengths tried. Bounce depends little on it, and is never close to the best.
LENGTHS = {"push": (1.5, 3.0), "bounce": (10.0,), "line up": (10.0, 100.0, 1000.0), "guided": (5.0, 30.0, 300.0)}
GUIDES = (0.1, 0.15, 0.25, 0.4)  # shares of the wall that guide, tried besides the exit wall itself
LAW_FLATS = (0.3, 0.6, 1.0, 1.5)
# Persistence length and diffusion constant at which only one of them takes swimmers off the wall.
LIMITS = {0.5: (1e8, 1e-4), 0.25: (1000.0, 1e-10)}


class Shape:
    """A convex chamber whose exit is a straight opening, centred on the x axis, at x = exit_x.

    Walls are flat, given by unit normals pointing outwards and distances from the
    origin, or a square with half-width core, grown by radius (a circle if core is 0)
    and centred at x = centre.
    """

    def __init__(self, normals, distances, core=None, radius=None, centre=0.0, exit_x=None):
        self.normals, self.distances = np.reshape(normals, (-1, 2)), np.asarray(distances, dtype=float)
        self.core, self.radius, self.centre = core, radius, np.array([centre, 0.0])
        self.exit_x = self.distances[0] if exit_x is None else exit_x  # the first wall holds the exit
        angles = np.linspace(0, np.pi, 20001)
        rays = np.column_stack((np.cos(angles), np.sin(angles)))
        low, high = np.zeros(len(rays)), np.full(len(rays), 3.0)
        for _ in range(45):
            middle = (low + high) / 2
            inside = self.contact(middle[:, None] * rays)[0] <= 0
            low, high = np.where(inside, middle, low), np.where(inside, high, middle)
        self.edge = low[:, None] * rays
        self.angles = angles
        self.along = np.concatenate(([0], np.hypot(*np.diff(self.edge, axis=0).T).cumsum()))

    def contact(self, points):
        """Return how far points are beyond the wall they are furthest beyond, and its outward normal."""
        depths = points @ self.normals.T - self.distances
        k = depths.argmax(axis=1)
        depth, normal = depths[np.arange(len(points)), k], self.normals[k]
        if self.radius is not None:
            offset = points - self.centre
            offset = offset - np.clip(offset, -self.core, self.core)
            distance = np.hypot(*offset.T)
            curved = distance - self.radius > depth
            depth = np.where(curved, distance - self.radius, depth)
            normal = np.where(curved[:, None], offset / np.where(distance > 0, distance, 1)[:, None], normal)
        return depth, normal

    def guide_angle(self, share):
        """Return the polar angle up to which the wall belongs to this share of the perimeter, centred on the exit."""
        return np.interp(share * self.along[-1], self.along, self.angles)

    def uniform(self, particles, rng):
        """Return positions spread evenly over the chamber."""
        found = np.empty((0, 2))
        while len(found) < particles:
            points = rng.uniform(-1.8, 1.8, size=(4 * particles, 2))
            found = np.concatenate((found, points[self.contact(points)[0] <= 0]))
        return found[:particles]


def polygon(sides):
    """Return a regular polygon with the exit in the middle of a side."""
    angles = 2 * np.pi * np.arange(sides) / sides
    distance = np.sqrt(AREA / (sides * np.tan(np.pi / sides)))
    return Shape(np.column_stack((np.cos(angles), np.sin(angles))), np.full(sides, distance))


def rounded_square(flat):
    """Return a square with round corners, whose sides have a flat part of this length."""
    radius = (-2 * flat + np.sqrt(4 * flat**2 + np.pi * (AREA - flat**2))) / np.pi
    return Shape([(1, 0)], [flat / 2 + radius], core=flat / 2, radius=radius)


def cut_circle(flat):
    """Return a circle with one flat wall of this length, which holds the exit."""
    low, high = 1.0, 2.0
    for _ in range(60):
        radius = (low + high) / 2
        half = np.arcsin(flat / 2 / radius)
        area = np.pi * radius**2 - radius**2 * (half - np.sin(half) * np.cos(half))
        low, high = (radius, high) if area < AREA else (low, radius)
    return Shape([(1, 0)], [np.sqrt(radius**2 - flat**2 / 4)], core=0.0, radius=radius)


def bowed_square(bow):
    """Return a square whose exit wall bulges outwards by bow in the middle."""
    low, high = 0.5, 1.0
    for _ in range(60):
        half = (low + high) / 2  # half the side of the square
        radius = (half**2 + bow**2) / (2 * bow)
        angle = np.arcsin(half / radius)
        area = 4 * half**2 + radius**2 * (angle - np.sin(angle) * np.cos(angle))
        low, high = (half, high) if area < AREA else (low, half)
    centre = half + bow - radius
    exit_x = centre + np.sqrt(radius**2 - EXIT**2 / 4)
    return Shape([(-1, 0), (0, 1), (0, -1)], [half] * 3, core=0.0, radius=radius, centre=centre, exit_x=exit_x)


SHAPES = (
    [("polygon", n) for n in (4, 6, 8, 12, 24)]
    + [("rounded square", flat) for flat in (1.4, 0.9, 0.5)]
    + [("circle with a flat wall", flat) for flat in (1.5, 1.0, 0.6, 0.4, EXIT)]
    + [("bowed square", bow) for bow in (0.01, 0.03, 0.1, 0.2)]
)
MAKERS = dict(zip(("polygon", "rounded square", "circle with a flat wall", "bowed square"), (polygon, rounded_square, cut_circle, bowed_square)))


def exit_wall(family, value):
    """Return the length of the flat wall that holds the exit, or of the chord of a bowed wall."""
    if family == "polygon":
        return 2 * np.sqrt(AREA * np.tan(np.pi / value) / value)
    if family == "bowed square":
        return -2 * MAKERS[family](value).edge[-1, 0]
    return value


def guides(family, value):
    """Return the shares of the perimeter to try as guiding walls, starting with the exit wall."""
    shape = MAKERS[family](value)
    half = exit_wall(family, value) / 2
    corner = np.arctan2(half, half if family == "bowed square" else shape.exit_x)
    return (float(np.interp(corner, shape.angles, shape.along) / shape.along[-1]), *GUIDES)


def escape_times(shape, guide, near, far, length, diffusion, dt, particles, seed):
    """Return each swimmer's escape time.

    Walls act by the rule near within a share guide of the perimeter, centred on the
    exit, and by the rule far elsewhere. Rules are those of guided_checks.turn_from.
    """
    rng = np.random.default_rng(seed)
    sigma = step_sigma(diffusion, dt)
    limit = shape.guide_angle(guide) + 1e-6
    positions, heading = shape.uniform(particles, rng), random_headings(particles, rng)
    times = []
    i = 0
    while len(positions):
        i += 1
        move, heading = swim(heading, 1.0, 1 / length, dt, rng)
        move += rng.normal(scale=sigma, size=positions.shape)
        new = positions + move
        beyond = new[:, 0] > shape.exit_x
        part = (shape.exit_x - positions[:, 0]) / np.where(beyond, move[:, 0], 1.0)
        left = beyond & (np.abs(positions[:, 1] + part * move[:, 1]) < EXIT / 2)
        if left.any():
            times.extend([i * dt] * np.count_nonzero(left))
            new, heading = new[~left], heading[~left]
        # Near a corner, swimmers can hit several walls in one step.
        todo = np.arange(len(new))
        for _ in range(20):
            depth, normal = shape.contact(new[todo])
            hit = depth > 0
            todo, depth, normal = todo[hit], depth[hit, None], normal[hit]
            if not len(todo):
                break
            wall = new[todo] - depth * normal
            guided = np.abs(np.arctan2(wall[:, 1], wall[:, 0])) <= limit
            new[todo] = wall - depth * normal
            for part, rule in ((guided, near), (~guided, far)):
                heading[todo[part]] = turn_from(heading[todo[part]], -normal[part], rule)
        else:
            new[todo] = positions[~left][todo]
        positions = new
    return np.array(times)


def run(shape, rule, guide, length, diffusion, dt, particles, seed):
    """Return the mean escape time and its standard error, for a shape given as (family, value)."""
    near, far = ("push", AWAY) if rule == "guided" else (SINGLE[rule], SINGLE[rule])
    return mean_and_error(escape_times(MAKERS[shape[0]](shape[1]), guide, near, far, length, diffusion, dt, particles, seed))


def slide_past_time(flat, index):
    """Return the escape time of swimmers that line up with a circle's wall, part of which is flat.

    Those that miss the exit in the flat wall go round the chamber once more.
    """
    misses = 1 / touch_chance(flat, EXIT, index) - 1
    return aligned_disk_escape_time(2 * np.arcsin(EXIT / 2), 1.0) + misses * 2 * cut_circle(flat).along[-1]


def main():
    parser = make_parser(__doc__, particles=1500)
    parser.set_defaults(diffusion=None)
    parser.add_argument("--dt", type=positive(float), default=0.005, help="time step (doubled in the search for the best settings)")
    args = parser.parse_args()
    if args.diffusion is not None:
        parser.error("this case sets its own diffusion constants")
    if args.dt > 0.01:
        parser.error("--dt must be at most 0.01")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    rules = (*SINGLE, "guided")
    settings = {
        (shape, rule): [(g, length) for g in (guides(*shape) if rule == "guided" else (1.0,)) for length in LENGTHS[rule]]
        for shape in SHAPES for rule in rules
    }
    search = [(s, r, *k, d) for d in NOISES for (s, r), options in settings.items() for k in options if len(options) > 1]
    finals = [(s, r, d) for d in NOISES for s in SHAPES for r in rules]
    law = [(flat, index) for index in LIMITS for flat in LAW_FLATS]
    # Each run has its own random stream. The chosen settings are run again with new
    # random numbers, so trying more settings does not favour a rule.
    seeds = iter(np.random.SeedSequence(args.seed).spawn(len(search) + len(finals) + len(law)))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        law_jobs = {
            (flat, i): pool.submit(run, ("circle with a flat wall", flat), "line up", 1.0, *LIMITS[i], args.dt / 5, 1000, next(seeds))
            for flat, i in law
        }
        jobs = {k: pool.submit(run, *k, 2 * args.dt, 300, next(seeds)) for k in search}
        tried = {k: job.result()[0] for k, job in jobs.items()}
        chosen = {(s, r, d): min(settings[s, r], key=lambda k: tried.get((s, r, *k, d), 0)) for s, r, d in finals}
        jobs = {k: pool.submit(run, k[0], k[1], *chosen[k], k[2], args.dt, args.particles, next(seeds)) for k in finals}
        found = {k: job.result() for k, job in jobs.items()}
        slid = {k: job.result() for k, job in law_jobs.items()}

    gains = {}
    for noise in NOISES:
        print(f"Mean escape time, diffusion constant {noise:g} (persistence length; share of the wall that guides)")
        for shape in SHAPES:
            best = min((found[shape, r, noise] for r in SINGLE), key=lambda pair: pair[0])
            guided = found[shape, "guided", noise]
            gain = best[0] / guided[0]
            gains[shape, noise] = gain, gain * np.hypot(best[1] / best[0], guided[1] / guided[0])
            cells = "  ".join(
                "{} {:5.1f} +/- {:3.1f} ({:g}{})".format(r, *found[shape, r, noise], chosen[shape, r, noise][1],
                                                        f"; {chosen[shape, r, noise][0]:.2f}" if r == "guided" else "")
                for r in rules
            )
            print(f"{shape[0]:>23} {shape[1]:<4g} exit wall {exit_wall(*shape):4.2f}  {cells}  gain {gain:.2f} +/- {gains[shape, noise][1]:.2f}")
    print("Swimmers that line up with a circle that has one flat wall")
    for index, name in ((0.5, "only diffusion"), (0.25, "only turning")):
        for flat in LAW_FLATS:
            print(f"  {name:14}  flat {flat:3.1f}  {slid[flat, index][0]:5.1f} +/- {slid[flat, index][1]:3.1f}  formula {slide_past_time(flat, index):5.1f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    families = list(MAKERS)
    parameters = {
        "seed": args.seed, "speed": 1, "area": "pi", "exit width": EXIT, "particles": args.particles, "dt": args.dt,
        "families": ", ".join(f"{k} = {f}" for k, f in enumerate(families)) + " (value: sides, flat length, flat length, bow)",
        "rules": ", ".join(f"{k} = {r}" for k, r in enumerate(rules)) + f" (leaves other walls at {AWAY} degrees)",
    }
    rows = np.array([
        (families.index(s[0]), s[1], exit_wall(*s), d, rules.index(r), chosen[s, r, d][1], chosen[s, r, d][0], *found[s, r, d])
        for s, r, d in finals
    ])
    names = ("family", "value", "exit_wall", "D", "rule", "persistence_length", "guiding_share", "escape_time", "escape_time_error")
    write_csv(args.output_dir / "box_to_circle.csv", parameters, dict(zip(names, rows.T)))
    rows = np.array([(flat, *LIMITS[i], *slid[flat, i], slide_past_time(flat, i)) for flat, i in law])
    write_csv(
        args.output_dir / "box_to_circle_law.csv", {"seed": args.seed, "exit width": EXIT, "particles": 1000, "dt": args.dt / 5},
        dict(zip(("flat", "persistence_length", "D", "escape_time", "escape_time_error", "formula"), rows.T)),
    )

    fig, axes = plt.subplots(2, 2, figsize=(11, 8.6), layout="constrained")
    for ax, noise, title in zip(axes[0], NOISES, ("Little diffusion", "Diffusion as in the box study")):
        for family, color, marker in zip(families[:3], (BLUE, ORANGE, AQUA), "os^"):
            shapes = [s for s in SHAPES if s[0] == family]
            ax.errorbar([exit_wall(*s) for s in shapes], *np.array([gains[s, noise] for s in shapes]).T,
                        fmt=marker + "-", color=color, linewidth=1.2, label=family.capitalize())
        ax.set(xlabel="Length of the flat exit wall", ylabel="Times faster than the best single rule", ylim=(0, 5.5), title=title)
        ax.legend(loc="upper left")
    ax = axes[1, 0]
    for noise, color, marker in zip(NOISES, (BLUE, ORANGE), "os"):
        shapes = [("polygon", 4)] + [s for s in SHAPES if s[0] == "bowed square"]
        ax.errorbar([0] + [s[1] for s in shapes[1:]], *np.array([gains[s, noise] for s in shapes]).T,
                    fmt=marker + "-", color=color, linewidth=1.2, label="Little diffusion" if noise == NOISES[0] else "Diffusion as in the box study")
    ax.set(xlabel="How far the exit wall bulges out", ylabel="Times faster than the best single rule", ylim=(0, 5.5), title="Square with a bowed exit wall")
    ax.legend(loc="upper right")
    for ax in (*axes[0], axes[1, 0]):
        ax.axhline(1, color=MUTED, linewidth=1, linestyle="--")
    ax = axes[1, 1]
    flats = np.linspace(EXIT, 1.6, 60)
    for index, color, marker, name in ((0.25, INK, "D", "turning"), (0.5, BLUE, "o", "diffusion")):
        ax.plot(flats, [slide_past_time(f, index) for f in flats], color=color, linewidth=1.2, label=f"Formula, {name} only")
        ax.errorbar(LAW_FLATS, *np.array([slid[f, index] for f in LAW_FLATS]).T, fmt=marker, color=color, label=f"Simulation, {name} only")
    ax.set(xlabel="Length of the flat exit wall", ylabel="Mean escape time x speed / radius", ylim=(0, None), title="Lining up with a circle that has one flat wall")
    ax.legend(loc="upper left")
    save_figure(fig, args.output_dir / "box_to_circle.png")


if __name__ == "__main__":
    main()
