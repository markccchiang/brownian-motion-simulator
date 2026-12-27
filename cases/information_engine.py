"""Information engine: measuring where a particle is, and gaining work from what was learned."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import best_cycle, best_final_width, bit_information, feedback_gain, mean_and_error, measured_information, measured_width, write_csv
from cases.common import AQUA, BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from cases.entropy import BARRIER, bit_start, bit_step
from simulation import exact_trap_step

ERRORS = (0.2, 0.35, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0)  # standard deviation of the measurement error / spread in the trap
SPEEDS = (0.0, 1.0, 10.0, 100.0)  # durations of the feedback, in relaxation times of the trap; 0 only moves the trap
SHOWN_ERROR = 0.5
DURATIONS = (0.1, 0.2, 0.3, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 100.0)
WRONG = (0.001, 0.01, 0.05, 0.1, 0.2, 0.3, 0.4)  # chance that the answer left or right is wrong
BIT_DURATIONS = (5.0, 50.0)  # in units of a^2 / D, with the wells at -a and a
PARTS = 2


def engine(error, duration, jumps, particles, seed, whole=False, cycles=1):
    """Measure particles in a trap, use the result to gain work, and return the work done on each and the information, both per cycle.

    Units are the spread in the trap, its relaxation time and kT. The trap jumps to the most likely position of the particle and is made
    stiffer, to suit how well that is known. Then it loosens in small jumps, so that the width of the cloud grows steadily, and in the
    end it has its first stiffness again. With whole, the cloud ends as wide as in equilibrium, so that the next cycle can follow at once.
    """
    rng = np.random.default_rng(seed)
    start = measured_width(error)
    final = 1.0 if whole else best_final_width(error, duration)
    rate = (final - start) / duration if duration else 0.0
    width = start + (np.arange(jumps) + 0.5) / jumps * (final - start)
    stiffness = 1 / width**2 - rate / width if duration else np.empty(0)
    x = rng.normal(size=particles)  # from the centre of the trap
    works, informations = [], []
    for _ in range(cycles):
        seen = x + rng.normal(scale=error, size=particles)
        spread = 1 + error**2
        informations.append(np.log(spread / error**2) / 2 + seen**2 / (2 * spread) - (seen - x) ** 2 / (2 * error**2))
        work = -(x**2) / 2
        x = x - seen / spread
        before = 0.0
        for now in stiffness:
            work += (now - before) * x**2 / 2
            x = exact_trap_step(x, 0.0, now, duration / jumps, 1.0, rng)
            before = now
        works.append(work + (1 - before) * x**2 / 2)
    return np.mean(works, axis=0), np.mean(informations, axis=0)


def bit_engine(wrong, duration, dt, particles, seed):
    """Ask on which side of a double well a particle is, and gain work by running the erasing of a bit backwards. Return the work and the information.

    The tilt towards the side of the answer goes on, the barrier down, the tilt off and the barrier up, in small jumps. The largest tilt
    makes the chance of the other side equal to that of a wrong answer. Units are those of the double well in cases.entropy.
    """
    rng = np.random.default_rng(seed)
    x = bit_start(particles, rng)
    mistaken = rng.random(particles) < wrong
    x = np.where(mistaken, -1, 1) * np.abs(x)  # the side of the answer is on the right
    information = np.where(mistaken, np.log(2 * wrong) if wrong else 0.0, np.log(2 * (1 - wrong)))
    steps = round(duration / dt)
    part = np.arange(steps + 1) / steps
    corners = (0, 0.25, 0.5, 0.75, 1)
    barrier = np.interp(part, corners, (1, 1, 0, 0, 1))
    tilt = np.interp(part, corners, (0, 1, 1, 0, 0)) * np.log((1 - wrong) / wrong) / 2
    work = np.zeros(particles)
    for b0, b, f0, f in zip(barrier[:-1], barrier[1:], tilt[:-1], tilt[1:]):
        work += -2 * BARRIER * (b - b0) * x**2 - (f - f0) * x
        x = bit_step(x, b, f, dt, rng)
    return work, information


def summary(work, information):
    """Return the mean work gained and its error, the mean information, and the means of exp(-W) and exp(-W - I) with their errors."""
    return *mean_and_error(-work), information.mean(), *mean_and_error(np.exp(-work)), *mean_and_error(np.exp(-work - information))


def main():
    parser = make_parser(__doc__, particles=100000)
    parser.add_argument("--jumps", type=positive(int), default=500, help="number of small jumps in which the trap changes")
    parser.add_argument("--dt", type=positive(float), default=0.001, help="time step in the double well, in units of a^2 / D")
    args = parser.parse_args()
    if args.dt > 0.002 or args.particles < 1000:
        parser.error("--dt must be at most 0.002 and --particles at least 1000")

    trap = [(e, t, False) for e in ERRORS for t in SPEEDS] + [(SHOWN_ERROR, t, whole) for t in DURATIONS for whole in (False, True)]
    trap = list(dict.fromkeys(trap))
    bits = [(w, t) for w in WRONG for t in BIT_DURATIONS]
    seeds = iter(np.random.SeedSequence(args.seed).spawn(len(trap) + PARTS * len(bits)))
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        trap_jobs = {k: pool.submit(engine, k[0], k[1], args.jumps, args.particles, next(seeds), whole=k[2]) for k in trap}
        bit_jobs = {k: [pool.submit(bit_engine, *k, args.dt, args.particles // 10, next(seeds)) for _ in range(PARTS)] for k in bits}
        table = {k: summary(*job.result()) for k, job in trap_jobs.items()}
        bit_table = {k: summary(*(np.concatenate(part) for part in zip(*(job.result() for job in jobs)))) for k, jobs in bit_jobs.items()}

    print("Trap engine, in units of kT: work gained, and the information measured")
    rows = []
    for (error, duration, whole), found in table.items():
        theory = float(feedback_gain(error, duration, 1.0 if whole else None))
        rows.append((error, duration, whole, *found, theory, measured_information(error)))
        print(f"  error {error:4g}, duration {duration:5g}{', ends in equilibrium' if whole else '':22}: gained {found[0]:7.4f} +/- {found[1]:.4f} (theory {theory:7.4f})"
              f"  information {measured_information(error):.4f}  mean of exp(-W) {found[3]:6.3f} +/- {found[4]:.3f}  of exp(-W - I) {found[5]:.4f} +/- {found[6]:.4f}")
    print(f"Most power with error {SHOWN_ERROR:g}, in theory: {best_cycle(SHOWN_ERROR)[1]:.3f} kT per relaxation time, in cycles of {best_cycle(SHOWN_ERROR)[0]:.3f}")
    print("One-bit engine")
    bit_rows = []
    for (wrong, duration), found in bit_table.items():
        bit_rows.append((wrong, duration, *found, float(bit_information(wrong))))
        print(f"  wrong {wrong:5.1%}, duration {duration:3g}: gained {found[0]:7.4f} +/- {found[1]:.4f}  information {bit_rows[-1][-1]:.4f}"
              f"  mean of exp(-W) {found[3]:.3f} +/- {found[4]:.3f}  of exp(-W - I) {found[5]:.4f} +/- {found[6]:.4f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    header = {"seed": args.seed, "units": "kT, spread in the trap, relaxation time; natural units of information"}
    columns = ("gained", "error_of_gained", "sampled_information", "mean_exp_work", "mean_exp_work_error", "mean_exp_both", "mean_exp_both_error")
    write_csv(args.output_dir / "information_engine_trap.csv", {"particles": args.particles, "jumps": args.jumps} | header,
              dict(zip(("measurement_error", "duration", "ends_in_equilibrium", *columns, "theory", "information"), np.array(rows, dtype=float).T)))
    write_csv(args.output_dir / "information_engine_bit.csv", {"particles": PARTS * (args.particles // 10), "dt": args.dt, "barrier": BARRIER, "duration": "in a^2 / D"} | header,
              dict(zip(("wrong_answers", "duration", *columns, "information"), np.array(bit_rows).T)))

    fig, ((a, b), (c, d)) = plt.subplots(2, 2, figsize=(12, 9.5), layout="constrained")
    fine = np.geomspace(ERRORS[0], ERRORS[-1], 200)
    a.plot(fine, measured_information(fine), ":", color=INK, linewidth=1.5, label="Information: the most that can be gained")
    for duration, color, marker, name in zip((0.0, 1.0, 100.0), (ORANGE, AQUA, BLUE), "s^o", ("only moving the trap", "within 1 relaxation time", "within 100")):
        a.plot(fine, feedback_gain(fine, duration), color=color, linewidth=1.2)
        a.errorbar(ERRORS, *np.array([table[e, duration, False][:2] for e in ERRORS]).T, fmt=marker, color=color, label=f"Gained, {name}")
    a.set_xscale("log")
    a.set_xticks(ERRORS, [f"{e:g}" for e in ERRORS])
    a.xaxis.minorticks_off()
    a.set(xlabel="Measurement error / spread in the trap (log scale)", ylabel="Work / kT", title="Trap engine: better measurements pay more (lines: theory)")
    fine = np.geomspace(DURATIONS[0], DURATIONS[-1], 200)
    known = measured_information(SHOWN_ERROR)
    b.axhline(known, color=INK, linestyle=":", linewidth=1.5, label="Information")
    b.axhline(0, color=INK, linewidth=0.8)
    for whole, color, marker, name in ((False, BLUE, "o", "Best single use"), (True, ORANGE, "s", "Ready for the next cycle at once")):
        b.plot(fine, feedback_gain(SHOWN_ERROR, fine, 1.0 if whole else None), color=color, linewidth=1.2)
        b.errorbar(DURATIONS, *np.array([table[SHOWN_ERROR, t, whole][:2] for t in DURATIONS]).T, fmt=marker, color=color, label=name)
    b.set_xscale("log")
    b.set(xlabel="Duration / relaxation time (log scale)", ylabel="Work gained / kT", title=f"Trap engine: haste wastes information (error {SHOWN_ERROR:g})", ylim=(-1, 1))
    c.axhline(1, color=MUTED, linewidth=1.2, label="Theorem for exp(-W - I)")
    fine = np.geomspace(ERRORS[0], ERRORS[-1], 200)
    c.plot(fine, 1 + 1 / fine**2, color=ORANGE, linewidth=1.2, label="Theory for exp(-W), only moving the trap")
    for duration, column, color, marker, name in ((0.0, 3, ORANGE, "s", "exp(-W), only moving the trap"), (0.0, 5, AQUA, "^", "exp(-W - I), only moving the trap"),
                                                  (10.0, 5, BLUE, "o", "exp(-W - I), within 10 relaxation times")):
        c.errorbar(ERRORS, *np.array([table[e, duration, False][column : column + 2] for e in ERRORS]).T, fmt=marker, color=color, label=name)
    c.annotate("Too low: rare particles\nthat matter are missed", (0.21, 1.9), fontsize=8, color=MUTED, va="center")
    c.set_xscale("log")
    c.set_yscale("log")
    c.set_xticks(ERRORS, [f"{e:g}" for e in ERRORS])
    c.set_yticks((0.5, 1, 2, 5, 10, 20), ("0.5", "1", "2", "5", "10", "20"))
    c.minorticks_off()
    c.set(xlabel="Measurement error / spread in the trap (log scale)", ylabel="Mean (log scale)", title="Jarzynski's equality needs the information")
    fine = np.linspace(0, 0.5, 200)
    d.plot(100 * fine, bit_information(fine), ":", color=INK, linewidth=1.5, label="Information: the most that can be gained")
    for duration, color, marker in zip(BIT_DURATIONS, (ORANGE, BLUE), "so"):
        d.errorbar(100 * np.array(WRONG), *np.array([bit_table[w, duration][:2] for w in WRONG]).T, fmt=marker, color=color, label=f"Gained within {duration:g} $a^2/D$")
    d.axhline(0, color=INK, linewidth=0.8)
    d.set(xlabel="Wrong answers (%)", ylabel="Work / kT", title="One-bit engine: is the particle left or right?")
    for ax in (a, b, c, d):
        ax.legend(fontsize=8)
    save_figure(fig, args.output_dir / "information_engine.png")


if __name__ == "__main__":
    main()
