"""Escape times without the error of finite steps: runs at several step sizes, continued to step size 0."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import escape_time, mean_and_error, write_csv, zero_step
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, save_figure
from cases.gate_width import HEIGHT, LENGTH, escape_times as diffusive_times
from cases.guided_checks import RULES, STANDARD, WIDTH, escape_times

SIGMAS = (0.05, 0.035, 0.025, 0.0175)
PARTS = (3, 3, 3, 2)  # groups of particles at each step size
WIDTHS = (0.2, 0.4, 0.8, 4.0)
PUSH, BOUNCE, LINES_UP, GUIDED_BOUNCE, GUIDED = RULES
CORNER, OFF_CENTRE = 1.8, 1.0  # heights of an exit in the corner, and halfway to it
SWIMMERS = (  # rule, the run length at which it was fastest in cases.guided_checks, and height of the exit
    (PUSH, 1.6, 0.0), (BOUNCE, 10.0, 0.0), (LINES_UP, 4.0, 0.0), (GUIDED_BOUNCE, 160.0, 0.0), (GUIDED, 160.0, 0.0),
    # Away from the middle, longer runs than in cases.guided_checks do better at small steps for some rules.
    (LINES_UP, 1000.0, CORNER), (GUIDED_BOUNCE, 64.0, CORNER), (GUIDED, 400.0, CORNER),
    (LINES_UP, 1000.0, OFF_CENTRE), (GUIDED_BOUNCE, 64.0, OFF_CENTRE), (GUIDED, 400.0, OFF_CENTRE),
)
PLACES = {0.0: "", CORNER: ", corner", OFF_CENTRE: ", off centre"}
OVERSHOOT = 0.5826  # -zeta(1/2) / sqrt(2 pi)


def swimming_times(rule, run_length, centre, sigma, particles, diffusion, seed):
    """Return speed x escape time for swimmers that start evenly spread."""
    settings = STANDARD | {"centre": centre}
    return settings["speed"] * escape_times(rule, run_length, **settings, sigma=sigma, particles=particles, diffusion=diffusion, seed=seed)


def with_edges(width):
    """Shape of the error if the edges of an exit of this width matter, where the flow outwards is largest."""
    return lambda sigma: sigma * np.log(width / sigma)


def short(option):
    rule, length, centre = option
    return f"{rule.replace(' (leave others at 45 degrees)', ', 45° elsewhere').replace(' (bounce elsewhere)', ', bounce elsewhere')}, {length:g}{PLACES[centre]}"


def main():
    parser = make_parser(__doc__, particles=4000)
    args = parser.parse_args()
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    keys = [(k, s, part) for k in (*WIDTHS, *SWIMMERS) for s, parts in zip(SIGMAS, PARTS) for part in range(parts)]
    seeds = dict(zip(keys, np.random.SeedSequence(args.seed).spawn(len(keys))))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        # The smallest steps take longest, so start them first.
        jobs = {}
        for key in sorted(keys, key=lambda key: key[1]):
            k, sigma, _ = key
            run = (args.particles, args.diffusion, seeds[key])
            jobs[key] = pool.submit(swimming_times, *k, sigma, *run) if isinstance(k, tuple) else pool.submit(diffusive_times, k, sigma, *run)
        found = {}
        for key in keys:
            found.setdefault(key[:2], []).append(jobs[key].result())
    found = {k: mean_and_error(np.concatenate(times)) for k, times in found.items()}

    def fit(k, shape=lambda size: size):
        return zero_step(SIGMAS, *np.array([found[k, s] for s in SIGMAS]).T, shape)

    print("Particles that only diffuse: mean escape time at each step size, continued to 0, and theory")
    rows, wide = [], []
    for w in WIDTHS:
        value, error, slope, misfit = fit(w)
        theory = escape_time(w, LENGTH, HEIGHT, args.diffusion)
        wide.append((w, value, error, slope / value, misfit, fit(w, with_edges(w))[0], theory))
        rows += [(WIDTHS.index(w), s, *found[w, s]) for s in SIGMAS]
        print(f"  gate {w:g}: " + "  ".join(f"{found[w, s][0]:6.1f} +/- {found[w, s][1]:4.1f}" for s in SIGMAS)
              + f"  -> {value:6.1f} +/- {error:4.1f} (theory {theory:6.1f}, {(value - theory) / error:+.1f} errors)  slope {slope / value:.2f}  chi2 {misfit:.1f}  with edges {wide[-1][5]:.1f}")
    print(f"  slope expected for the open side: {3 * OVERSHOOT / LENGTH:.2f}")
    print("Swimmers: speed x mean escape time at each step size, and continued to 0")
    limits = []
    for i, k in enumerate(SWIMMERS):
        value, error, slope, misfit = fit(k)
        limits.append((i, value, error, slope / value, misfit, fit(k, with_edges(WIDTH))[0], found[k, SIGMAS[0]][0] / value - 1))
        rows += [(len(WIDTHS) + i, s, *found[k, s]) for s in SIGMAS]
        print(f"  {short(k):36}: " + "  ".join(f"{found[k, s][0]:6.2f} +/- {found[k, s][1]:.2f}" for s in SIGMAS)
              + f"  -> {value:6.2f} +/- {error:.2f}  slope {slope / value:.2f}  chi2 {misfit:.1f}  with edges {limits[-1][5]:.2f}  at 0.05 too long by {limits[-1][6]:.1%}")
    print("Gain over the best rule for all walls, at step 0.05 and at 0")
    gains = []
    for centre, name in ((0.0, "in the middle"), (CORNER, "in the corner"), (OFF_CENTRE, "off centre")):
        same = [i for i, k in enumerate(SWIMMERS) if k[2] == centre]
        single = [i for i in same if SWIMMERS[i][0] not in (GUIDED_BOUNCE, GUIDED)]
        for i in same:
            if i in single:
                continue
            coarse = {j: found[SWIMMERS[j], SIGMAS[0]] for j in same}
            fine = {j: limits[j][1:3] for j in same}
            row = [i]
            for times in (coarse, fine):
                best = min(single, key=lambda j: times[j][0])
                gain = times[best][0] / times[i][0]
                row += [gain, gain * np.hypot(times[best][1] / times[best][0], times[i][1] / times[i][0])]
            gains.append(row)
            print(f"  exit {name}, {short(SWIMMERS[i])}: {row[1]:.2f} +/- {row[2]:.2f}, {row[3]:.2f} +/- {row[4]:.2f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    names = [f"gate {w:g} without swimming" for w in WIDTHS] + [short(k).replace(",", ";") for k in SWIMMERS]
    shared = {"particles": ", ".join(f"{p * args.particles} at {s:g}" for p, s in zip(PARTS, SIGMAS)), "D": args.diffusion, "seed": args.seed}
    write_csv(args.output_dir / "zero_step_runs.csv", shared | {"cases": ", ".join(f"{i} = {n}" for i, n in enumerate(names)), "times": "mean escape time without swimming, else speed x mean escape time"},
              dict(zip(("case", "sigma", "time", "error"), np.array(rows).T)))
    write_csv(args.output_dir / "zero_step_diffusion.csv", shared,
              dict(zip(("gate_width", "time", "error", "slope", "chi_squared", "time_if_edges_matter", "theory"), np.array(wide).T)))
    write_csv(args.output_dir / "zero_step_swimmers.csv", shared | {"cases": ", ".join(f"{i} = {n}" for i, n in enumerate(names[len(WIDTHS):]))},
              dict(zip(("case", "speed_x_time", "error", "slope", "chi_squared", "time_if_edges_matter", "excess_at_0.05"), np.array(limits).T)))
    write_csv(args.output_dir / "zero_step_gains.csv", shared | {"cases": "as in zero_step_swimmers.csv"},
              dict(zip(("case", "gain_at_0.05", "its_error", "gain_at_0", "error"), np.array(gains).T)))

    fig, axes = plt.subplots(2, 2, figsize=(11, 9), layout="constrained")
    axes = axes.ravel()
    fine = np.linspace(0, 0.053, 100)
    parts = (
        (axes[0], WIDTHS, [f"Gate {w:g}" for w in WIDTHS], (INK, BLUE, ORANGE, AQUA), "Dos^", "Diffusion only", "Mean escape time / theory"),
        (axes[1], SWIMMERS[:5], None, (INK, BLUE, ORANGE, AQUA, MUTED), "Dos^v", "Swimmers, exit in the middle", "Mean escape time / its value at step 0"),
        (axes[2], SWIMMERS[8:], None, (ORANGE, AQUA, MUTED), "s^v", "Swimmers, exit off centre", "Mean escape time / its value at step 0"),
        (axes[3], SWIMMERS[5:8], None, (ORANGE, AQUA, MUTED), "s^v", "Swimmers, exit in the corner", "Mean escape time / its value at step 0"),
    )
    for ax, options, labels, colors, markers, title, ylabel in parts:
        for k, color, marker, label in zip(options, colors, markers, labels or [short(k) for k in options]):
            value, error, slope, _ = fit(k)
            scale = value if labels is None else escape_time(k, LENGTH, HEIGHT, args.diffusion)
            ax.plot(fine, (value + slope * fine) / scale, color=color, linewidth=1.2)
            ax.errorbar(SIGMAS, *np.array([found[k, s] for s in SIGMAS]).T / scale, fmt=marker, color=color, label=label)
            ax.errorbar(0, value / scale, error / scale, fmt=marker, color=color, markerfacecolor="white", clip_on=False)
        ax.axhline(1, color=INK, linewidth=0.8, linestyle=":")
        ax.set(xlabel="Step size $\\sigma$", ylabel=ylabel, title=title, xlim=(-0.002, 0.053))
        ax.legend(fontsize=8)
    save_figure(fig, args.output_dir / "zero_step.png")


if __name__ == "__main__":
    main()
