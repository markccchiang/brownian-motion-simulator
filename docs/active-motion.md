[Home](../README.md) | Previous: [Forces and potentials](forces.md) | Next: [Crowds](crowds.md)

# Active motion

Particles that swim as well as diffuse, such as bacteria or self-driven colloids, and how they find the way out of a chamber. For the
main result in short, see the [research summary](guided-escape-summary.md). More studies of swimmers are on the pages
[Crowds](crowds.md), [Sorting](sorting.md) and [Resetting](resetting.md).

## The wall rules

What a wall does to a swimmer that hits it matters more than almost anything else. These names are used on all pages about swimmers. The exit wall is the one with the exit in it:

| Rule | Exit wall | Other walls |
| --- | --- | --- |
| **Push** | Stops the swimmer but leaves its heading, so it can slide along | The same |
| **Bounce** | Turns it away at the mirrored angle | The same |
| **Lines up** | Turns it parallel to the wall | The same |
| **Guided, bounce elsewhere** | Push | Bounce |
| **Guided, 45° elsewhere** | Push | Turn it away at 45° to the wall |

The two guided rules give different gains: 3.8 and 5.6 times faster than the best single rule in the [standard box](#checks-on-the-guided-rule), or 3.5 and 5.4 times [without the step size error](#without-the-step-size-error). Turning swimmers away at 45° is better for those that swim almost straight, and bounce is a little better for those that
[circle strongly](#circling-swimmers). The first studies only use bounce elsewhere, and call it "push on dividing wall only" or just "guided".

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

The [next study](#wall-sliding) looks at why, and [another](#best-run-length) explains the
`v^0.6`.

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
a wall. The [next study](#guided-escape-and-gate-width) varies the gate width.

## Guided escape and gate width

```sh
uv run python -m cases.guided_escape     # uses most CPU cores for over a minute
```

The [wall sliding](#wall-sliding) study found a much faster escape when swimmers push along
the dividing wall but are turned back by the outer walls. Here that is called the guided
rule. This study repeats the comparison for gates from 0.1 to 1.6 wide, at `v = 0.08`.

![Guided escape and gate width](../results/guided_escape.png)

**The guided rule was fastest at every gate width and turning rate tried.** Mean escape
times for slow turners (`Dr = 0.005`):

| Gate width | Push | Bounce | Guided | Guided against bounce |
| --- | --- | --- | --- | --- |
| 0.1 | 1555 ± 33 | 2274 ± 46 | 209 ± 4 | 10.9 times faster |
| 0.2 | 1385 ± 29 | 1348 ± 28 | 172 ± 3 | 7.8 |
| 0.4 | 1252 ± 27 | 832 ± 17 | 153 ± 2 | 5.4 |
| 0.8 | 1102 ± 24 | 434 ± 9 | 126 ± 2 | 3.4 |
| 1.6 | 907 ± 20 | 211 ± 4 | 101 ± 2 | 2.1 |

**Guided escape hardly depends on the gate.** A gate 16 times narrower makes slow turners
only about twice as slow under the guided rule, but 11 times slower under bounce. A
likely reason is that guided swimmers sweep along the dividing wall and so pass the gate
whatever its width, while bouncing swimmers have to hit it by chance.

The chance of hitting the gate can be estimated. Swimmers spread evenly in place and heading
over a chamber of area `A`, without diffusion, take

```
pi A / (v w)
```

on average to reach a gate of width `w`. Adding this rate to that of
[ordinary diffusion](walls-and-gates.md#gate-width) gives the dotted line. It is a rough
estimate, not an exact result. For slow turners (`Dr = 0.005`) it is within 11% for gates of 0.2 and wider, and 18% too
short at 0.1, partly because of the step size. It needs runs that are long next to the chamber: at `Dr = 0.2`, where a run is
0.4 long, it is 20 to 39% too short.

**Against push, the gain depends on the turning rate instead.** Compared with the faster
of the two plain rules, narrowing the gate increases the gain only for slow turners. At
`Dr = 0.05` it stays near 2 times for gates up to 0.8, and at `Dr = 0.2` near 1.2 to 1.3
times, because push also guides swimmers along the dividing wall.

If each rule may use its own best turning rate of the four tried, the guided rule is 4.2
times faster than the best plain rule at a width of 0.1, and 2.1 times at 1.6.

Gates of 0.1 and 0.2 use steps of `sigma = 0.025`, and wider ones 0.05. In a check with
1,000 particles at widths of 0.1, 0.4 and 1.6, halving the steps changed escape times by up
to about 11%, and the gain over bounce by up to 10%, or about two standard errors. At speeds of
0.04 and 0.16 the pattern was the same, with a larger gain for faster swimmers: at a width
of 0.1, slow turners escaped 6 and 17 times faster than under bounce. The
[next study](#chamber-size-and-shape) varies the chamber. A [later study](#checks-on-the-guided-rule) moves the gate.

## Chamber size and shape

```sh
uv run python -m cases.chamber_size     # uses most CPU cores for about half a minute
```

This study changes one side of the right chamber at a time, with the gate kept at 0.4 and
`v = 0.08`: first the length of the dividing wall (2 to 16), then the depth of the chamber
(1.5 to 12).

![Chamber size and shape](../results/chamber_size.png)

**The guided rule was fastest in every chamber tried.** For slow turners (`Dr = 0.005`) its
lead over bounce grows with the chamber, from about 4 times in the smallest to 6.5 times
with the longest wall and 8 times in the deepest chamber.

How fast the escape time grows, as a power of the size between the smallest and largest:

| | Longer dividing wall | Deeper chamber |
| --- | --- | --- |
| Push, `Dr = 0.005` | 0.58 | 0.15 |
| Bounce, `Dr = 0.005` | 1.05 | 1.05 |
| Guided, `Dr = 0.005` | 0.83 | 0.69 |
| Guided, `Dr = 0.05` | 1.02 | 1.05 |

The errors are about 0.01.

- **Bounce follows the area,** whichever side grows, close to the
  [estimate](#guided-escape-and-gate-width) (within 13%).
- **Guided escape by slow turners grows more slowly than the area.** It does take longer
  along a longer wall, as it should if swimmers sweep along it. But depth matters nearly as
  much, so sweeping along the wall is not the whole story. Swimmers must also reach that
  wall, probably several times, but this was not measured.
- **With faster turning, the guided time also follows the area.** At `Dr = 0.05` a run is
  1.6 long, shorter than most of these chambers.
- **Under push, depth hardly matters to slow turners,** which spend most of their time held
  at the walls.

Repeats with `--sigma 0.025` and 600 particles, and at a speed of 0.16 with 800, gave the
same pattern. Halving the step made the escape times up to about 14% shorter. At the higher speed, guided
escape by slow turners grows more slowly still with wall length, with a power of 0.68.

## Best run length

```sh
uv run python -m cases.run_length     # uses most CPU cores for under a minute
```

[Above](#best-turning-rate), the best turning rate under push rises roughly as `v^0.6`.
Without ordinary diffusion it would have to be proportional to `v`: speed, turning rate
and the lengths of the chamber are then the only quantities, so the best run length
`v / Dr` can depend only on the chamber. This study raises the speed to 1.28, where
swimming outweighs diffusion, to see whether the best run length levels off.

![Best run length](../results/run_length.png)

| Speed | Best `Dr` (68% range) | Best run length |
| --- | --- | --- |
| 0.02 | 0.019 (0.018 to 0.021) | 1.0 |
| 0.04 | 0.028 (0.027 to 0.029) | 1.4 |
| 0.08 | 0.044 (0.043 to 0.045) | 1.8 |
| 0.16 | 0.079 (0.075 to 0.084) | 2.0 |
| 0.32 | 0.143 (0.138 to 0.147) | 2.2 |
| 0.64 | 0.252 (0.242 to 0.262) | 2.5 |
| 1.28 | 0.526 (0.508 to 0.542) | 2.4 |

**It does level off, at about 2.4,** a little less than the chamber's depth of 3. So the
`v^0.6` is not a law of its own. It comes from ordinary diffusion, which matters more for
slow swimmers and shortens their best run. In the left panel, the curves for the fastest
swimmers fall on top of each other, as they should when diffusion no longer matters.

Raising the speed is the same as enlarging the chamber and gate together: doubling every
length gives the same motion as doubling the speed, with times 4 times longer. The tests check
this.

Fast swimmers use smaller steps, so that none swims more than 0.04 in a step. A repeat with
half the step (`--sigma 0.025 --move 0.01`), 2,500 particles and another seed also levels
off, at 2.2 to 2.6. The minimum is shallow, so single values shift by up to about 17%
between the two runs.

## Circular chamber

```sh
uv run python -m cases.circular_chamber     # uses most CPU cores for under a minute
```

Most published work on swimmers escaping uses a circular chamber. This study repeats
that case, to check the simulation against other people's results, and then tries the
guided rule in it. Lengths are in units of the radius and the speed is 1, so only the
persistence length `v / Dr` matters. The opening is 0.05 radians wide, swimmers start at
the centre, and ordinary diffusion is weak (`D = 0.0001`), as in Debnath and others (2021).

![Circular chamber](../results/circular_chamber.png)

### Against published results

**The best persistence length agrees.** Under push, escape is fastest at 1.88 (68% range 1.83
to 1.93). Debnath and others estimate the diameter, 2. With an opening of 0.2 it is 1.66 (1.57
to 1.72), so here it does depend somewhat on the opening, while they find that it doesn't.

**Slow turners come close to their formula, and closer with a correction.** A slow turner
slides to where its heading points and stays there until that turns to the opening. The
published time for this, about `pi^2 / (3 Dr)`, assumes that the swimmer follows its heading at
once. In fact it lags behind, like a particle with inertia. Such particles overshoot an
absorbing point by a known average distance, the Milne length, here `1.46 sqrt(Dr)`. The
general formula with this length was published by Hagan and others (1989), for particles driven by
noise with a short memory. Only its use for swimmers in a circle was worked out here:

| Persistence length | Simulation | Published formula | With lag |
| --- | --- | --- | --- |
| 100 | 365.7 ± 9.1 | 322.2 | 368.4 |
| 30 | 121.8 ± 3.0 | 97.4 | 123.1 |
| 10 | 47.9 ± 1.2 | 33.1 | 48.5 |
| 4 | 26.5 ± 0.6 | 13.8 | 23.9 |

**Bounce matches the simple estimate** `pi A / (v w)` from
[above](#guided-escape-and-gate-width), 197, to within about 6% for persistence lengths of
0.5 and longer.

**One published formula appears to have a slip.** For fast turners, Debnath and others use the
time to diffuse out of a disk, with `ln(4 pi / opening)` in it. It should be
`ln(4 / opening)`. Their source, Singer and others (2006), derives the formula for an
opening of angle `2 ε`, but its abstract describes `ε` as the opening's share of the whole wall.
Simulations support the shorter time:

| Check | Simulation | `ln(4 / opening)` | `ln(4 pi / opening)` |
| --- | --- | --- | --- |
| Diffusion only, opening 0.4, `D = 1`, even start | 2.44 ± 0.06 | 2.43 | 3.57 |
| Swimmers, opening 1, persistence length 0.05 | 72.8 ± 1.7 | 65.6 | 103.9 |

For swimmers it is only a limit, reached when the persistence length is far smaller than the
opening. The scan in the figure does not go that far.

### A guiding arc

A circle has no separate dividing wall. Instead, swimmers here push along an arc centred
on the opening, and bounce off the rest of the wall.

**A guiding arc also speeds up escape in a circle, and there is a best size for it.**

| Persistence length | Bounce | Push | Best arc tried | Gain over the faster plain rule |
| --- | --- | --- | --- | --- |
| 2 | 194.3 ± 4.3 | 21.3 ± 0.5 | 12.4 ± 0.2 at 172° | 1.7 times |
| 10 | 197.5 ± 4.4 | 47.9 ± 1.2 | 13.5 ± 0.3 at 115° | 3.5 times |
| 100 | 208.8 ± 4.6 | 365.7 ± 9.1 | 26.6 ± 0.5 at 57° | 7.9 times |

- A small arc catches few swimmers. A large one holds slow turners in place, because on a
  curved wall they stop where their heading points straight at it. On a flat wall there is no
  such point, except for swimmers heading exactly at the wall.
- So the slower the turning, the smaller the best arc.
- If every rule may use its best persistence length, the gain is only 1.7 times.
- Push and bounce are not the only plain rules. Swimmers that
  [line up with the wall](#walls-between-push-and-bounce) can escape faster than with any of
  these arcs.

The best arcs are the best of eleven tried, and the minima are shallow. Repeats with half
the time step and another seed, and with an opening of 0.2, gave the same pattern. With the
wider opening the gains are smaller: 1.6, 3.9 and 2.6 times.

## Walls between push and bounce

```sh
uv run python -m cases.wall_angles     # uses most CPU cores for about a minute and a half
```

Real swimmers neither push nor bounce exactly. Many bacteria line up with a wall, and in the
experiments of Souzy and others (2022) algae left walls at a typical angle, roughly 30 to
50 degrees from the wall. Here a swimmer that hits a wall leaves it at a set angle: 0 degrees
lines it up with the wall, and 90 sends it straight off. The exit wall and the other walls
can have different rules.

![Walls between push and bounce](../results/wall_angles.png)

**In the box, only pushing on the exit wall gives the large gain.** For slow turners
(`Dr = 0.005`), swimmers that push on the exit wall escape in 128 to 218, whatever the
other walls do, as long as swimmers don't push on them too. The best single rule for all walls,
lining up, takes 592 ± 22, so mixing rules is 4.6 times faster. At `Dr = 0.05` the gain is 2.1
times.

**Leaving the exit wall soon undoes most of the gain.** With bounce elsewhere, the time is 151 if
swimmers push on the exit wall, 381 if they line up with it, 551 if they leave at 10 degrees and
840 at 30 degrees. That last one is no better than bounce everywhere (867). Swimmers that line up
with a flat wall soon drift off it, or slide past the exit.

**In the circle, one rule for the whole wall can beat the guiding arc.** Slow turners that line up
with a curved wall keep running into it, so they follow it round to the exit. At a persistence
length of 100 they escape in 7.3 ± 0.2, against 28.0 ± 0.8 for an arc of 57 degrees and 12.4 for the
best arc at any length in the [circular chamber](#circular-chamber) study. Without diffusion, the
limit for slow turners is 4.09 (Angelani, 2024), and a simulation gives 4.12 ± 0.05.

Halving the step in the box made times up to 18% shorter without changing the order of the
main cases. For speeds of 0.32 and 1.28 in the box, the best mixed rule was still more than 5
times faster than the best single rule, when each used its best of four run lengths.
Leaving angles here are fixed, while real ones vary. The [next study](#checks-on-the-guided-rule)
gives swimmers a size.

## Checks on the guided rule

```sh
uv run python -m cases.guided_checks     # uses most CPU cores for up to three minutes
```

Does the gain in the box survive when the model changes? Each row of the figure changes one
thing. Every rule is run at several run lengths (speed over turning rate) and shown at its best,
so the comparison is fair.

![Checks on the guided rule](../results/guided_checks.png)

The gain compares a guided rule with the best of push, bounce and lining up. The two values
are for other walls that bounce swimmers, and for ones they leave at 45 degrees:

| Case | Gain |
| --- | --- |
| Standard: points, exit 0.4 wide in the middle | 3.8 and 5.6 times |
| Disks of radius 0.05 | 4.3 and 6.9 |
| Disks of radius 0.1 | 4.1 and 6.4 |
| Disks of radius 0.15 | 4.5 and 6.8 |
| Exit off centre, by half the way to the corner | 2.8 and 4.0 |
| Exit in a corner | about 1.2 and 2.0 (see below) |
| Swimming 8 times faster | 4.3 and 6.8 |
| Tumbling (sudden random turns) instead of gradual turning | 4.0 and 6.7 |

**The guided rules were fastest in every case, but the exit's position matters.**

- **Size does not remove the gain.** Disks leave once their centre passes the exit wall, and
  bump into the edges of the exit. Even when they fill three quarters of the opening, guided
  escape takes only about 40% longer than for points, while bounce takes 3 times as long.
- **An exit in a corner shrinks the gain most.** Swimmers that line up with the walls are led
  into the corner, and escape twice as fast as through an exit in the middle. The
  [circle](#walls-between-push-and-bounce) is similar: its curved wall also turns lined-up
  swimmers towards the exit.
- **The way of turning makes little difference.**

With steps continued to 0, the gains are 3.5 and 5.4 for the standard box and about 2.2 and 3.3 off centre, see [below](#without-the-step-size-error).

Statistical errors are 3 to 7% per time, or up to about 10% in a gain. Halving the steps for
four of the cases changed the gains by no more than about 17%: 3.7 and 5.7 for the standard case, 3.4 and
6.7 for a radius of 0.1, 2.5 and 3.7 off centre, and 1.4 and 2.1 in the corner. The guided rules often did
best at the longest runs tried, so their gains may be slightly underestimated.

The corner values come from a larger run than the figure, which has 300 swimmers per point and
gives 1.5 and 2.2. With 2,000 swimmers (`-n 2000 --seed 101`) the gains are 1.25 ± 0.04 and
1.97 ± 0.05. With 1,000 swimmers and half the step they are 1.16 ± 0.05 and 1.94 ± 0.06.

## Without the step size error

```sh
uv run python -m cases.zero_step     # uses most CPU cores for about two and a half minutes
```

The simulation moves particles in small jumps, and notices an exit only at the end of a jump. So most escape times on these pages are too long. How long would they be with infinitely small steps? Each case is run at four step sizes, from 0.05 down to 0.0175, and a straight
line through the results is continued to 0.

![Escape times without the step size error](../results/zero_step.png)

*The open markers at 0 are the results. The errors at 0 in the three plots for swimmers are those of the values that all times are divided by.*

**The method works where the answer is known.** For particles that only diffuse, the line meets [theory](walls-and-gates.md#gate-width) within 0.5 standard errors:

| Exit width | Step 0.05 | Continued to 0 | Theory |
| --- | --- | --- | --- |
| 0.2 | 3101 ± 29 | 2525 ± 41 | 2544 |
| 0.4 | 2293 ± 21 | 2007 ± 31 | 2017 |
| 0.8 | 1627 ± 16 | 1501 ± 23 | 1497 |
| 4, fully open | 622 ± 7 | 597 ± 10 | 600 |

A formula with an extra logarithm, which one might expect from the edges of the exit, misses theory by 5.1 and 2.6 standard errors at the two narrowest exits.

**Swimmers.** `v` times the mean escape time, for each rule at the run length that was fastest in the [checks above](#checks-on-the-guided-rule). The exceptions are lining up with an exit in the corner or off centre, and the 45° rule off centre, where longer runs do better at small steps:

| Rule, run length | Step 0.05 | Continued to 0 | Too long at 0.05 by |
| --- | --- | --- | --- |
| *Exit in the middle* | | | |
| Push, 1.6 | 47.6 ± 0.4 | 42.9 ± 0.7 | 11% |
| Bounce, 10 | 66.7 ± 0.6 | 57.9 ± 0.9 | 15% |
| Lines up, 4 | 46.4 ± 0.4 | 38.7 ± 0.6 | 20% |
| Guided, bounce elsewhere, 160 | 12.0 ± 0.1 | 11.0 ± 0.2 | 9% |
| Guided, 45° elsewhere, 160 | 7.72 ± 0.04 | 7.17 ± 0.06 | 8% |
| *Exit off centre, halfway to the corner* | | | |
| Lines up, 1000 | 36.6 ± 0.3 | 27.0 ± 0.4 | 36% |
| Guided, bounce elsewhere, 64 | 13.0 ± 0.1 | 12.1 ± 0.2 | 7% |
| Guided, 45° elsewhere, 400 | 8.36 ± 0.04 | 8.11 ± 0.06 | 3% |
| *Exit in the corner* | | | |
| Lines up, 1000 | 19.8 ± 0.2 | 19.7 ± 0.3 | 1% |
| Guided, bounce elsewhere, 64 | 15.9 ± 0.1 | 15.8 ± 0.2 | 1% |
| Guided, 45° elsewhere, 400 | 10.42 ± 0.05 | 10.12 ± 0.08 | 3% |

**The guided rules stay well ahead, but by a little less.** The gain compares them with the best rule for all walls:

| Exit, other walls | Gain at step 0.05 | Gain at step 0 |
| --- | --- | --- |
| Middle, bounce | 3.86 ± 0.05 | 3.52 ± 0.07 |
| Middle, 45° | 6.01 ± 0.06 | 5.39 ± 0.09 |
| Off centre, bounce | 2.81 ± 0.03 | 2.23 ± 0.05 |
| Off centre, 45° | 4.38 ± 0.04 | 3.32 ± 0.06 |
| Corner, bounce | 1.25 ± 0.01 | 1.25 ± 0.02 |
| Corner, 45° | 1.90 ± 0.02 | 1.95 ± 0.03 |

- **The single rules gain most from smaller steps,** most of all lining up. That is why the lead shrinks by about 10% for an exit in the middle.
- **The exit off centre changes most.** Lining up is much too slow there with coarse steps, so the gains fall by about a fifth to a quarter.
- **An exit in the corner suffers less,** by 3% at most here, and by 6% in a larger repeat of lining up.

**How sure this is.** New runs at a step of 0.0125, which the lines had not seen, agree with all but one within 1.6 standard errors. Lining up with an exit in the corner came out 2.7 lower, at 19.2 ± 0.1. A larger repeat of that case gave 19.1 ± 0.2 at step 0, so its gains may be nearer to 1.21 and 1.88.
At a step of 0.00625, lining up and the two guided rules agree with their lines within 1.2 standard errors for the exit in the middle. Lining up off centre takes 29.4 ± 0.3 there, 2.5 standard errors above its line, so that line may bend. A line through all six steps gives gains of 2.3 and 3.4.
The errors cover chance only, not a possible bend of the line below the smallest step. An earlier version used a run length of 160 for lining up with an exit in the corner. Longer runs do better there
at small steps, so the corner gains were too high, 1.32 and 2.06. For the exit in the middle, a scan at the smallest step found no better run length for lining up, push or the guided rules. Crowds, sorting and resetting were not continued to 0.

## From box to circle

```sh
uv run python -m cases.box_to_circle     # uses most CPU cores for up to four minutes
```

The guided rule wins by about 3.5 times or more in a box and loses in a circle. What about the shape decides this?
The two earlier studies also differed in exit size, diffusion and starting points. Here all of
these are the same, and only the shape changes. Every chamber has the area of a circle of radius
1 and an exit 0.2 wide, and swimmers have speed 1 and start spread evenly. Four families are tried:

- **Polygons** with 4 to 24 sides and the exit in the middle of a side.
- **Squares with round corners**, down to short flat walls.
- **A circle with one flat wall** that holds the exit. It has no square corners.
- **A square whose exit wall is bowed** outwards. It keeps its corners.

![From box to circle](../results/box_to_circle.png)

Guided swimmers push along the wall near the exit and leave the rest at 45 degrees. The length of
the guiding wall is chosen as well as the run length. The best settings from a first search are
run again with new random numbers, so having more settings to try does not favour a rule.

| Chamber (little diffusion, `D = 0.0001`) | Flat exit wall | Best single rule | Guided | Gain |
| --- | --- | --- | --- | --- |
| Square | 1.77 | 26.3 ± 0.7 (push) | 6.0 ± 0.1 | 4.4 |
| Circle with a flat wall | 1.5 | 25.0 ± 0.7 (push) | 6.0 ± 0.1 | 4.2 |
| Hexagon | 1.10 | 19.6 ± 0.5 (line up) | 10.3 ± 0.3 | 1.9 |
| Circle with a flat wall | 1.0 | 19.9 ± 0.5 (push) | 9.5 ± 0.2 | 2.1 |
| Square with round corners | 0.9 | 17.1 ± 0.4 (line up) | 8.5 ± 0.2 | 2.0 |
| Circle with a flat wall | 0.4 | 9.2 ± 0.2 (line up) | 9.5 ± 0.2 | 1.0 |
| Circle | none | 4.0 ± 0.1 (line up) | 9.6 ± 0.2 | 0.4 |
| Square, exit wall bowed by 0.1 | none | 5.3 ± 0.1 (line up) | 7.1 ± 0.2 | 0.75 |

**With little diffusion, the flat wall around the exit decides, not the corners.** A circle with one long flat wall
behaves like the square, and the gain falls in a similar way with the length of that wall in all three
families. It is gone once the wall is about twice as long as the exit is wide. Bowing the
square's exit wall by 0.1, about 6% of its length, is enough to make one rule for all walls the best.

**Lined-up swimmers slide past an exit in a flat wall.** On a curved wall they keep running into
the wall, so they are on it when they reach the exit. On a flat wall they drift off it, and pass
the exit unless they happen to touch the wall again just there. The chance of that depends only on the ratio
of the wall's length `s` to the exit's width `w`. If diffusion takes them off the wall, it is

```
p = (2/pi) arccos( sqrt( (s - w) / (s + w) ) )
```

which is 1 for `s = w` and 0.39 for a wall 5 times as long. If turning takes them off, it is smaller, 0.15.
Each miss costs about one more trip round the chamber. That predicts the escape time with nothing fitted (lower right panel). With
diffusion only, it agrees within errors. The mathematics is known: the first case is Lévy's arcsine
law, and Bertoin (2007) solved the second. With turning only, simulated times are 7 to 19% lower, and still
about 7 to 10% lower with steps 4 times smaller, so there the formula is only an estimate.

**More diffusion blurs the picture.** At `D = 0.032`, which matches the box of the other studies,
the gain also falls from 4.3 in the square to 1.0 in the circle. But a bowed exit wall no longer removes it:
it is still 2.1 for a bow of 0.2, because diffusion also takes lined-up swimmers off a
gently curved wall.

Halving the step changed the times by up to 11% and the gains checked by up to about 10%. Only a
few run lengths and guide lengths were tried, so the best times are upper limits.

## Imperfect walls

```sh
uv run python -m cases.imperfect_walls     # uses most CPU cores for about a minute
```

The guided rule was tested with ideal walls: the exit wall holds every swimmer, and the others hold none.
How much of the gain survives if they do this only some of the time? The box and its exit are those of
the [checks](#checks-on-the-guided-rule), and other walls turn swimmers away at 45 degrees.

What a wall does to a swimmer is decided once per visit. A visit lasts until the swimmer heads away and is 0.2
from the wall. The exit wall lets go at a steady rate in time. So neither depends on the time step.
The gain is always measured against the best single rule with *perfect* walls, which is a strict
comparison.

![Imperfect walls](../results/imperfect_walls.png)

| Imperfection | Gain |
| --- | --- |
| None | 5.7 times |
| Exit wall turns away 20%, 40%, 80% of its visitors | 5.0, 3.9, 1.8 |
| Exit wall lets go after swimming 8, 4, 1 on average (the wall is 4 long) | 4.4, 3.4, 1.7 |
| Other walls trap 5%, 10%, 40% of their visitors | 3.4, 2.9, 1.8 |
| Swimmers leave the exit wall at 0 ± 20, 20 ± 20, 40 ± 20 degrees | 3.1, 1.5, 0.8 |
| Three together: 10% turned away, let go after 16, 10% trapped | 2.4 |
| Three together: 20%, after 8, 20% | 1.4 |
| Three together: 40%, after 4, 40% | 0.9 |

**The exit wall can fail often.** The gain falls about in proportion to the share of swimmers it turns
away, and is still 1.8 times when it misses 80%. They come back and get another chance. Letting go early costs
more: a swimmer has to be held for about the length of the wall to keep more than half of the gain.

**The other walls must hardly ever trap swimmers.** If they hold only 5% of their visitors, the gain falls
from 5.7 to 3.4. The guided rule works best with slow turners, and those stay trapped longest. Faster turning frees
them, but then they also leave the exit wall sooner. So with leaky walls there is a best run length
again, about 4 to 25.

**Scattered angles help.** Swimmers that leave the exit wall at exactly 20 or 40 degrees gain nothing. If the
angles are scattered, some swimmers stay pointed into the wall and slide to the exit. At a mean of 20 degrees the gain
appears once the scatter is above 10 degrees, and at a mean of 40 degrees it takes more than 20.

**Small faults add up.** With 20% missed, 20% trapped and an early release, 1.4 times is left. Twice
those shares and an even earlier release leave nothing.

Half the step and another seed changed the times by up to 14% and the gains by up to about 10%. Counting a visit as over at
0.1 or 0.4 instead of 0.2 changed the times checked by up to about 15%. The imperfections are simple models, not
measurements of real walls.

## Circling swimmers

```sh
uv run python -m cases.circling_swimmers     # uses most CPU cores for about a minute
```

Many swimmers don't swim straight. *E. coli* near a surface goes round in circles, with a radius of 10 to 50 µm
(Lauga and others, 2006). Here the heading also turns steadily at a rate `w`, so that a swimmer without noise moves on a
circle of radius `a = v / w`. Does the guided rule still win?

**Free motion.** Circling slows spreading. The long-time diffusion constant is
`D' = D + v^2 Dr / (2 (Dr^2 + w^2))`, from the formula of van Teeffelen and Löwen (2008). The tests check it.

**Circular chamber.** Upadhyaya and Akella (2024) simulated circling swimmers that push on the wall of a
circular chamber of radius `R`. They escaped fastest at `R / a` of about 0.8. The left panel repeats this with their
noise. It has a flat minimum from 0.6 to 0.8, of 7.4 in units of `R / v`, and a steep rise above 1, as in
their figure. Without noise, swimmers slide around the wall in one direction, and the time follows from a short
[calculation](https://markccchiang.github.io/brownian-motion-simulator/circling_swimmers.html). It agrees within 3% with
runs that have almost no noise, except at 0.9, where it is 4% too long.

**Box.** The box and its exit are those of the [checks](#checks-on-the-guided-rule). Each rule is shown at its best run
length:

![Circling swimmers](../results/circling_swimmers.png)

| Radius of the circle | Push | Bounce | Lines up | Guided, bounce elsewhere | Guided, 45° elsewhere | Gains |
| --- | --- | --- | --- | --- | --- | --- |
| Straight | 46.8 ± 1.1 | 67.5 ± 1.6 | 44.3 ± 1.0 | 11.8 ± 0.2 | 7.8 ± 0.1 | 3.8, 5.7 |
| 16 | 49.2 ± 1.1 | 65.8 ± 1.5 | 49.3 ± 1.1 | 12.1 ± 0.2 | 7.8 ± 0.1 | 4.1, 6.3 |
| 8 | 31.9 ± 0.5 | 66.0 ± 1.5 | 45.5 ± 1.0 | 12.6 ± 0.3 | 8.7 ± 0.1 | 2.5, 3.7 |
| 4 | 20.3 ± 0.3 | 66.4 ± 1.5 | 46.1 ± 1.0 | 11.9 ± 0.2 | 14.2 ± 0.3 | 1.7, 1.4 |
| 2.5 | 18.4 ± 0.3 | 65.1 ± 1.5 | 45.1 ± 1.0 | 13.7 ± 0.3 | 15.8 ± 0.3 | 1.3, 1.2 |
| 2 | 19.7 ± 0.4 | 63.6 ± 1.4 | 41.1 ± 0.9 | 15.5 ± 0.3 | 18.8 ± 0.4 | 1.3, 1.0 |
| 1 | 46.3 ± 1.0 | 59.7 ± 1.3 | 47.3 ± 1.1 | 26.0 ± 0.5 | 27.8 ± 0.5 | 1.8, 1.7 |
| 0.5 | 74.6 ± 1.7 | 58.2 ± 1.3 | 61.3 ± 1.3 | 54.1 ± 1.2 | 53.8 ± 1.2 | 1.1, 1.1 |

Entries are `v` times the mean escape time. The box is 3 deep and 4 high.

**Circling rescues the push rule.** Straight swimmers that push on all walls get stuck. Circling ones cannot: their
heading keeps turning, so they slide along one wall, turn at the corner and slide along the next, always the same
way round. That leads them to the exit without any guiding. Push becomes 2.5 times faster, and the
guided rule's gain falls from 5.7 to about 1.3. Even circles much larger than the box
make a difference: at a radius of 8, the gain is 3.7.

**The circle must not be too small.** Without noise, a circling swimmer leaves a wall at a distance `a` from the
last corner. It reaches the next wall only if less than `a` is left, so it goes all the way around only if `a` is more than half
the longer wall, here 2. The tests confirm this. In smaller circles swimmers stop following the
walls, and all rules get slow.

**Guided is still the fastest rule, but not by much.** One of the two guided rules had the shortest time at every radius down to 0.7. At
0.5 all rules are about equally slow, and with half the step bounce came out slightly ahead. For strongly circling swimmers, bouncing off the other walls is a little better than leaving them
at 45 degrees; for nearly straight ones it is the reverse.

Half the step and another seed changed the times by up to 16% and the gains by up to about 15%, or 21% at a radius of 0.5. The times in
the disk and with almost no noise changed by up to 6%.

Every swimmer here turns the same way at the same rate. The exit is in the middle of the wall, so the direction doesn't
matter. The [next study](sorting.md#sorting-by-turning-direction) moves the exit.

## Comparison with published work

A literature search in December 2026 found that most of these effects are already known.
Full details are in the [references](references.md#self-propelled-particles).

| Result here | Published work |
| --- | --- |
| Under push, one turning rate gives the fastest escape | Known for circular chambers: Debnath and others (2021), Angelani (2024). The formula fitted by Paoluzzi and others (2020) also implies it |
| The best rate depends on the wall rule, and disappears when walls don't hold swimmers | Known: Angelani (2024), for run-and-tumble swimmers on a line and in a circle |
| Slow turners are held up at walls | Known: Angelani explains the best rate as time in the bulk against time at the walls |
| Walls guide swimmers to an opening | Known: seen in experiments with algae by Souzy and others (2022), and in simulations of a maze by Khatami and others (2016) and of a wedge-shaped channel by Caprini and others (2019) |
| Guiding swimmers near the opening and turning them away elsewhere gives a much faster escape than one rule for all walls, in a box but not in a circle | Not found in this search |
| In a circle, a best length of guiding wall when swimmers push | Not found in this search |
| Slow turners that push in a circle take longer than the published formula, because they lag behind their heading | The general formula is known: Hagan and others (1989), for particles driven by noise with a short memory. Its use for swimmers in a circle was not found |
| With little diffusion, this gain needs a flat wall around the exit, because lined-up swimmers slide past an exit in it | Not found in this search. Khatami and others (2016) found that wall curvature changes how fast swimmers find openings in a maze, for swimmers that push on walls. Fily and others (2014) described the motion along a flat wall |
| Circling swimmers that push escape fastest when their circle is a little larger than the chamber | Known for a circular chamber: Upadhyaya and Akella (2024); Iyaniwura and others (2026) also found a best circling rate in a disk. Van Teeffelen and Löwen (2008) described the sliding along walls, in a channel. For a box, not found |
| Circling removes most of the guided rule's gain in a box | Not found in this search |
| Circling swimmers can be sorted by the direction they turn | Known, with other means: a ring of tilted obstacles (Mijalkov and Volpe, 2013), rows of obstacles (Reichhardt and Olson Reichhardt, 2013; Ai and others, 2015) |
| An exit off centre in a plain box sorts them, and the wall rule decides which kind leaves first | Not found in this search |
| Several boxes in a row, or two exits in the corners, sort circling swimmers cleanly | Not found in a short search. Sorting in several steps is known: Hulme and others (2008) sorted bacteria by length at three junctions in a row, in experiments |
| Swimmers crowd at walls and can block an opening | Known: Yang and others (2014) for walls; Caprini and others (2020) for channels that swimmers clog by gathering on the walls; Brun-Cosme-Bruny and others (2019) for algae, in experiments |
| The guided rule still wins in a crowd, by less | Not found in this search |
| Single rules let swimmers out faster in a crowd, mainly because its pressure shoves them out. For push this explains only part of the change | Not found for swimmers. Agranov and Meerson (2018) treat interacting particles that diffuse through a small hole |
| The guiding wall has to reach the corners, and one-way ridges on it speed up escape | Not found in a short search. One-way barriers are known: Galajda and others (2007) gathered bacteria with a wall of funnels |
| Two boxes with exits in the corners still sort cleanly by turning direction in a crowd | Not found in a short search. Known are sorters for other kinds: Teixeira and others (2026) sort fast rollers from slow ones in curved channels, where the crowd itself does the sorting. Kant and others (2025) sort grains that turn left from those that turn right, even single ones |
| Sorting by turning direction survives moderate differences in circle size, and wide circles spoil it most | Not found in a short search. Mijalkov and Volpe (2013) sort swimmers by how fast they turn |
| Boxes joined by plain holes sort by turning direction as well as with one-way doors. With push walls, a closed device keeps itself sorted | Not found in a short search. One-way barriers that leak are known: Galajda and others (2007) |
| In a crowd, plain holes still sort by turning direction, and guided walls end up cleaner than push when half the floor is covered | Not found in a short search. Wan and others (2008) saw that crowds clog barriers that concentrate swimmers. Ai and others (2023) found that the two kinds can also separate by themselves, when swimmers gather in clusters |
| Push walls sort because they carry each kind around the boxes in one direction, about one circle radius at a time | Not found in a short search. That such particles circulate along walls is known: Kant and others (2025) use it to sort grains |
| Sorting by turning direction costs hundreds to thousands of times the least possible work | Not found in a short search. The least work, `kT ln 2` per bit, is textbook knowledge. Sandford and others (2018) studied the cost of sorting by devices that make mistakes |
| In a crowd, guided swimmers lose their time in the queue before the exit wall, not at the exit | Not found in a short search. That swimmers crowd at walls is known: Yang and others (2014) |
| Resetting makes a search on a line finite, with a best rate, and its effect follows from the times without it | Known: Evans and Majumdar (2011), Reuveni (2016), Pal and Reuveni (2017). Tested in experiments with small beads by Tal-Friedman and others (2020) |
| Resetting helps swimmers with long runs that get stuck at walls | Known for a circular cavity: Zhang and others (2023) |
| Resetting slows guided swimmers down | Not found in this search |
| If the way back takes time, resetting helps less and the best rate falls, but the steady density on a line stays the same | Known: Pal, Kuśmierz and Reuveni (2019, 2020), Bodrova and Sokolov (2020) |
| Swimmers that push and are badly stuck gain even if they have to swim back | Not found in a short search. Zhang and others (2023) studied instant returns |
| A curved wall leads lined-up swimmers to the exit | Known for points: Angelani (2024). For rods in a channel, Simma and others (2026) report the opposite: sliding along a circular wall keeps them from the exit. Rods have to turn to fit through, which may be the reason, but this was not tested here |

Some differences are worth noting:

- **Best run length.** When inertia is negligible, Debnath and others estimate that escape is
  fastest when the persistence length equals the diameter of the chamber. The best `Dr` would
  then be proportional to `v`. The [circular chamber](#circular-chamber) here agrees.
  In the box that holds only for fast swimmers, with a
  [best run length](#best-run-length) of about 2.4 in a chamber 3 deep and 4 high. For slower
  ones ordinary diffusion shortens it.
- **Wall rules.** Angelani's rule without alignment is the same idea as push. In two
  dimensions the alternative there is to turn swimmers *along* the wall, not away from it
  as bounce does. The reversing wall was studied only on a line. The
  study of [walls between push and bounce](#walls-between-push-and-bounce) adds that alternative.
- **Different rules on different walls.** On Angelani's line, the exit is one end and only the
  other end has a wall rule. None of the papers read here gives a wall with an exit in it one
  rule and the other walls another.

"Not found" does not prove that a result is new. The search was limited to what is
openly available online, and it did not follow every paper that cites these. The maze paper
was read only in part.

---

[Home](../README.md) | Previous: [Forces and potentials](forces.md) | Next: [Crowds](crowds.md)
