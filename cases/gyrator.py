"""The Brownian gyrator: a particle that is hotter along one axis circles for ever, and how long it takes to see that."""

import os
from concurrent.futures import ProcessPoolExecutor
from math import erfc

import numpy as np

from analysis import filmed_area, gyrator_covariance, gyrator_motion, mean_and_error, trap_matrix, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from simulation import coupled_trap_step

SOFT, STIFF = 4.0, 16.0  # stiffness of the trap along its two axes, in kT per length^2, with the kT along x
ANGLE = 45.0  # between the soft axis and the x axis, in degrees
HOT = 4.0  # temperature along y / temperature along x
# Angle and temperature ratio
MAIN = (ANGLE, HOT)
TEMPERATURES = tuple((ANGLE, r) for r in (1.0, 1.5, 2.0, HOT, 8.0, 16.0))
ANGLES = tuple((angle, HOT) for angle in (0.0, 22.5, 67.5, 90.0))
TIME = 3200.0
LOOKS = 64  # equal intervals at which the areas are saved
DRAWN = 600.0  # length of the path that is drawn
SHORT = 50.0  # time after which the balance of forwards and backwards is checked
FRAMES = (1, 4, 16, 64, 128, 256, 512)  # steps between two frames of a film
PARTS = 4
SURE = 2  # the circling counts as seen once the mean area is this many standard deviations from 0


def swept(before, after):
    """Return the area of the triangle between the centre and a straight step, positive if counterclockwise."""
    return (before[:, 0] * after[:, 1] - before[:, 1] * after[:, 0]) / 2


def circle(angle, ratio, resolution, particles, diffusion, seed):
    """Follow particles in the steady state for TIME.

    A step takes about this share of the time in which the stiff axis pulls a particle back.
    Returns the areas swept out at LOOKS equal intervals, those of films with FRAMES steps between two frames, the heat taken
    in from the y side by the end, the entropy produced within the time SHORT in units of k, and the start of the first path.
    """
    rng = np.random.default_rng(seed)
    stiffness, temperatures = trap_matrix(SOFT, STIFF, np.radians(angle)), np.array((1.0, ratio))
    covariance = gyrator_covariance(stiffness, temperatures)
    every = LOOKS * FRAMES[-1]
    steps = every * int(np.ceil(TIME * diffusion * STIFF / resolution / every))
    dt = TIME / steps
    positions = rng.multivariate_normal((0, 0), covariance, size=particles)
    seen = {frames: positions for frames in FRAMES}
    filmed = np.zeros((len(FRAMES), particles))
    areas, path = [], [positions[0]]
    heat = np.zeros((2, particles))
    inverse = np.linalg.inv(covariance)
    surprise = (positions @ inverse * positions).sum(axis=1) / 2  # -log of the steady density
    short = round(SHORT / dt)
    for k in range(1, steps + 1):
        new = coupled_trap_step(positions, stiffness, temperatures, diffusion, dt, rng)
        # The heat that the particle takes in is the work it does against the force of the trap.
        heat += ((positions + new) / 2 @ stiffness * (new - positions)).T
        positions = new
        for f, frames in enumerate(FRAMES):
            if k % frames == 0:
                filmed[f] += swept(seen[frames], positions)
                seen[frames] = positions
        if k % (steps // LOOKS) == 0:
            areas.append(filmed[0].copy())
        if k == short:
            entropy = -heat[0] / temperatures[0] - heat[1] / temperatures[1] + (positions @ inverse * positions).sum(axis=1) / 2 - surprise
        if k * dt <= DRAWN and k % FRAMES[2] == 0:
            path.append(positions[0])
    return np.array(areas), filmed, heat[1], entropy, np.array(path)


def results(setting, areas, heat, diffusion):
    """Return measured and expected values, each with an error: area and heat per time, growth of the variance, and cost.

    The cost is the squared relative error of the area times the entropy produced, over the least possible value of 2.
    """
    mean, growth, entropy = gyrator_motion(trap_matrix(SOFT, STIFF, np.radians(setting[0])), (1.0, setting[1]), diffusion)
    if abs(mean) < 1e-12:  # trap and temperatures share their axes, or the temperatures are alike
        mean = entropy = 0.0
    area = [x / TIME for x in mean_and_error(areas[-1])]
    warm = [x / TIME for x in mean_and_error(heat)]
    # The variance grows steadily after the first half of the run.
    groups = np.array(np.split(areas, 20, axis=1))
    variances = groups.var(axis=2, ddof=1)
    spread = mean_and_error((variances[:, -1] - variances[:, LOOKS // 2 - 1]) / (TIME / 2))
    cost = entropy * growth / (2 * mean**2) if mean else 1.0
    return area, mean, warm, mean * trap_matrix(SOFT, STIFF, np.radians(setting[0]))[0, 1], spread, growth, entropy, cost


def balance(values, width):
    """Return the logarithm of how much more often a value appears than its opposite, with its error, for bins of this width."""
    centres, logs, errors = [], [], []
    for low in np.arange(0, np.abs(values).max(), width):
        plus, minus = np.sum((values >= low) & (values < low + width)), np.sum((values <= -low) & (values > -low - width))
        if minus < 20:
            break
        inside = np.abs(values[(np.abs(values) >= low) & (np.abs(values) < low + width)])
        centres.append(inside.mean())
        logs.append(np.log(plus / minus))
        errors.append(np.sqrt(1 / plus + 1 / minus))
    return np.array(centres), np.array(logs), np.array(errors)


def main():
    parser = make_parser(__doc__, particles=2000)
    parser.add_argument("--resolution", type=positive(float), default=0.005, help="time step / shortest relaxation time of the trap")
    args = parser.parse_args()
    if args.particles < 200 or args.particles % 20:
        parser.error("--particles must be a multiple of 20, and at least 200")
    if args.resolution > 0.05:
        parser.error("--resolution must be at most 0.05")

    settings = (*TEMPERATURES, *ANGLES)
    seeds = iter(np.random.SeedSequence(args.seed).spawn(PARTS * len(settings)))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        jobs = {s: [pool.submit(circle, *s, args.resolution, args.particles, args.diffusion, next(seeds)) for _ in range(PARTS)] for s in settings}
        runs = {s: [job.result() for job in parts] for s, parts in jobs.items()}
    data = {s: [np.concatenate([part[k] for part in parts], axis=-1) for k in range(4)] for s, parts in runs.items()}

    rows, table = [], {}
    print("Temperature along x = 1. Area and heat are per unit of time; the cost is the entropy needed for a given precision, over the least possible")
    for s in settings:
        areas, _, heat, _ = data[s]
        table[s] = area, mean, warm, expected, spread, growth, entropy, cost = results(s, areas, heat, args.diffusion)
        see = SURE**2 * growth / mean**2 if mean else np.inf
        rows.append((*s, *area, mean, *warm, expected, *spread, growth, entropy, cost, see, entropy * see if mean else np.nan))
        print(f"  angle {s[0]:g}, y at {s[1]:g}: area {area[0]:+.6f} +/- {area[1]:.6f} (theory {mean:.6f}), heat {warm[0]:+.6f} +/- {warm[1]:.6f} ({expected:.6f}), "
              f"variance {spread[0]:.6f} +/- {spread[1]:.6f} ({growth:.6f}), entropy {entropy:.5f}, cost {cost:.4f}, time to see it {see:.0f}")

    stiffness, temperatures = trap_matrix(SOFT, STIFF, np.radians(ANGLE)), (1.0, HOT)
    mean, growth, entropy = gyrator_motion(stiffness, temperatures, args.diffusion)
    areas, films, _, short = data[MAIN]
    total = np.exp(-short)
    print("Mean of exp(-entropy) after a time of {:g}: {:.4f} +/- {:.4f} (theory 1); mean entropy {:.4f} +/- {:.4f} ({:.4f})".format(SHORT, *mean_and_error(total), *mean_and_error(short), entropy * SHORT))
    odds = balance(short, 0.5)
    step = TIME / (LOOKS * FRAMES[-1] * int(np.ceil(TIME * args.diffusion * STIFF / args.resolution / (LOOKS * FRAMES[-1]))))
    intervals = np.array(FRAMES) * step
    film = np.array([[x / TIME for x in mean_and_error(f)] for f in films])
    film_theory = [filmed_area(stiffness, temperatures, args.diffusion, t) for t in intervals]
    for t, (value, error), theory in zip(intervals, film, film_theory):
        print(f"  a frame every {t:6.2f}: area {value:+.6f} +/- {error:.6f} (theory {theory:+.6f}), {value / mean:.1%} of all")
    times = TIME / LOOKS * np.arange(1, LOOKS + 1)
    wrong = np.mean(areas * np.sign(mean) < 0, axis=1)
    wrong_theory = np.array([erfc(abs(mean) * np.sqrt(t / growth / 2)) / 2 for t in times])

    args.output_dir.mkdir(parents=True, exist_ok=True)
    parameters = {"particles": PARTS * args.particles, "D along x": args.diffusion, "stiffness": f"{SOFT:g} and {STIFF:g}", "time": TIME,
                  "resolution": args.resolution, "seed": args.seed}
    write_csv(args.output_dir / "gyrator.csv", parameters,
              dict(zip(("angle", "temperature_ratio", "area_rate", "area_rate_error", "area_rate_theory", "heat_rate", "heat_rate_error", "heat_rate_theory",
                        "variance_rate", "variance_rate_error", "variance_rate_theory", "entropy_rate", "cost", "time_to_see", "entropy_to_see"), np.array(rows).T)))
    write_csv(args.output_dir / "gyrator_balance.csv", parameters | {"time": SHORT}, {"entropy": odds[0], "log_odds": odds[1], "log_odds_error": odds[2]})
    write_csv(args.output_dir / "gyrator_films.csv", parameters, {"interval": intervals, "area_rate": film[:, 0], "area_rate_error": film[:, 1], "area_rate_theory": film_theory})
    write_csv(args.output_dir / "gyrator_wrong_way.csv", parameters, {"time": times, "wrong_way": wrong, "wrong_way_theory": wrong_theory})
    draw(table, runs[MAIN][0][4], areas[:, :6], times, odds, (intervals, film, film_theory), (wrong, wrong_theory), args.diffusion, args.output_dir / "gyrator.png")


def draw(table, path, samples, times, odds, films, wrong, diffusion, target):
    """Draw the figure."""
    fig, ((a, b, c), (d, e, f)) = plt.subplots(2, 3, figsize=(17, 9.5), layout="constrained")
    stiffness, temperatures = trap_matrix(SOFT, STIFF, np.radians(ANGLE)), np.array((1.0, HOT))
    covariance = gyrator_covariance(stiffness, temperatures)
    inverse = np.linalg.inv(covariance)
    mean, growth, _ = gyrator_motion(stiffness, temperatures, diffusion)
    axis = np.linspace(-2.2, 2.2, 200)
    grid = np.stack(np.meshgrid(axis, axis), axis=-1)
    a.contour(axis, axis, np.exp(-np.einsum("...i,ij,...j", grid, inverse, grid) / 2), levels=(0.05, 0.3, 0.7), colors=MUTED, linewidths=1)
    a.plot(*path.T, color=BLUE, linewidth=0.5, alpha=0.7)
    # The mean velocity at each place: the pull of the trap, and diffusion away from where the particle often is.
    turning = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    spots = 1.55 * (np.linalg.cholesky(covariance) @ np.array((np.cos(turning), np.sin(turning)))).T
    velocity = diffusion * (spots @ inverse * temperatures - spots @ stiffness)
    a.quiver(*spots.T, *velocity.T, color=ORANGE, width=0.007, zorder=3)
    a.set(xlabel="x, cold", ylabel=f"y, {HOT:g} times as hot", xlim=(-1.8, 1.8), ylim=(-2.2, 2.2), title="One path, and the mean motion (arrows)")
    a.set_aspect("equal")

    b.plot(np.append(0, times), np.vstack((np.zeros(samples.shape[1]), samples)), color=BLUE, linewidth=0.8, alpha=0.7)
    b.plot(times, mean * times, color=INK, linewidth=1.5, label="Mean, theory")
    for side in (-1, 1):
        b.plot(times, mean * times + side * np.sqrt(growth * times), "--", color=INK, linewidth=1, label="1 standard deviation" if side > 0 else None)
    b.set(xlabel="Time", ylabel="Area swept out, counterclockwise", title="Six particles: the area they sweep out")
    b.legend(fontsize=8)

    ratios = np.geomspace(1, 16, 100)
    c.plot(ratios, [-1000 * gyrator_motion(stiffness, (1.0, r), diffusion)[0] for r in ratios], color=INK, linewidth=1.2, label="Theory")
    c.errorbar([r for _, r in TEMPERATURES], [-1000 * table[s][0][0] for s in TEMPERATURES], [1000 * table[s][0][1] for s in TEMPERATURES], fmt="o", color=BLUE, label="Simulation")
    c.set(xlabel="Temperature along y / along x", ylabel="Area per time of 1000, clockwise", title="The hotter, the faster")
    c.legend(fontsize=8)

    d.plot((0, odds[0].max()), (0, odds[0].max()), color=INK, linewidth=1.2, label="Theory: the entropy itself")
    d.errorbar(*odds, fmt="o", color=BLUE, label="Simulation")
    d.set(xlabel="Entropy produced (k)", ylabel="Log of how much likelier than its opposite", title=f"Forwards against backwards, after a time of {SHORT:g}")
    d.legend(fontsize=8)

    ratios = np.geomspace(1.2, 100, 200)
    motion = np.array([gyrator_motion(stiffness, (1.0, r), diffusion) for r in ratios])
    e.plot(ratios, SURE**2 * motion[:, 1] / motion[:, 0] ** 2, color=INK, linewidth=1.2, label="Theory")
    hot = [s for s in TEMPERATURES if s[1] > 1]
    e.errorbar([s[1] for s in hot], [SURE**2 * table[s][4][0] / table[s][0][0] ** 2 for s in hot],
               [SURE**2 * table[s][4][0] / table[s][0][0] ** 2 * np.hypot(table[s][4][1] / table[s][4][0], 2 * table[s][0][1] / table[s][0][0]) for s in hot], fmt="o", color=BLUE, label="Simulation")
    e.axhline(2 * SURE**2 / (diffusion * np.trace(stiffness)), color=ORANGE, linestyle="--", linewidth=1.2, label="Never faster than this")
    e.set_xscale("log")
    e.set_yscale("log")
    e.set_xticks((2, 5, 10, 20, 50, 100), ("2", "5", "10", "20", "50", "100"))
    e.set_yticks((100, 200, 500, 1000, 2000, 5000, 10000, 20000), ("100", "200", "500", "1000", "2000", "5000", "10,000", "20,000"))
    e.minorticks_off()
    e.set(xlabel="Temperature along y / along x (log scale)", ylabel="Time (log scale)", title=f"Time until the mean area is {SURE} standard deviations")
    e.legend(fontsize=8)

    intervals, film, _ = films
    fine = np.geomspace(intervals[0], 1.5 * intervals[-1], 200)
    f.plot(fine, [100 * filmed_area(stiffness, temperatures, diffusion, t) / mean for t in fine], color=INK, linewidth=1.2, label="Theory")
    f.errorbar(intervals, 100 * film[:, 0] / mean, 100 * film[:, 1] / abs(mean), fmt="o", color=AQUA, label="Simulation")
    f.set_xscale("log")
    f.set_xticks((0.1, 1, 10), ("0.1", "1", "10"))
    f.xaxis.minorticks_off()
    f.set(xlabel="Time between two frames (log scale)", ylabel="Area seen in the film (%)", ylim=(0, 105), title="A slow camera misses the circling")
    f.legend(fontsize=8)
    save_figure(fig, target)


if __name__ == "__main__":
    main()
