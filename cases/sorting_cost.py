"""What sorting costs: the entropy that swimmers lose by being sorted, against the work they spend on swimming and turning."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import sorted_bits, turning_work, write_csv
from cases.common import AQUA, BLUE, INK, ORANGE, make_parser, plt, positive, save_figure
from cases.guided_checks import RULES
from cases.sorting_leaks import OPTIONS, RECORDS, leaky_rows, own_side
from cases.sorting_swimmers import SPEED
from simulation import DEFAULT_D

NAMES = ("Guided, exits in the corners", "Guided, exits at 1", "Push, exits at 1")
BOXES = (1, 2, 3)
LEAKS = (0.0, 1.0)  # one-way doors and plain holes
SCANNED = (OPTIONS[0], OPTIONS[2])
RUN_LENGTHS = (2.5, 5.0, 10.0, 25.0, 100.0)
SPREADING = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0)  # D / the usual one; the same as dividing all speeds by this number
CLOSED = ((OPTIONS[0], 0.0), (OPTIONS[0], 1.0), (OPTIONS[2], 1.0))  # option, leak
DISTANCE = 400.0  # that each swims in a closed device
PARTS = 4  # runs per setting
LEAST = np.log(2)  # work per bit, in units of kT


def small_step(sigma, diffusion):
    """Return a step that keeps the distance swum per step from growing if D is small."""
    return sigma * min(1.0, np.sqrt(diffusion / DEFAULT_D))


def run(option, leak, boxes, run_length, sigma, particles, diffusion, seed):
    """Return, for each swimmer, 1 if it came out at the end of its kind, -1 at the other or 0 if it was taken out, speed x time, and the swimming work."""
    _, end, times, work = leaky_rows(*option, leak, boxes, run_length, small_step(sigma, diffusion), particles, diffusion, seed, cost=True)
    return end * own_side(option[0]), times, work


def costs(end, times, work, run_length, circle):
    """Return the shares at the right and at the wrong end, bits per swimmer, speed x time, the work of swimming and of turning, and the work per bit with its error.

    All swimmers count, also those that are taken out. The errors come from repeating the sum with groups of swimmers left out.
    """
    def total(chosen):
        kept, other = np.mean(end[chosen] == 1), np.mean(end[chosen] == -1)
        turning = turning_work(times[chosen].mean(), run_length, circle)
        bits = float(sorted_bits(kept, other))
        return kept, other, bits, times[chosen].mean(), work[chosen].mean(), turning, (work[chosen].mean() + turning) / bits

    group = np.arange(len(end)) % 20
    without = np.array([total(group != g)[-1] for g in range(20)])
    return *total(group >= 0), np.sqrt(19 * without.var())


def main():
    parser = make_parser(__doc__, particles=1000)
    parser.add_argument("--sigma", type=positive(float), default=0.05, help="standard deviation of a diffusive step")
    args = parser.parse_args()
    if args.sigma > 0.05:
        parser.error("--sigma must be at most 0.05")
    if args.particles < 100:
        parser.error("--particles must be at least 100")

    usual = 25.0
    settings = [(o, leak, boxes, usual, 1.0) for o in OPTIONS for leak in LEAKS for boxes in BOXES if leak == 0 or boxes > 1]
    settings += [(o, 0.0, 2, length, d) for o in SCANNED for length in RUN_LENGTHS for d in SPREADING]
    settings = list(dict.fromkeys(settings))
    seeds = iter(np.random.SeedSequence(args.seed).spawn(PARTS * (len(settings) + len(CLOSED))))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        closed = {k: [pool.submit(leaky_rows, *k[0], k[1], 2, usual, args.sigma, args.particles // 2, args.diffusion, next(seeds), closed=DISTANCE, cost=True)
                      for _ in range(PARTS)] for k in CLOSED}
        jobs = {k: [pool.submit(run, *k[:4], args.sigma, args.particles, k[4] * args.diffusion, next(seeds)) for _ in range(PARTS)] for k in settings}
        closed = {k: [np.concatenate(part, axis=1) for part in zip(*(job.result() for job in found))] for k, found in closed.items()}
        table = {k: costs(*(np.concatenate(part) for part in zip(*(job.result() for job in found))), k[3], k[0][2]) for k, found in jobs.items()}

    print(f"Bits learned per swimmer, and the work spent on it in units of kT. The least possible is ln 2 = {LEAST:.3f} per bit")
    for (o, leak, boxes, length, d), (kept, other, bits, time, swimming, turning, each, error) in table.items():
        print(f"  {o[0]:26} exits at {o[1]:3g}, leak {leak:g}, boxes {boxes}, run length {length:5g}, D x {d:4g}: kept {kept:6.1%}  other {other:6.2%}  bits {bits:.3f}"
              f"  speed x time {time:5.1f}  swimming {swimming:6.0f}  turning {turning:5.0f}  per bit {each:6.0f} +/- {error:4.0f} = {each / LEAST:6.0f} x least")
    print("Cheapest of the scanned settings with two boxes, if at least this many bits are wanted")
    for o in SCANNED:
        for wanted in (0.0, 0.5, 0.7, 0.8):
            good = [k for k in settings if k[0] == o and k[1:3] == (0.0, 2) and table[k][2] >= wanted]
            if good:
                best = min(good, key=lambda k: table[k][6])
                print(f"  {wanted:g} bits, {o[0]:26}: run length {best[3]:g}, D x {best[4]:g}: {table[best][2]:.2f} bits, {table[best][6]:.0f} +/- {table[best][7]:.0f} per bit")
    print("Closed device: bits per swimmer held, and the work spent so far")
    distances = DISTANCE * np.arange(1, RECORDS + 1) / RECORDS
    held = {}
    for (o, leak), (ends, work) in closed.items():
        kind = own_side(o[0])
        bits = sorted_bits(np.mean(ends == kind, axis=1), np.mean(ends == -kind, axis=1))
        spent = work.mean(axis=1) + turning_work(distances, usual, o[2])
        held[o, leak] = bits, spent
        print(f"  {o[0]:26} exits at {o[1]:3g}, leak {leak:g}: " + ", ".join(f"after {distances[i]:.0f}: {bits[i]:.3f} bits, {spent[i]:.0f}" for i in (3, 9, 19, 39)))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    header = {"D": args.diffusion, "speed": SPEED, "sigma": args.sigma, "seed": args.seed, "work": "kT",
              "rules": ", ".join(f"{i} = {rule.lower()}" for i, rule in enumerate(RULES))}
    write_csv(
        args.output_dir / "sorting_cost.csv", {"particles": PARTS * args.particles} | header,
        dict(zip(("rule", "exit_height", "circle_radius", "leak", "boxes", "run_length", "D_factor", "kept", "other_kind", "bits", "speed_x_time", "swimming_work",
                  "turning_work", "work_per_bit", "error"), np.array([(list(RULES).index(k[0][0]), *k[0][1:], *k[1:], *row) for k, row in table.items()]).T)),
    )
    write_csv(
        args.output_dir / "sorting_cost_closed.csv", {"particles": PARTS * (args.particles // 2), "run length": usual} | header,
        dict(zip(("rule", "exit_height", "circle_radius", "leak", "distance", "bits", "work"),
                 np.array([(list(RULES).index(o[0]), *o[1:], leak, *row) for (o, leak), found in held.items() for row in zip(distances, *found)]).T)),
    )

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    for o, name, color, marker in zip(OPTIONS, NAMES, (AQUA, ORANGE, BLUE), "^so"):
        part = np.array([table[o, 0.0, boxes, usual, 1.0] for boxes in BOXES])
        a.plot(part[:, 4] + part[:, 5], part[:, 2], marker + "-", color=color, linewidth=1.2, label=name)
        for boxes, row in zip(BOXES, part):
            a.annotate(f"{boxes}", (row[4] + row[5], row[2]), textcoords="offset points", xytext=(6, -12), color=INK, fontsize=9)
    a.set(xlabel="Work per swimmer / kT", ylabel="Bits learned per swimmer", xlim=(0, None), ylim=(0, 1), title="More boxes sort better, for more work (numbers: boxes)")
    a.legend(fontsize=8, loc="lower right")
    for o, name, color, marker in zip(SCANNED, (NAMES[0], NAMES[2]), (AQUA, BLUE), "^o"):
        for ax, values, keys in ((b, RUN_LENGTHS, [(o, 0.0, 2, x, 1.0) for x in RUN_LENGTHS]), (c, 1 / np.array(SPREADING), [(o, 0.0, 2, usual, x) for x in SPREADING])):
            part = np.array([table[k] for k in keys])
            ax.errorbar(values, part[:, 6], part[:, 7], fmt=marker + "-", color=color, linewidth=1.2, label=name)
    b.set_xscale("log")
    c.set_xscale("log")
    b.set(xlabel="Run length (log scale)", title="Two boxes: a medium run length is cheapest")
    b.set_xticks(RUN_LENGTHS, [f"{x:g}" for x in RUN_LENGTHS])
    c.set(xlabel="Speed / the usual speed (log scale)", title="Two boxes: slow swimmers sort more cheaply, up to a point")
    c.set_xticks((0.125, 0.25, 0.5, 1, 2, 4), ("1/8", "1/4", "1/2", "1", "2", "4"))
    for ax in (b, c):
        ax.set_yscale("log")
        ax.set_yticks((300, 500, 1000, 2000, 4000), ("300", "500", "1000", "2000", "4000"))
        ax.xaxis.minorticks_off()
        ax.yaxis.minorticks_off()
        ax.set_ylabel("Work per bit / kT (log scale)")
        ax.legend(fontsize=8)
    for ((o, leak), (bits, spent)), color, line in zip(held.items(), (AQUA, AQUA, BLUE), ("-", "--", "-")):
        d.plot(spent, bits, line, color=color, linewidth=1.5, label=f"{NAMES[OPTIONS.index(o)]}, {'plain holes' if leak else 'one-way doors'}")
    d.set_xscale("log")
    d.set(xlabel="Work spent so far, per swimmer / kT (log scale)", ylabel="Bits held per swimmer", ylim=(0, 1), title="Closed device: the swimmers go on paying")
    d.legend(fontsize=8, loc="lower right")
    save_figure(fig, args.output_dir / "sorting_cost.png")


if __name__ == "__main__":
    main()
