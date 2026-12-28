[Home](../README.md) | Previous: [Walls and gates](walls-and-gates.md) | Next: [Active motion](active-motion.md)

# Forces and potentials

Particles that feel a steady force or sit in a potential. Inertia is ignored, except in
[barrier crossing](#barrier-crossing-with-inertia) and a part of [the price of precision](#the-price-of-precision).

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
| 0.1 | 0.384 ± 0.002 | 0.380 | 0.995 ± 0.003 | 39.9% |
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

## Information engine

```sh
uv run python -m cases.information_engine     # uses most CPU cores for about 25 seconds
```

[Erasing a bit](#entropy-and-information) costs work. Here is the other side: knowing where a particle is can *pay* for work. Without that knowledge, no engine can gain work from surroundings at a single temperature.
Sagawa and Ueda (2008, 2010) showed how much a measurement is worth at most:

```
work gained  <=  kT x information          <exp(-W/kT - I)> = 1
```

`W` is the work done on a particle and `I` the information from its measurement, in natural units. The equality is [Jarzynski's](#jarzynski-equality), extended by `I`. It holds if the potential ends as it began, as it does here, apart from its place.

![Information engine](../results/information_engine.png)

**1. An engine in a trap.** A particle sits in a harmonic trap. Its position is measured, with some error. Then the trap jumps to where the particle most likely is, becomes stiffer, and slowly loosens again. The particle pushes outwards as it
spreads, and that gives work. Abreu and Seifert (2011) found the best way to do this. Errors are in units of the spread in the trap, and durations in relaxation times:

| Measurement error | Information | Gained by only moving the trap | Gained within 1 | Gained within 100 |
| --- | --- | --- | --- | --- |
| 0.2 | 1.629 | 0.479 ± 0.002 | 1.286 ± 0.004 | 1.624 ± 0.003 |
| 0.5 | 0.805 | 0.400 ± 0.002 | 0.647 ± 0.003 | 0.805 ± 0.003 |
| 1 | 0.347 | 0.248 ± 0.002 | 0.303 ± 0.002 | 0.345 ± 0.002 |
| 3 | 0.053 | 0.051 ± 0.001 | 0.051 ± 0.001 | 0.053 ± 0.001 |

- **Slow feedback turns almost all of the information into work.** All 49 values are within 0.010 kT of theory, and within 2.5 standard errors.
- **Only moving the trap gains at most 0.5 kT**, however good the measurement is.

**2. Haste wastes information.** To run again at once, the engine must end each cycle in equilibrium. With an error of 0.5, such a cycle gains nothing if it is shorter than 0.38 relaxation times. It gives the most power, 0.53 kT per relaxation time,
with cycles of 0.76. Then exactly half of the information becomes work, and this holds for any error. It follows in one line from the results of Abreu and Seifert, who only estimated the power. We have not searched for it elsewhere.

**3. Jarzynski's equality needs the information.** For slow feedback the average of `exp(-W/kT - I)` is 1 within 0.2% at every error. Without `I` it is far from 1, for example 1 + 1/error² if the trap is only moved. For small errors and fast feedback,
simulated averages come out too low, such as 0.55 instead of 1. That is no failure of the theory: a few very rare particles make up the rest. If the trap is only moved, the listed errors mean little for errors up to 1 with `I`, and up to 2 without.

**4. An engine that knows one bit.** Now the question is only whether a particle in a double well is on the left or on the right, and some answers are wrong. The erasing cycle is run backwards, with a smaller tilt if answers are less reliable. Durations are in units of `a^2 / D`:

| Wrong answers | Information | Gained within 5 | Gained within 50 |
| --- | --- | --- | --- |
| 0.1% | 0.685 | -0.28 ± 0.01 | 0.571 ± 0.004 |
| 5% | 0.495 | -0.53 ± 0.01 | 0.358 ± 0.005 |
| 20% | 0.193 | -0.76 ± 0.01 | 0.082 ± 0.004 |
| 40% | 0.020 | -0.87 ± 0.01 | -0.075 ± 0.003 |

A slow engine with good answers gains most of what a bit is worth, `ln 2 = 0.693`. A fast one, or one with poor answers, costs work. This cycle is not the best possible.

**Why this does not break the second law.** The answer has to be stored, and the memory cleared before the next cycle. In our own numbers, erasing a bit within 50 costs 0.788 kT and using it within 50 gains at most 0.571. Together they lose 0.22 kT per cycle.
Even at best, a sure answer gains `ln 2`, and erasing it costs `ln 2` in a memory with two equal wells like ours. Other memories can be cheaper to erase, but then writing the answer costs more: together, measuring and erasing cost at least
`kT` times the information (Sagawa and Ueda, 2009). So Maxwell's demon, who gains work by looking at molecules, cannot beat the second law.

**How exact this is.** The trap changes in 500 small jumps, which lowers the gain by up to about 0.005 kT. Half the time step in the double well, with the same and another seed, changes the gain by less than 2 standard errors. The cost of measuring is not simulated.

Reading: Toyabe and others (2010) and Paneru and others (2018), experiments with small particles. See the [references](references.md#entropy-and-information).

## The price of precision

```sh
uv run python -m cases.precision     # uses most CPU cores for a little over a minute
```

A particle that slides down a slope covers about the same distance in every hour, but not exactly. How much energy does it take to make such a motion regular? Without inertia there is a limit, the thermodynamic uncertainty relation of Barato and
Seifert (2015). For a steady motion with a relative error `e` of the distance covered:

```
energy spent  >=  2 kT / e^2
```

An error of 1% costs at least 20,000 kT, however slowly one goes. The *cost* below is the energy spent over this least value, so 1 is the best possible. The slope is the [tilted washboard](#tilted-washboard), and the energy spent is the tilt times the distance.

![The price of precision](../results/precision.png)

**1. A smooth slope is as good as possible, and bumps are expensive.** Without bumps the cost is 1 at any tilt. With bumps it follows from the speed and the spreading, for which exact formulas are known. After a long time:

| Bumps | Tilt / critical tilt | Simulation | Theory |
| --- | --- | --- | --- |
| 1 kT | 1 | 1.45 ± 0.03 | 1.47 |
| 2 kT | 0.15 | 1.27 ± 0.02 | 1.23 |
| 2 kT | 0.75 | 2.68 ± 0.05 | 2.71 |
| 2 kT | 3 | 1.24 ± 0.02 | 1.24 |
| 5 kT | 0.75 | 8.28 ± 0.14 | 8.26 |
| 5 kT | 2 | 1.69 ± 0.03 | 1.69 |

- **The cost is highest at medium tilts,** at 1.1, 0.75 and 0.67 times the critical tilt for bumps of 1, 2 and 5 kT. It comes back to 1 for weak and for steep tilts. Hyeon and Hwang (2017) showed this.
- **High bumps leave only rare hops.** If each hop releases an energy `E`, the cost is `(E / 2kT) / tanh(E / 2kT)`. So big hops are wasteful: many small ones give more precision for the same energy.

**2. The limit also holds for short times,** as Horowitz and Gingrich (2017) proved. At first the cost is the speed without bumps over the speed with them, here 3.9 and 1.6. It settles at 1.76 and 2.54.

**3. With inertia, short trips are cheaper than the limit.** A heavy particle keeps its speed for a while, so at first it moves regularly for free. Without bumps the cost after a time `t` is

```
1 - (1 - exp(-g t)) / (g t)
```

with the friction rate `g`. That is only 0.015 at the shortest time tried. It is known that inertia breaks the limit at short times, and that some two-part devices, like a pendulum clock, break it for all times (Pietzonka, 2022).

**4. Can bumps make it cheaper still?** Fischer and others (2020) conjectured that in one dimension nothing beats a free particle with the same friction, and found no exception among 500 random slopes. We repeated this with 48 combinations of bumps of 0.5 to 4 kT, tilts of 0.1 to 2 times the critical one
and frictions of 3 to 30 `D / L^2`, each at 15 times. **No clear exception was found.** The lowest of the 720 values was 2.5 standard errors below the free particle, and with 32 times as many particles that case came out level with it or up to 1% above. Steep slopes with little friction come very close to the
free particle, because fast particles hardly notice the bumps.

After a long time, inertia can also make precision dearer. For bumps of 2 kT at the critical tilt the cost is 2.54 without inertia, 4.30 ± 0.03 at a friction of 50, and 1.60 ± 0.01 at 10.

**How exact this is.** Without inertia, long-time values agree with theory within 2.9 standard errors. The largest difference, at a tilt of 0.3 with bumps of 2 kT, was chance: 16 more runs gave 1.764 ± 0.005, against 1.763. Half the time step and another seed
changed the values by up to 3.5 standard errors. That largest change, for a free particle with inertia, was chance too: 8 more runs agree with the formula. The scan of 48 combinations and the repeats are not part of the script.

Reading: Barato and Seifert (2015); Gingrich and others (2016), a proof; Hyeon and Hwang (2017) on the washboard. See the [references](references.md#entropy-and-information).

## Seeing irreversibility

```sh
uv run python -m cases.gyrator     # uses most CPU cores for about a minute
```

A film of a particle in a trap looks the same forwards and backwards. That changes if the particle feels two temperatures, say a hotter one along `y` than along `x`. If the trap is also longer in one direction and lies at an angle to these axes, the particle circles for ever, on average in one direction. This is the
*Brownian gyrator* of Filliger and Reimann (2007). It has been built with a small bead (Argun and others, 2017) and with an electric circuit (Chiang and others, 2017). But the circling hides behind random motion. How long does one have to watch to see it?

The trap has a stiffness of 4 along its soft axis and 16 along its stiff one, in units of `kT` per length squared with the temperature along `x`. We measure the area that the line from the centre to the particle sweeps out, positive if counterclockwise.

![Seeing irreversibility](../results/gyrator.png)

For the trap at 45 degrees, area and heat per time of 1000:

| Temperature along y / along x | Area, simulation | Theory | Heat from hot to cold, simulation | Theory | Entropy produced |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.004 ± 0.004 | 0 | -0.02 ± 0.03 | 0 | 0 |
| 2 | -1.492 ± 0.006 | -1.5 | 8.94 ± 0.04 | 9 | 4.5 k |
| 4 | -4.494 ± 0.010 | -4.5 | 26.97 ± 0.06 | 27 | 20 k |
| 16 | -22.46 ± 0.03 | -22.5 | 134.8 ± 0.2 | 135 | 127 k |

- **The particle circles, and carries heat from hot to cold.** On average, the heat is the area times a constant of the trap. With equal temperatures, or if the axes of the trap are along `x` and `y`, there is no circling.
- **One coordinate alone shows nothing.** Films of only `x` or only `y` look the same forwards and backwards. One has to see both.
- **Going backwards is possible, but rarer.** A particle can also lose entropy for a while. An entropy of `s` is produced `exp(s)` times more often than lost, in units of `k`. After a time of 50 this holds for all values tried. The area swept out also has the wrong sign less and less often: for 26% of the particles after a time of 50, 9% after 200 and 0.1% after 1000.

**How long to watch.** The swept area is clear once its mean is several standard deviations from 0. For `n` of them, theory gives the time

```
2 n^2 (1 / s + 1 / R)
```

with the entropy `s` produced per unit of time and the sum `R` of the two rates at which the trap pulls the particle back along its axes. For two standard deviations:

| Temperature along y / along x | Time to see it | Entropy produced by then |
| --- | --- | --- |
| 1.5 | 5400 | 8.1 k |
| 2 | 1860 | 8.4 k |
| 4 | 475 | 9.6 k |
| 16 | 143 | 18 k |

- **Seeing the arrow of time costs entropy,** at least `2 n^2 k`, which is 8 k for two standard deviations. This is the limit of [the price of precision](#the-price-of-precision). A gyrator that is almost in equilibrium just reaches it, but takes very long.
- **More heat does not help without end.** However hot one side is, it takes at least a time of `2 n^2 / R`, here 80. The trap has to forget where the particle was before a new round counts.
- **A slow camera misses the circling.** With a frame every 0.8, the film shows 96% of the area, but with one every 12.5 only 55%, and with one every 25 only 31%.

**How exact this is.** Most values agree with theory within 3 standard errors. The largest, 3.7 for the heat at an angle of 22.5 degrees, was chance: 24 more runs gave 0.9999 ± 0.0012 times the area of the theory, and the heat goes with the area. With the time steps used, the area is 0.2% too small. The variance agrees within 3 standard errors, and in larger repeats within 1%, once coarser steps are allowed for.

**What is new.** The mean circling is a published formula. Du Buisson and others (2023) showed how to get the spread of the area for all such linear systems, and suggested it as a test of irreversibility. The simple form of the waiting time above was derived here. We did not find it in a short search, but it follows from known methods.

---

[Home](../README.md) | Previous: [Walls and gates](walls-and-gates.md) | Next: [Active motion](active-motion.md)
