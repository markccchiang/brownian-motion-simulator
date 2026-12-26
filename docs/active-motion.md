[Home](../README.md) | Previous: [Forces and potentials](forces.md) | Next: [References](references.md)

# Active motion

Particles that swim as well as diffuse, such as bacteria or self-driven colloids.

## Self-propelled particles

```sh
uv run python -m cases.self_propelled
```

Each particle swims at a steady speed `v` in the direction it is heading. The heading
turns at random, with rotational diffusion constant `Dr`, and the particle also
diffuses as usual with `D`. This is the active Brownian particle model.

**Free motion.** In 2-D the mean squared displacement is

```
4 D t + (2 v^2 / Dr) [t - (1 - exp(-Dr t)) / Dr]
```

With strong swimming, the motion is diffusive at first, then ballistic, then diffusive
again with a larger constant `D' = D + v^2 / (2 Dr)`.

**Escape through the gate.** Swimmers start evenly spread over the right chamber of
the two-chamber box, with random headings. The study measures the mean time to first
pass the 0.4-wide gate. It compares this with the [gate-width](walls-and-gates.md#gate-width)
formula, using `D'` in place of `D`.

![Self-propelled particles](../results/self_propelled.png)

- Swimming always shortened the escape at the speeds tried, by up to 3.5 times.
- The effective-diffusion formula fails once the run length `v / Dr` is no longer small
  compared with the gate: it predicts escapes that are much too fast. With `Dr = 0.01`
  and `v = 0.08`, swimmers take about 27 times longer than it says.
- Turning slowly helps slow swimmers, but not fast ones. At `v = 0.02` the slower
  turners (`Dr = 0.01`) escape sooner, and at `v = 0.08` the faster turners do. The
  [next study](#best-turning-rate) follows this up.

The formula has no walls that hold swimmers back. In the simulation, a wall stops a
particle but does not turn it, so a swimmer pushes against the wall until its heading
drifts away. This is a modelling choice, and the next study shows that it matters.

The escape part uses steps of `sigma = 0.025`. In a check at four
settings, halving them shortened the escape time by up to 6%, with statistical errors of
about 2%, so expect these times to be a few percent too long.

The options `--speed`, `--turning`, `--steps` and `--dt` apply to the free-motion part.
The escape speeds and turning rates are constants at the top of
[`cases/self_propelled.py`](../cases/self_propelled.py).

Reading: Romanczuk and others on active Brownian particles; Bechinger and others on
active particles in complex environments.

## Best turning rate

```sh
uv run python -m cases.turning_rate     # uses most CPU cores for about a minute
```

Is there a turning rate that gives the fastest escape? This study scans `Dr` from 0.001
to 0.5 at four speeds, in the same box and gate, for two wall rules:

- **Push:** a wall stops a swimmer but does not turn it, as above.
- **Bounce:** a swimmer that hits a wall is turned to head away from it, at the mirrored
  angle.

![Best turning rate](../results/turning_rate.png)

**With push, there is a clear best rate.** It rises with speed, roughly as `v^0.6` over
this range:

| Speed `v` | Best `Dr` (68% range) | Run length `v / Dr` | Shortest escape time |
| --- | --- | --- | --- |
| 0.02 | 0.022 (0.021 to 0.023) | 0.9 | 1580 ± 18 |
| 0.04 | 0.031 (0.030 to 0.032) | 1.3 | 1045 ± 12 |
| 0.08 | 0.047 (0.047 to 0.048) | 1.7 | 588 ± 7 |
| 0.16 | 0.077 (0.075 to 0.079) | 2.1 | 333 ± 4 |

The ranges cover statistical error only. The best rate comes from a parabola fitted to
up to five points of the scan, so the choice of points adds some uncertainty.

**With bounce, there is no clear best rate.** The escape time levels off for slow turning
and only rises for fast turning. So the optimum depends on how walls treat swimmers, not
on swimming alone.

The [next study](#wall-sliding) looks at why.

The default step is `sigma = 0.05`. A repeat with `--sigma 0.025`, 4,000 particles and
another seed gave best rates within about 7% of these, and again no clear optimum for
bounce. The escape times themselves were typically 6% shorter, and up to 10%, so expect
the times above to be too long by about that much or slightly more.

## Wall sliding

```sh
uv run python -m cases.wall_sliding     # uses most CPU cores for under a minute
```

Why is there a best turning rate only when walls don't turn swimmers? This study follows
swimmers at `v = 0.08` in the right chamber. Besides push and bounce, it uses two mixed
rules, in which only some walls turn swimmers away. The dividing wall is the one with
the gate in it.

![Wall sliding](../results/wall_sliding.png)

Mean escape times:

| Turning rate | Push | Bounce | Push on dividing wall only | Bounce on dividing wall only |
| --- | --- | --- | --- | --- |
| 0.001 | 4216 ± 54 | 851 ± 10 | 146 ± 1 | not run |
| 0.02 | 659 ± 8 | 834 ± 9 | 197 ± 2 | 5762 ± 68 |
| 0.05 | 604 ± 7 | 826 ± 9 | 295 ± 3 | 1915 ± 22 |
| 0.5 | 1167 ± 13 | 1310 ± 15 | 1076 ± 12 | 1422 ± 16 |

**The dividing wall guides swimmers to the gate.** If swimmers can push along this wall
and the outer walls turn them back towards it, escape is 5 to 6 times faster than under
bounce for slow turners. Swimmers also arrive differently. Within 0.6 of the gate, 41%
of pushing swimmers come in along the dividing wall (within 0.1 of it) at a turning rate
of 0.05, against 8% under bounce and 12% without swimming.

**The outer walls trap swimmers.** Letting only the outer walls turn swimmers removes the
long escape times of slow turners completely. Letting only the dividing wall turn them
makes escape far slower, because swimmers go back to pushing against the outer walls.
Rates below 0.02 were not run for that rule because escapes took too long.

**So the best turning rate under push is a compromise.** Slow turning gives better guidance
along the dividing wall, but longer trapping at the outer walls. With bounce, neither
effect is present, and there is no best rate.

The left panel shows the mean stay at a wall with the gate closed. A stay starts within
0.1 of a wall and ends more than 0.3 from every wall. Stays get longer for slow turners
under push, as expected, but by less than `1 / Dr`. The mean counts every stay equally, so
many short stays may hide a few long ones; the study does not separate them.
For a single flat wall, Moen and others calculate a mean trapping time of about `1.04 / Dr`.
Their trapping ends as soon as the swimmer turns away from the wall, so it is not the same
measure as a stay here.

The same pattern appeared with `--sigma 0.025`, and at speeds of 0.04 and 0.16, using
2,000 particles. The results are for one chamber shape, with the gate in the middle of
a wall.

## Comparison with published work

A literature search in December 2026 found that most of these effects are already known.
Full details are in the [references](references.md#self-propelled-particles).

| Result here | Published work |
| --- | --- |
| Under push, one turning rate gives the fastest escape | Known for circular chambers: Debnath and others (2021), Angelani (2024). The formula fitted by Paoluzzi and others (2020) also implies it |
| The best rate depends on the wall rule, and disappears when walls don't hold swimmers | Known: Angelani (2024), for run-and-tumble swimmers on a line and in a circle |
| Slow turners are held up at walls | Known: Angelani explains the best rate as time in the bulk against time at the walls |
| Walls guide swimmers to an opening | Known: seen in experiments with algae by Souzy and others (2022), and in simulations of a maze by Khatami and others (2016) and of a wedge-shaped channel by Caprini and others (2019) |
| Turning swimmers only at the outer walls gives a much faster escape than either plain rule | Not found in this search |

Some differences are worth noting:

- **Best run length.** When inertia is negligible, Debnath and others estimate that escape is
  fastest when the persistence length equals the diameter of the chamber. The best `Dr` would
  then be proportional to `v`. Here it rises more slowly, roughly as `v^0.6`. The chamber shape and
  the strength of ordinary diffusion both differ, and the cause has not been tested.
- **Wall rules.** Angelani's rule without alignment is the same idea as push. In two
  dimensions the alternative there is to turn swimmers *along* the wall, not away from it
  as bounce does. The reversing wall was studied only on a line.
- **Different rules on different walls.** On Angelani's line, the exit is one end and only the
  other end has a wall rule. None of the papers read here gives a wall with an exit in it one
  rule and the other walls another.

Not finding the last result does not prove it is new. The search was limited to what is
openly available online, and it did not follow every paper that cites these. The maze paper
was read only in part.

---

[Home](../README.md) | Previous: [Forces and potentials](forces.md) | Next: [References](references.md)
