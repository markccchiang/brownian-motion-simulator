[Home](../README.md) | Previous: [Sorting](sorting.md) | Next: [References](references.md)

# Resetting

Searches that start over at random times. The wall rules are explained [here](active-motion.md#the-wall-rules).

## Stochastic resetting

```sh
uv run python -m cases.resetting     # uses most CPU cores for about half a minute
```

If a search takes too long, it can be faster to go back and start again. Here particles are put back at their start at random moments, at a rate `r`.

**On a line.** A particle that diffuses from `x0` to a target at 0 takes infinitely long on average. With resetting, the mean time is
`(exp(x0 sqrt(r / D)) - 1) / r` (Evans and Majumdar, 2011). It is shortest at `r = 2.54 D / x0^2`. For `x0 = 1` and `D = 0.005` the simulation gives 307.1 ± 3.5 at
that rate, and theory 308.8.

**In the box.** Swimmers start in the middle of the chamber and return there, with a new random heading. The exit is 0.4 wide. The effect of resetting can be predicted from
the escape times `t` without it, for any search: `T(r) = (1 - L) / (r L)`, where `L` is the mean of `exp(-r t)`. A little resetting helps if the standard deviation of
the times is larger than their mean.

![Stochastic resetting](../results/resetting.png)

`v` times the mean escape time. The fastest rate is the best of the six tried:

| Rule and run length | Without resetting | Standard deviation / mean | Fastest with resetting | Distance swum between resets |
| --- | --- | --- | --- | --- |
| Push, 100 | 418 ± 7 | 1.12 ± 0.02 | 56.3 ± 0.9 | 2 |
| Push, 25 | 138 ± 2 | 1.07 ± 0.02 | 52.4 ± 0.8 | 2 |
| Push, 4 | 53.4 ± 0.9 | 1.03 ± 0.02 | 44.4 ± 0.7 | 4 |
| Guided, 45° elsewhere, 100 | 8.1 ± 0.1 | 0.51 ± 0.01 | 8.3 ± 0.1 | 100, the fewest resets tried |

**Resetting frees swimmers stuck at a wall.** Swimmers with long runs that push gain most, up to a factor of 7. The simulation agrees with the prediction at all 24 points.

**It slows guided swimmers down.** Their escape times are too regular: few tries take much longer than the rest, so breaking them off only loses time.

**The guided rule stays far ahead.** Resetting undoes the harm of long runs, but hardly beats a well-chosen run length: push without it takes 47.1 ± 0.8 at a run length of 1.6.

For bounce and swimmers that line up, the ratio is 1 within the errors, so it is not clear whether resetting would help them.

**How exact this is.** With half the step and another seed, times in the box were up to 9% shorter for push and guided swimmers, and up to 14% for the other two rules. The pattern is the same.
Resetting is free here. In reality the way back takes time, which the [next study](#resetting-with-a-real-trip-back) includes.

## Resetting with a real trip back

```sh
uv run python -m cases.resetting_returns     # uses most CPU cores for about 40 seconds
```

In the study above, a particle that starts over is back at once. Here it goes straight back at a steady speed `u`, and then searches again. It cannot find the exit on the way.

**On a line,** the mean time has a formula (Pal, Kuśmierz and Reuveni, 2020), and the simulation agrees with it. For `x0 = 1` and `D = 0.005`:

| Speed of the way back | Best rate, times `x0^2 / D` | Shortest mean time (theory) |
| --- | --- | --- |
| No time needed | 2.54 | 309 |
| `4 D / x0` | 1.70 | 396 |
| `D / x0` | 0.99 | 614 |

So the slower the way back, the fewer resets are best.

**Without a target, the speed of the way back does not change where particles are found,** even when 61% of them are on their way back. This was known, and the simulation shows it.

**In the box,** the times can again be predicted from runs without resetting. The simulation agrees at all 40 points, within 2.2 standard errors.

![Resetting with a real trip back](../results/resetting_returns.png)

`v` times the mean escape time. The columns with resetting are predictions at the best of 40 rates:

| Rule and run length | Without resetting | Instant return | Return at speed `v` | Return at speed `v / 4` |
| --- | --- | --- | --- | --- |
| Push, 100 | 424 ± 4 | 56 ± 2 | 92 ± 3 | 183 ± 5 |
| Push, 25 | 137 ± 1 | 53 ± 1 | 84 ± 2 | 135 ± 2 |
| Push, 4 | 53.2 ± 0.4 | 45 ± 1 | no gain | no gain |
| Guided, 45° elsewhere, 100 | 8.0 | no gain | no gain | no gain |

- **Swimmers that are badly stuck still gain a lot.** With a run length of 100, resetting makes them 4.6 times faster if they swim back at their own speed, against 7.6 times if the return is instant. It helps as long as the way back is
  faster than roughly 1/20 to 1/30 of the swimming speed.
- **For the others, the trip costs most or all of the gain.** At a run length of 4 nothing is left if they swim back at their own speed.
- **Resetting no longer beats a good run length.** Push without resetting takes 47.1 ± 0.8 at a run length of 1.6. No push swimmers that swim back at their own speed came below 53.
- **The guided rule stays far ahead.** Its swimmers are hardly ever stuck, so going back only costs time.

**How exact this is.** With half the step and another seed, times in the box were up to 11% shorter, and the pattern is the same: push with a run length of 100 takes 83 ± 3 if swimmers return at speed `v`.
Two of the 40 points then missed the prediction by 3.1 and 3.2 standard errors, but both agreed when repeated with new seeds.
Real swimmers would also have to know the way back and be able to steer, which is assumed here.

## What resetting costs

```sh
uv run python -m cases.resetting_cost     # uses most CPU cores for about 20 seconds
```

Starting over is not free: something has to bring the particle back. This study counts the work, in units of `kT`.

![What resetting costs](../results/resetting_cost.png)

**On a line, a faster search costs more work.** A steady force drags the particle back to its start at `x0`, at a mean speed `u`. Each way back over a distance `d` takes `u d / D` of work. For a given amount of work there is a shortest search time (Pal and others, 2023):

| Work of all resets / kT | Shortest mean time, times `D / x0^2` | Longer than with free resets | Best rate, times `x0^2 / D` |
| --- | --- | --- | --- |
| 1 | 3.40 | 120% | 0.62 |
| 3 | 2.33 | 51% | 1.03 |
| 10 | 1.84 | 19% | 1.58 |
| 30 | 1.66 | 7% | 2.03 |
| 100 | 1.58 | 2% | 2.34 |

The table is theory. The simulation agrees with the formulas behind it at 16 combinations of rate and speed, within 2.7 standard errors. So 10 to 30 kT buy nearly all of the gain, and an instant return would take infinite work.

**A sudden trap wastes most of its work.** In experiments, a light trap pulls the particle back. If it is switched on suddenly, each reset costs `D / (r s^2)`, where `s` is the spread of the places from which the next try starts (Olsen and others, 2024). Resetting ten
times more exactly costs a hundred times more. A slow, clever trap would need far less. Here `s` is in units of `sqrt(D / r)`:

| Spread `s` | Sudden trap | Least possible (theory) | Least, if the time since the last reset is known |
| --- | --- | --- | --- |
| 0.05 | 395 ± 2 (theory 400) | 3.3 | 3.1 |
| 0.1 | 100.0 ± 0.6 (100) | 2.6 | 2.4 |
| 0.4 | 6.21 ± 0.04 (6.25) | 1.3 | 1.1 |

The least work follows from the [entropy](forces.md#entropy-and-information) that a reset removes. Knowing how long the particle was free is [information](forces.md#information-engine), and saves up to 0.2 kT. We simulated the best trap for this case: with `s = 0.1`, a reset costs 2.55 ± 0.01 kT if it takes
`10 / r`, 4.15 ± 0.04 within `1 / r` and 20.0 ± 0.3 within `0.1 / r`. All agree with theory.

**For swimmers, it depends on what is counted.** They swim back to the middle at their own speed `v`. A swimmer needs `v / D` = 16 kT per unit of length to push itself through the fluid, but a swimmer held by a wall moves nothing and does no such work. A real one keeps
its motor running. So there are two ways to count: only the work on the fluid, or full power all the time.

| Rule and run length | Resets per distance swum | `v` times the mean escape time | Work on the fluid / kT | At full power / kT |
| --- | --- | --- | --- | --- |
| Push, 100 | none | 416 ± 7 | 158 ± 2 | 6660 ± 120 |
| | 0.03 | 216 ± 4 | 487 ± 8 | 3460 ± 60 |
| | 0.5 | 91 ± 2 | 1137 ± 18 | 1460 ± 20 |
| Push, 25 | none | 139 ± 2 | 186 ± 3 | 2230 ± 40 |
| | 0.25 | 82 ± 1 | 793 ± 13 | 1310 ± 20 |
| Push, 4 | none | 54 ± 1 | 304 ± 5 | 860 ± 10 |
| Guided, 45° elsewhere, 100 | none | 7.9 ± 0.1 | 96 ± 1 | 127 ± 1 |

- **Counted as work on the fluid, resetting never pays.** For push with a run length of 100, escape becomes 4.6 times faster but takes 7 times more work. About half of it goes into the ways back, and the rest into swimming about in between.
- **At full power, resetting saves energy whenever it saves time,** here up to 4.6 times. Then the cost is simply `v / D` times the distance that would be swum in this time.
- **The guided rule is the cheapest either way,** and the fastest. Resetting only makes it dearer.

Which count is right depends on the swimmer. For *E. coli*, only about 2% of the power of its motors drives it forward (Chattopadhyay and others, 2006), so full power is closer to what it burns, and the numbers would be about 50 times larger.

**How exact this is.** With half the step and another seed, times and work in the box changed by at most 4% in the six settings tested. Half or twice the number of small jumps of the trap changes nothing beyond the errors. Swimmers are assumed to find
the way back in a straight line, and steering is not counted.

A short search found no other study of this cost for swimmers that leave a chamber. The results for the line and the sudden trap are known.

---

[Home](../README.md) | Previous: [Sorting](sorting.md) | Next: [References](references.md)
