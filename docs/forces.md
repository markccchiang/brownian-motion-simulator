[Home](../README.md) | Previous: [Walls and gates](walls-and-gates.md) | Next: [Active motion](active-motion.md)

# Forces and potentials

Particles that feel a steady force or sit in a potential. Inertia is ignored, except in
[one study](#barrier-crossing-with-inertia).

## Constant drift

```sh
uv run python -m cases.constant_drift
```

Particles drift down at speed `v` onto a floor, as in sedimentation. The density
settles to the exponential `(v / D) exp(-v z / D)`. With `v = m g / gamma` and
`D = kT / gamma`, this is the barometric formula `exp(-m g z / kT)`. The plot also
compares the density during the fall with the exact time-dependent solution.

Finite steps raise the settled mean height by `v dt / 2`, or 0.25% by default.

![Constant drift](../results/constant_drift.png)

**Result.** The mean settled height is 0.994 ± 0.007 with 20,000 particles. Theory gives `D / v` = 1.

Reading: Reif; Risken.

## Harmonic trap

```sh
uv run python -m cases.harmonic_trap
```

A spring force `-k x` pulls particles back at a rate `k / gamma` (the Ornstein-Uhlenbeck
process). From a start at `x0`, the mean position is `x0 exp(-k t / gamma)`, and the
variance is `(kT / k) (1 - exp(-2 k t / gamma))`.

Finite steps raise the settled variance by a factor `1 / (1 - k dt / (2 gamma))`, or
0.5% by default.

![Harmonic trap](../results/harmonic_trap.png)

**Result.** The settled variance is 0.494 ± 0.007 with 10,000 particles. Theory gives `kT / k` = 0.5.

Reading: Risken; Gardiner, *Stochastic Methods*.

## Double well

```sh
uv run python -m cases.double_well
```

Particles sit in one of two wells, at `x = -a` and `x = a`, separated by a barrier of
height `B` (in units of `kT`):

```
U(x) / kT = B [(x / a)^2 - 1]^2
```

Random kicks sometimes carry a particle over the barrier. The study measures the mean
time to first reach one well from the other, and compares it with two results:

- The exact time, valid for any barrier. The first integral runs over `y` from `-a` to
  `a`, and the second over `z` from minus infinity to `y`:

  ```
  T = (1/D) ∫ dy exp(U(y) / kT) ∫ dz exp(-U(z) / kT)
  ```

- Kramers' formula, valid for high barriers:

  ```
  T = pi a^2 exp(B) / (2 sqrt(2) B D)
  ```

Kramers' formula shows the main effect, that the time grows as `exp(B)`. For lower
barriers it is too short: by about 20% at 2 kT and 8% at 6 kT.

![Double well](../results/double_well.png)

The time step is set for each barrier as a fraction, `--resolution`, of the relaxation
time in a well. In a check with 10,000 particles, the default of 0.02 made the crossing
time about 3% too long at 1 kT. No error was detected at 2, 4 and 5 kT, with statistical
errors of 1%. Lower the value for more accuracy.

Reading: Risken; Hänggi, Talkner and Borkovec on reaction-rate theory.

## Barrier crossing with inertia

```sh
uv run python -m cases.kramers_turnover     # uses most CPU cores for about a minute
```

The same double well, for particles with a mass. Without inertia, more friction always slows crossing down. With inertia, crossing is fastest at medium friction:

- **High friction:** the particle creeps over the top and often turns back.
- **Low friction:** the kicks are weak too, so it rarely gains enough energy to reach the top.

![Barrier crossing with inertia](../results/kramers_turnover.png)

Crossing rate for a barrier of 5 kT, over that of transition-state theory, `omega exp(-B) / (2 pi)`. The friction rate `gamma / m` is given over the angular frequency `omega` in a well:

| Friction | Simulation | Numerical solution | Mel'nikov and Meshkov |
| --- | --- | --- | --- |
| 0.01 | 0.109 ± 0.002 | 0.109 | 0.139 |
| 0.03 | 0.277 ± 0.005 | 0.272 | 0.328 |
| 0.1 | 0.591 ± 0.009 | 0.593 | 0.655 |
| 0.3 | 0.747 ± 0.012 | 0.746 | 0.782 |
| 1 | 0.508 ± 0.008 | 0.490 | 0.518 |
| 3 | 0.212 ± 0.004 | 0.207 | 0.224 |
| 10 | 0.066 ± 0.001 | 0.064 | 0.070 |

The numerical solution comes from the equation for the density of positions and velocities, without random numbers. The simulation agrees with it within 2.4 standard errors. At high friction it also agrees
with the exact time of the [double-well study](#double-well), to about 1%.

The formula of Mel'nikov and Meshkov (1986) covers all frictions but assumes a high barrier. At 5 kT it is 5% to 27% too high, and at 12 kT 2% to 10%.

The time step must also be short against the damping. With `gamma dt / m = 1`, the rate was 10% too high. The study uses at most 0.3.

Reading: Kramers (1940); Mel'nikov and Meshkov (1986); Hänggi, Talkner and Borkovec (1990); Rondin and others (2017), an experiment. See the
[references](references.md#diffusion-and-barrier-crossing).

## Jarzynski equality

```sh
uv run python -m cases.jarzynski
```

Moving a trap with a particle in it costs work `W`, a different amount each time. The faster the pull, the more is wasted. Yet the average

```
<exp(-W / kT)> = exp(-dF / kT)
```

is exact at any speed (Jarzynski, 1997). `dF` is the free-energy difference, the work of an infinitely slow pull. Two pulls are tested:

- **Dragging** the trap sideways by 3, where `dF = 0`. The work is normally distributed, with a variance of `2 kT` times its mean.
- **Stiffening** the trap by a factor of 4, where `dF = kT ln(4) / 2 = 0.6931 kT`.

![Jarzynski equality](../results/jarzynski.png)

A million pulls for each duration, with energies in `kT` and durations in relaxation times `gamma / k`:

| Duration | Dragging: mean work | Theory | Estimate of `dF` (exact: 0) | Stiffening: mean work | Theory | Estimate of `dF` (exact: 0.6931) |
| --- | --- | --- | --- | --- | --- | --- |
| 0.1 | 8.714 ± 0.004 | 8.707 | 0.06 ± 0.17 | 1.367 ± 0.002 | 1.369 | 0.6927 ± 0.0007 |
| 1 | 6.622 ± 0.004 | 6.622 | 0.16 ± 0.07 | 0.9376 ± 0.0009 | 0.9360 | 0.6940 ± 0.0005 |
| 10 | 1.618 ± 0.002 | 1.620 | -0.010 ± 0.005 | 0.7263 ± 0.0003 | 0.7260 | 0.6934 ± 0.0002 |
| 30 | 0.578 ± 0.001 | 0.580 | -0.001 ± 0.002 | 0.7047 ± 0.0002 | 0.7046 | 0.6931 ± 0.0001 |

**Where it fails in practice.** The average depends on rare pulls that cost little work. If much work is wasted, even many pulls miss them, and the estimate is too high. Dragging within one relaxation time
wastes 6.6 kT, and 1000 pulls still give 0.62 ± 0.03 instead of 0. The errors listed for the fastest pulls can be too small for the same reason.

**Crooks' theorem** goes further: the chance of the work `W`, divided by the chance of `-W` when the trap is loosened again, is `exp((W - dF) / kT)`. The simulation agrees over the whole range tested, from 0 to 5 kT.

The equality has no error from finite steps here, because the particle moves by the exact solution between small jumps of the trap.

Reading: Jarzynski (1997, 2006); Crooks (1999); Mazonka and Jarzynski (1999) on the dragged trap; Gore, Ritort and Bustamante (2003) on errors; Liphardt and others (2002), an experiment. See the
[references](references.md#work-and-free-energy).

## Tilted washboard

```sh
uv run python -m cases.washboard     # uses most CPU cores for about a minute
```

Particles slide down a slope with bumps, `U(x) / kT = A cos(2 pi x / L) - f x`. `A` is half the height from bottom to top. Above the critical tilt `f = 2 pi A / L`, the
slope has no dips. Bumps always slow the drift down. But near the critical tilt they make particles spread *faster* than free diffusion.

![Tilted washboard](../results/washboard.png)

The effective diffusion constant over `D`, against the exact formula of Reimann and others (2001):

| `A` | Tilt / critical tilt | Simulation | Theory |
| --- | --- | --- | --- |
| 5 | 0.5 | 0.377 ± 0.006 | 0.369 |
| 5 | 1 | 2.63 ± 0.05 | 2.69 |
| 20 | 1 | 6.25 ± 0.12 | 6.38 |
| 20 | 2 | 1.47 ± 0.04 | 1.50 |
| 40 | 1 | 9.96 ± 0.20 | 9.98 |

**Why.** Near the critical tilt the slope has almost flat places. Some particles wait there until a random kick carries them on, while others slide ahead. For high bumps the gain at the critical tilt grows as `A^(2/3)`.

All 31 combinations of tilt and height agree with theory within 2.5 standard errors, for the drift and for the spreading.

Reading: Reimann and others (2001, 2002); Lee and Grier (2006), an experiment. See the [references](references.md#diffusion-and-barrier-crossing).

## Entropy and information

```sh
uv run python -m cases.entropy     # uses most CPU cores for about 40 seconds
```

Entropy measures how little is known about where a particle is: `S = -integral of p ln(p)`, for a density `p`. This is Shannon's formula from information theory. Here it is in natural units; dividing by `ln 2` gives bits.

![Entropy and information](../results/entropy.png)

**1. Spreading.** A free particle has `S = ln(4 pi e D t) / 2` along each axis, so each time it spreads twice as far, one bit of knowledge about its place is lost. In a closed box `S` stops growing at `ln(length)`, when the
density is even. All 26 values are within 0.003 of theory, and within 2.7 standard errors.

**2. A trap can lower a particle's entropy, but not the total.** A cloud that starts twice as wide as in equilibrium is pulled together. The particle's entropy falls by `ln 2 = 0.693`, or one bit. The heat it gives off
raises the entropy of the surroundings by 1.5, so the sum grows by 0.807.

**3. A single path can lose entropy.** For particles that drift down a [washboard](#tilted-washboard), the entropy `s` made along each path differs from path to path. Seifert (2005) showed that

```
P(s) / P(-s) = exp(s)     and     <exp(-s)> = 1
```

Paths that lose entropy exist, but become rare as time goes on. Times are in units of `L^2 / D`, with the period `L`:

| Time | Mean `s` | Theory: tilt x drift speed x time | `<exp(-s)>` (exact: 1) | Paths with `s < 0` |
| --- | --- | --- | --- | --- |
| 0.1 | 0.385 ± 0.002 | 0.380 | 0.995 ± 0.003 | 39.9% |
| 0.3 | 1.143 ± 0.004 | 1.141 | 0.995 ± 0.010 | 30.6% |
| 1 | 3.810 ± 0.007 | 3.804 | 0.90 ± 0.05 | 12.6% |

The last average depends on a few rare paths, as in the [Jarzynski equality](#jarzynski-equality), so its error is larger than listed.

**4. Erasing one bit costs at least `kT ln 2` of work** (Landauer, 1961). A particle in a double well stores a bit: left or right. The bit is erased by lowering the barrier, tilting the potential to the right, raising the barrier and
removing the tilt. The particle then sits on the right, wherever it started. Durations are in units of `a^2 / D`, with the wells at `-a` and `a`:

| Duration | Mean work / kT | Least possible | Ends on the right | `-ln <exp(-W)>`, paths ending on the right (exact: 0.693) |
| --- | --- | --- | --- | --- |
| 1 | 4.89 ± 0.01 | 2.44 | 96.2% | 0.71 ± 0.08 |
| 5 | 1.604 ± 0.005 | 1.04 | 99.5% | 0.695 ± 0.009 |
| 20 | 0.922 ± 0.003 | 0.78 | 99.9% | 0.692 ± 0.003 |
| 100 | 0.736 ± 0.001 | 0.71 | 99.8% | 0.695 ± 0.001 |

- **Haste costs extra.** The work above `ln 2` is about 4.5 divided by the duration. That is 2.6 times the least possible, `1.75 / duration`, for a cycle that brings every particle to equilibrium on the right (Aurell and others, 2012; Proesmans and others, 2020).
- **Fast cycles still give `ln 2` exactly**, from the average of `exp(-W)` over the paths that end on the right.
- **Very slow cycles forget again.** Some particles hop back over the barrier of 10 kT while the tilt is removed. With 14 kT, 99.9% or more end on the right at a duration of 100.

**Link to sorting.** An even mixture of two kinds holds one bit per particle: which kind is it? At 99% purity only 0.08 bits are left. So the [sorting studies](sorting.md) also lower an entropy.
[What sorting costs](sorting.md#what-sorting-costs) compares this with the work of the swimmers.

**How exact this is.** Half the step size and a new seed change the work by at most 0.013 kT. For the washboard, 4 million paths at a time of 0.2 give `<exp(-s)>` = 0.999 ± 0.002. The trap and the free paths have no error from finite steps.

Reading: Seifert (2005) on entropy along a path; Bérut and others (2012), an experiment that erased a bit; Toyabe and others (2010), an experiment that turned information into energy. See the [references](references.md#entropy-and-information).

---

[Home](../README.md) | Previous: [Walls and gates](walls-and-gates.md) | Next: [Active motion](active-motion.md)
