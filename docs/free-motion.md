[Home](../README.md) | Previous: [Summary](summary.md) | Next: [Walls and gates](walls-and-gates.md)

# Free motion

Particles far from any wall, without and with inertia.

## Free diffusion

```sh
uv run python -m cases.free_diffusion
```

With no walls, the mean squared displacement in 2-D is `4 D t`, and the final
positions are Gaussian with variance `2 D t` along each axis. The script also
fits `D` from the simulated paths.

![Free diffusion](../results/free_diffusion.png)

**Result.** With 5,000 particles the fit gives `D` = 0.00498 ± 0.00004, for an input of 0.005.

Reading: Reif, *Fundamentals of Statistical and Thermal Physics*; Berg, *Random
Walks in Biology*.

## Langevin motion with inertia

```sh
uv run python -m cases.langevin
```

The other studies ignore inertia. Here particles have a velocity, which friction
damps at a rate `b = gamma / m` and random kicks restore. In 2-D the mean squared
displacement is `4 D [t - (1 - exp(-b t)) / b]`, with `D = kT / (m b)`. For
`t << 1 / b` this is ballistic, `2 (kT / m) t^2`; for `t >> 1 / b` it is diffusive,
`4 D t`. The velocity correlation decays as `exp(-b t)`.

![Langevin motion](../results/langevin.png)

**Result.** With `b = 1` and 5,000 particles, the mean squared displacement agrees with theory at both ends:

| Time | Simulation | Theory |
| --- | --- | --- |
| 0.02 | (3.97 ± 0.06) x 10^-6 | 3.97 x 10^-6 |
| 100 | 1.93 ± 0.03 | 1.98 |

Reading: Reif.

## Single-file diffusion

```sh
uv run python -m cases.single_file     # uses most CPU cores for about a minute
```

Particles in a channel too narrow to pass each other keep their order. To get far, one has to wait for its neighbours, so its mean squared displacement grows as `sqrt(t)`
instead of `t`. For points with density `rho` on a line (Harris, 1965):

```
<X^2> = (2 / rho) sqrt(D t / pi)     at long times
```

The study also uses an exact formula for all times. Points that bounce off each other do the same as points that pass and swap names. So the simulation moves them freely and sorts them
at the end, without any time steps.

![Single-file diffusion](../results/single_file.png)

Mean squared displacement with `rho = 5` and `D = 0.005`:

| Time | Random start | Exact | Evenly spaced start | Free particles |
| --- | --- | --- | --- | --- |
| 1 | 0.00708 ± 0.00002 | 0.00708 | 0.00800 ± 0.00002 | 0.01 |
| 100 | 0.1521 ± 0.0007 | 0.1515 | 0.1095 ± 0.0006 | 1 |
| 10,000 | 1.56 ± 0.02 | 1.59 | 1.13 ± 0.02 | 100 |

**The start is never forgotten.** Points that start evenly spaced spread less, by a factor `sqrt(2)` at long times.

**On a small ring,** all points move round together in the end. The mean squared displacement of 10 points then grows as `2 D t / 10`.

**Passing brings normal diffusion back.** Disks in channels 1 and 1.8 diameters wide cannot pass and follow the single-file curve. From 2 diameters on they can. At time 400 the mean squared
displacement is 0.32 ± 0.01 in the narrowest channel, 1.33 ± 0.02 at 2.2 diameters and 2.37 ± 0.03 at 3, against 4 for free particles.

The points have no error from finite steps. The disks do: on a line they are about 3% above the exact curve, and at 2.2 diameters about 4% to 7% above the value with half the step.

Reading: Harris (1965); Krapivsky, Mallick and Sadhu (2014); Wei, Bechinger and Leiderer (2000), an experiment. See the [references](references.md#diffusion-and-barrier-crossing).

---

[Home](../README.md) | Previous: [Summary](summary.md) | Next: [Walls and gates](walls-and-gates.md)
