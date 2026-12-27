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

---

[Home](../README.md) | Previous: [Sorting](sorting.md) | Next: [References](references.md)
