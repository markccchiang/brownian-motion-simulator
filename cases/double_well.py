"""Double well: the time to cross the barrier, compared with Kramers' formula."""

import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis import crossing_time, kramers_time, mean_and_error, write_csv
from cases.common import BLUE, INK, MUTED, ORANGE, make_parser, plt, positive, save_figure
from simulation import double_well_step

BARRIERS = (1, 2, 3, 4, 5, 6)  # in units of kT
PATH_BARRIER = 3


def time_step(barrier, a, diffusion, resolution):
    """Return a time step that is a small part of the relaxation time in a well."""
    return resolution * a**2 / (8 * barrier * diffusion)


def crossing_times(barrier, a, particles, diffusion, resolution, seed):
    """Return the time each particle takes to first reach a from -a."""
    rng = np.random.default_rng(seed)
    dt = time_step(barrier, a, diffusion, resolution)
    x = np.full(particles, -float(a))
    times = []
    i = 0
    while len(x):
        i += 1
        x = double_well_step(x, barrier, a, diffusion, dt, rng)
        waiting = x < a
        if not waiting.all():
            times.extend([i * dt] * np.count_nonzero(~waiting))
            x = x[waiting]
    return np.array(times)


def sample_path(barrier, a, duration, diffusion, resolution, seed, samples=2000):
    """Return times and positions along the path of one particle."""
    rng = np.random.default_rng(seed)
    dt = time_step(barrier, a, diffusion, resolution)
    every = max(1, round(duration / dt / samples))
    x = np.array([-float(a)])
    path = [x[0]]
    for _ in range(samples):
        for _ in range(every):
            x = double_well_step(x, barrier, a, diffusion, dt, rng)
        path.append(x[0])
    return every * dt * np.arange(samples + 1), np.array(path)


def main():
    parser = make_parser(__doc__, particles=2000)
    parser.add_argument("--a", type=positive(float), default=1.0, help="distance from the barrier to each well")
    parser.add_argument(
        "--resolution", type=positive(float), default=0.02, help="time step over the relaxation time in a well"
    )
    args = parser.parse_args()
    if args.resolution > 0.1:
        parser.error("--resolution must be at most 0.1 for the steps to be accurate")
    if args.particles < 2:
        parser.error("--particles must be at least 2")
    a, diffusion = args.a, args.diffusion

    # Each run has its own random stream, so results don't depend on scheduling.
    *seeds, path_seed = np.random.SeedSequence(args.seed).spawn(len(BARRIERS) + 1)
    duration = 12 * crossing_time(PATH_BARRIER, a, diffusion)
    with ProcessPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) - 2)) as pool:
        # The highest barriers take longest, so start them first.
        jobs = {
            b: pool.submit(crossing_times, b, a, args.particles, diffusion, args.resolution, seed)
            for b, seed in reversed(list(zip(BARRIERS, seeds)))
        }
        path_job = pool.submit(sample_path, PATH_BARRIER, a, duration, diffusion, args.resolution, path_seed)
        means, errors = np.array([mean_and_error(jobs[b].result()) for b in BARRIERS]).T
        t, path = path_job.result()

    barriers = np.array(BARRIERS, dtype=float)
    exact = np.array([crossing_time(b, a, diffusion) for b in barriers])
    kramers = kramers_time(barriers, a, diffusion)
    print("barrier  crossing time        exact    Kramers  simulation/exact")
    for b, m, e, ex, k in zip(barriers, means, errors, exact, kramers):
        print(f"{b:4g} kT  {m:8.1f} +/- {e:5.1f}  {ex:8.1f}  {k:8.1f}  {m / ex:.3f} +/- {e / ex:.3f}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    parameters = {"D": diffusion, "a": a, "resolution": args.resolution, "seed": args.seed}
    write_csv(
        args.output_dir / "double_well.csv",
        {"particles": args.particles} | parameters,
        {
            "barrier_kT": barriers,
            "dt": time_step(barriers, a, diffusion, args.resolution),
            "crossing_time": means,
            "crossing_time_error": errors,
            "exact": exact,
            "kramers": kramers,
        },
    )
    write_csv(args.output_dir / "double_well_path.csv", {"barrier_kT": PATH_BARRIER} | parameters, {"t": t, "x": path})

    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    left.plot(t, path, color=BLUE, linewidth=0.8)
    for well in (-a, a):
        left.axhline(well, color=MUTED, linewidth=1, linestyle="--")
    left.set(xlabel="Time t", ylabel="Position x", title=f"One particle hopping, barrier {PATH_BARRIER} kT (wells dashed)")

    fine = np.linspace(BARRIERS[0], BARRIERS[-1], 100)
    right.plot(fine, [crossing_time(b, a, diffusion) for b in fine], color=INK, label="Theory, exact")
    right.plot(fine, kramers_time(fine, a, diffusion), "--", color=ORANGE, label="Kramers, high barrier")
    right.errorbar(barriers, means, errors, fmt="o", color=BLUE, label="Simulation")
    right.set_yscale("log")
    right.set(xlabel="Barrier height / kT", ylabel="Mean crossing time (log scale)", title="Higher barriers take exponentially longer")
    right.legend()
    save_figure(fig, args.output_dir / "double_well.png")


if __name__ == "__main__":
    main()
