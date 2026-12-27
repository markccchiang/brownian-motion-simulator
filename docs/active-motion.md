[Home](../README.md) | Previous: [Forces and potentials](forces.md) | Next: [References](references.md)

# Active motion

Particles that swim as well as diffuse, such as bacteria or self-driven colloids. For the
main result in short, see the [research summary](guided-escape-summary.md).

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

Statistical errors are 3 to 7% per time, or up to about 10% in a gain. Halving the steps for
four of the cases changed the gains by no more than about 17%: 3.7 and 5.7 for the standard case, 3.4 and
6.7 for a radius of 0.1, 2.5 and 3.7 off centre, and 1.4 and 2.1 in the corner. The guided rules often did
best at the longest runs tried, so their gains may be slightly underestimated.

The corner values come from a larger run than the figure, which has 300 swimmers per point and
gives 1.5 and 2.2. With 2,000 swimmers (`-n 2000 --seed 101`) the gains are 1.25 ± 0.04 and
1.97 ± 0.05. With 1,000 swimmers and half the step they are 1.16 ± 0.05 and 1.94 ± 0.06.

## From box to circle

```sh
uv run python -m cases.box_to_circle     # uses most CPU cores for up to four minutes
```

The guided rule wins by about 4 times or more in a box and loses in a circle. What about the shape decides this?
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
matter. The [next study](#sorting-by-turning-direction) moves the exit.

## Sorting by turning direction

```sh
uv run python -m cases.sorting_swimmers     # uses most CPU cores for about a minute
```

If the exit is not in the middle, swimmers that circle counterclockwise and clockwise are no longer equal. Can a plain
box sort them? The exit is on the left wall, and here its centre is 1 above the middle, halfway to the upper corner.
All swimmers have a run length of 25.

![Sorting by turning direction](../results/sorting_swimmers.png)

`v` times the mean escape time, with the ratio of the two:

| Rule | Radius of the circle | Counterclockwise | Clockwise | Clockwise / counterclockwise |
| --- | --- | --- | --- | --- |
| Push | 2.5 | 14.8 ± 0.2 | 39.3 ± 0.8 | 2.66 ± 0.07 |
| Push | 1 | 46.4 ± 1.1 | 89.6 ± 2.1 | 1.93 ± 0.06 |
| Bounce | 1 | 60.8 ± 1.3 | 60.9 ± 1.3 | 1.00 ± 0.03 |
| Lines up | 2.5 | 27.5 ± 0.6 | 86.5 ± 1.9 | 3.14 ± 0.10 |
| Guided, bounce elsewhere | 2.5 | 22.3 ± 0.5 | 12.4 ± 0.2 | 0.56 ± 0.02 |
| Guided, bounce elsewhere | 1 | 94.2 ± 2.1 | 16.6 ± 0.3 | 0.18 ± 0.01 |
| Guided, 45° elsewhere | 1 | 81.2 ± 1.9 | 19.4 ± 0.4 | 0.24 ± 0.01 |

**The wall rule decides which kind leaves first.** With push and lining up it is the counterclockwise swimmers, with the
guided rules the clockwise ones. Bounce hardly sorts at all. With the exit in the middle there is no difference, as there must not
be.

**Why push favours one kind.** Counterclockwise swimmers go around the box counterclockwise, so they come down the
exit wall from the upper corner. Without noise they leave the wall at a distance of one circle radius from that corner. The exit is close to it, so they
reach it. Clockwise swimmers come up from the lower corner and often leave the wall too early. Without noise, only the
counterclockwise ones can get out this way if the radius is between 2 and 2.8, and the tests confirm it.

**Why the guided rule favours the other.** A counterclockwise swimmer that pushes on the exit wall ends up heading
down. At the lower corner the bottom wall turns it back up, and its circling brings it back to the exit wall. So it is caught there. With the
exit closed and a radius of 1, 40% of the counterclockwise swimmers were in the lower 1 x 1 corner and 2% in the upper one, against
8% each if spread evenly. For clockwise ones it is the upper corner, next to the exit.

**A large ratio does not mean clean sorting.** Start with equal numbers, use the guided rule and a radius of 1. Once half of
the faster kind is out, 78% of those outside are of that kind, although the mean times differ almost sixfold, because slower
swimmers that start near the exit leave early too. The rest inside gets purer with time: 87% are of the slower kind once 90% of the faster one has left.
Moving the exit into the corner gives a ratio of 18, and 88% outside.

Half the step and another seed changed the times by up to 16%, the ratios by up to 14%, the shares outside by up to 4 points and
those inside by up to 8. Run lengths of 10 and 100 gave the same pattern. A longer run length mostly
sorts better. Swimmers don't affect each other here. The [next study](#better-sorting) sorts much more cleanly, with several boxes in a row or two exits.

## Better sorting

```sh
uv run python -m cases.sorting_chain     # uses most CPU cores for about 25 seconds
```

One box sorts swimmers only roughly. Here are two ways to do better. In both, a swimmer that leaves goes on into another box of the same kind, through a door in the wall opposite the next exit, and cannot
come back. The run length is 25, and the mixture starts with equal numbers.

![Better sorting](../results/sorting_chain.png)

**Several boxes in a row.** The share of the right kind among those through all boxes, once half of the faster kind is through:

| Rule, height of the exit, radius of the circle | 1 box | 2 boxes | 3 boxes | 4 boxes |
| --- | --- | --- | --- | --- |
| Push, 1, 2.5 | 65.3% | 80.6% | 89.1% | 94.0% |
| Guided, 1, 1 | 76.1% | 97.4% | 99.8% | above 99.9% |
| Guided, in the corner, 1 | 88.5% | 99.7% | above 99.9% | above 99.9% |

- **Two boxes turn rough sorting into clean sorting.** If one waits until 90% of the faster kind is through, two boxes still give 92.2% and 98.6% with the guided rule.
- **It costs time, not swimmers.** With the exit at 1, the second box makes it take 1.5 to 1.8 times as long.
- **Where swimmers enter helps.** In the first box, some of the slower kind start next to the exit and leave at once. In the next box, all start on the far side. If they were spread evenly again before
  each box, two boxes would give 91.8% instead of 97.4%.
- **It needs the right moment.** The slower kind gets out in the end too, so someone has to stop in time.

**Two exits.** With the guided rule, the two kinds gather in opposite corners of the exit wall. So give each its own exit there. Each exit then leads to its own row of boxes. "Kept" is the share of a kind that always took its
own exit:

| Rule, height of the exits, radius of the circle | Pure, 1 box | Pure, 2 boxes | Pure, 3 boxes | Kept, 2 boxes |
| --- | --- | --- | --- | --- |
| Guided, in the corners, 1 | 90.2% | 99.4% | above 99.9% | 88% |
| Guided, 1, 1 | 81.3% | 98.6% | 99.9% | 77% |
| Push, 1, 2.5 | 82.5% | 97.2% | 99.7% | 72% |
| Lines up, 1, 2.5 | 71.5% | 85.2% | 93.1% | 50% |
| Bounce, in the corners, 1 | 55.5% | 68.3% | 79.7% | 38% |

- **No timing is needed.** All swimmers leave, and the exit tells them apart. Such a sorter could run all the time.
- **It works for many circles.** With the guided rule and exits in the corners, two boxes give above 98% for radii from 0.25 to 1.5. It gets worse for larger circles: 94% at 2 and 79% at 4, the height of the box.
- **Most wrong turns happen in the first box,** where 10% take the wrong exit. In the second box, 2% of those that went right do so.

**How exact this is.** With half the step and another seed, the purities with the guided rule changed by less than 2 points and the others by up to 3, and times were up to 9% shorter. A run length of 10 or 100 gives the same pattern: two boxes
with two exits in the corners then give 99.1% and 99.7% for a radius of 1.
Doors that let swimmers through only one way are assumed. Rows of funnels do something like it for bacteria (Galajda and others, 2007), and [leaky doors](#sorting-with-leaky-doors) turn out to work as well. All circles have the same size; [mixed sizes](#sorting-circles-of-mixed-sizes) are treated later. Swimmers don't affect each other here; [sorting in a crowd](#sorting-in-a-crowd) lets them collide.

## Crowded swimmers

```sh
uv run python -m cases.crowded_swimmers     # uses most CPU cores for up to five minutes
```

So far swimmers never met. The guided rule brings many of them to one wall at once, so they could block each other. Here
they are disks that cannot overlap: after each step, disks that do are pushed apart. To keep the crowd constant, a swimmer that
leaves is put back at a random free place. The mean escape time is then the number of swimmers divided by the number that leave per
unit of time. The exit is in the middle and 0.4 wide, and the swimmers have a radius of 0.1.

![Crowded swimmers](../results/crowded_swimmers.png)

`v` times the mean escape time, each rule at the better of two run lengths:

| Share of the floor covered | Push | Bounce | Lines up | Guided, bounce elsewhere | Guided, 45° elsewhere | Gains |
| --- | --- | --- | --- | --- | --- | --- |
| Swimmers that don't meet | 65.8 ± 2.5 | 126 ± 6 | 89.0 ± 3.6 | 13.8 ± 0.5 | 8.6 ± 0.2 | 4.8, 7.6 |
| 10% | 65.2 ± 1.3 | 131 ± 14 | 76.5 ± 4.7 | 16.5 ± 0.7 | 10.6 ± 0.3 | 3.9, 6.2 |
| 20% | 54.9 ± 2.9 | 109 ± 7 | 74.4 ± 6.1 | 15.5 ± 0.4 | 11.4 ± 0.2 | 3.5, 4.8 |
| 35% | 50.9 ± 1.8 | 103 ± 4 | 76.0 ± 3.0 | 16.3 ± 0.4 | 11.8 ± 0.2 | 3.1, 4.3 |
| 50% | 41.5 ± 1.4 | 85 ± 9 | 58.8 ± 3.8 | 16.1 ± 0.5 | 12.8 ± 0.2 | 2.6, 3.3 |

**The guided rule still wins, but by less.** Its gain falls from 7.6 to about 3 when half of the floor is covered. Both sides
change: guided swimmers take about half as long again, and those that push a third less time.

**The exit is not the limit.** Swimmers that always head straight for the exit are about the best that any rule could do. They take 6.1 at 35% and 7.7 at 50%, so guided
swimmers are still 1.7 to 1.9 times slower than that, and about twice as slow with half the step. An earlier version of these notes said that the exit was nearly packed full and that no rule could do much
better. That was wrong. It relied on an estimate for an exit packed with swimmers that move at their own speed, 11.6 and 16.5. But swimmers behind push those in front, so they leave
faster than that.

**Crowding helps push,** and the other single rules. The [next study](#why-crowds-help) finds out why.

**No lasting blockage was seen,** even with swimmers of radius 0.18, which fit through the exit one at a time. At 35% covered they took 19.1 with the guided
rule, against 13.2 for single ones, and 64.9 against 96.3 with push. Real cells may stick to each other or rub, which makes blockages more likely.

**How exact this is.** Crowds need small steps, and these are not fully small enough. With half the step and another seed, the faster guided rule took up to 13% longer, and
27% at 35% covered, where a different run length was chosen. The gains changed by up to 13%, and 23% there. In dense crowds the gains given are therefore a little too high. The slow rules have few
escapes to count, and changed by up to 36%. Swimmers pressed against a wall can overlap for a moment. A stricter version without this changed the times checked by up to
20%, about 2.5 standard errors.

## Why crowds help

```sh
uv run python -m cases.crowd_causes     # uses most CPU cores for about four minutes
```

In a crowd, swimmers under the single rules leave faster. An earlier version of these notes guessed that they knock each other off the walls. Here the effects of the crowd
are switched off one by one. The run length is 4 for all rules, and disks that don't swim are included for comparison.

![Why crowds help](../results/crowd_causes.png)

`v` times the mean escape time, alone and with 50% of the floor covered. "Without shoves out" means that collisions don't move swimmers in the exit outwards:

| | Alone | In the crowd | Without shoves out | Held at walls, alone and in the crowd |
| --- | --- | --- | --- | --- |
| Push | 64.6 ± 0.9 | 44.9 ± 0.7 | 48.8 ± 1.0 | 45%, 21% |
| Bounce | 129.3 ± 3.0 | 73.7 ± 3.2 | 111.1 ± 4.2 | 1%, 1% |
| Lines up | 87.9 ± 1.8 | 61.4 ± 2.2 | 86.3 ± 2.4 | 4%, 2% |
| Not swimming | 241.9 ± 7.1 | 72.9 ± 1.4 | | 3%, 7% |

**The guess was wrong.** If collisions cannot move swimmers that are held at walls, push takes 44.2 ± 0.9, the same as before.

**A crowd presses its members out.** Even disks that don't swim leave 3.3 times faster. The pressure of hard disks gives an estimate of 4.1. For bounce and swimmers that line up, shoves
through the exit are the main reason.

**For push, full walls probably matter too.** There is only room for some of the swimmers, and the others stay free to find the exit. If swimmers held at walls pass through all others, so that room is unlimited, push takes
47.5 ± 1.0, only 2 standard errors more than in the crowd. Without shoves out as well, it takes 53.9 ± 1.1. This is a little under half of the change, so the rest is not explained. The time multiplied by the share of
swimmers that are not held stays between 35 and 39 at all coverages, as if only that share mattered.

**How exact this is.** With half the step, half the distance and another seed, the conclusions are the same. Times changed by up to 14%. For push, the effect of shoves out alone was then too small to be sure of.
Putting swimmers back at a random free place or anywhere makes no difference.

## How long the guiding wall must be

```sh
uv run python -m cases.guide_length     # uses most CPU cores for about a minute and a half
```

In a [crowd](#crowded-swimmers), guided swimmers line the whole exit wall. Would it be better if the wall held them only near the exit? Here swimmers push on a part of the
exit wall, centred on the exit, and leave the rest of it at 45 degrees, like the other walls. The run length is 100.

![How long the guiding wall must be](../results/guide_length.png)

`v` times the mean escape time. The exit wall is 4 long:

| Length of the guiding wall | Alone | 20% covered | 50% covered |
| --- | --- | --- | --- |
| 0.8 | 66.1 ± 2.3 | 62.0 ± 3.1 | 52.2 ± 5.3 |
| 2 | 30.5 ± 1.1 | 30.0 ± 1.6 | 28.3 ± 0.7 |
| 3 | 20.3 ± 0.6 | 20.4 ± 1.1 | 19.1 ± 1.0 |
| 4, the whole wall | 8.9 ± 0.1 | 11.1 ± 0.3 | 13.3 ± 0.3 |
| 2, with ridges at the ends | 14.6 ± 0.3 | 21.2 ± 0.9 | 23.0 ± 0.9 |
| 3, with ridges at the ends | 10.7 ± 0.1 | 14.6 ± 0.4 | 14.1 ± 0.4 |
| 4, with ridges 1.2 apart | 6.9 ± 0.1 | 9.4 ± 0.2 | 12.0 ± 0.2 |

**No: a shorter guiding wall is slower,** alone and in a crowd.

**The guiding wall has to reach the corners.** A swimmer that slides away from the exit meets the side wall in the corner, which turns it back along the exit wall. If the guiding wall ends earlier, the swimmer
leaves it for the middle of the chamber. To test this, ridges at the ends of a short guiding wall turn swimmers back as the corner does. They bring back most of the speed for single swimmers.

**One-way ridges improve the guided rule.** Two ridges on the full wall let swimmers pass towards the exit but not away from it. They shorten the escape time by 22% for single swimmers and by 15% at 20%
covered. Any distance between them from 0.6 to 2 does nearly as well. At 50% covered the gain is 10%, but with half the step it was not clear.

**What is left open.** In a crowd, swimmers that head straight for the exit still leave much sooner: 4.4 at 20% covered and 7.7 at 50%. The [next study](#what-holds-guided-swimmers-back) finds out what else holds guided ones back.

**How exact this is.** With half the step and another seed, times changed by up to 11% alone. At 20% covered most changed by less than 10%, and some of the longer ones by up to 32%. At 50% they were up to 37% longer, or 40% shorter
for the shortest guiding wall, where few swimmers leave. The ridges are ideal: no swimmer passes them the wrong way close to the wall.

## What holds guided swimmers back

```sh
uv run python -m cases.crowd_delays     # uses most CPU cores for about two minutes
```

In a [crowd](#crowded-swimmers), guided swimmers take much longer than swimmers that head straight for the exit. Here their escape time is split into parts. With a constant number of swimmers, the mean time spent
in a place is the share of swimmers there times the mean escape time, so the parts add up exactly. Before they first reach the exit wall, the time is split again, into moving and being blocked by others.

![What holds guided swimmers back](../results/crowd_delays.png)

`v` times the mean time of guided swimmers with a run length of 100:

| Share of the floor covered | Moving, before the wall | Blocked, before the wall | Away from the wall again | Along the wall | At the exit | Sum |
| --- | --- | --- | --- | --- | --- | --- |
| Alone | 3.7 | 0.0 | 1.7 | 2.7 | 0.7 | 8.8 |
| 20% | 4.5 | 2.3 | 1.8 | 1.7 | 0.5 | 10.7 |
| 35% | 4.4 | 4.9 | 1.0 | 1.3 | 0.4 | 12.0 |
| 50% | 4.1 | 7.4 | 0.5 | 1.0 | 0.4 | 13.5 |

**They lose the time in the queue before the wall.** They swim about as far to reach it as single swimmers do. But at 50% covered they are blocked for more than half of their escape time, behind those already at the wall. At the wall
and the exit they spend less time than alone.

What would help? Some swimmers get a skill that real ones do not have: knowing the way to the exit wall, or always sliding along it towards the exit.

| | Alone | 20% covered | 50% covered |
| --- | --- | --- | --- |
| Guided | 8.81 ± 0.04 | 10.73 ± 0.25 | 13.46 ± 0.38 |
| Slides the right way | 6.12 ± 0.03 | 8.47 ± 0.04 | 12.08 ± 0.06 |
| Knows the way to the wall | 7.46 ± 0.04 | 7.02 ± 0.07 | 9.32 ± 0.05 |
| Both | 6.05 ± 0.03 | 6.58 ± 0.02 | 9.11 ± 0.01 |
| Heads straight for the exit | 2.22 ± 0.00 | 4.41 ± 0.01 | 7.66 ± 0.04 |

**A better exit wall can do little in a dense crowd.** Sliding the right way is about the most that ridges could achieve. It saves 31% alone and 21% at 20% covered, but only 10 to 14% at 50%. There, knowing the way to the wall saves 31%, and sliding the right
way as well adds almost nothing.

**A queue remains in any case.** Even swimmers that head straight for the exit are blocked for more than half of the time at 50% covered.

**How exact this is.** With half the step and another seed, times changed by up to 1% alone, 6% at 20% covered and 15% at 50%, where they were longer. The pattern is the same: at 50% guided swimmers took 14.85 (error 0.31),
of which they were blocked for 8.7. Sliding the right way then saved 14% there instead of 10%, and knowing the way 30%. Swimmers that know the way
also arrive heading straight into the wall, and then slide more slowly. The two effects are not separated.

## Sorting in a crowd

```sh
uv run python -m cases.sorting_crowd     # uses most CPU cores for almost five minutes
```

In [better sorting](#better-sorting) swimmers never met. A real sorter would be crowded, and the guided rule brings many swimmers to the same corners. Does it still sort well?

Here a sorter runs all the time. Swimmers are disks of radius 0.1 that block each other, as in [crowded swimmers](#crowded-swimmers). The first box has two exits and a constant crowd, half of each kind: a swimmer that leaves is replaced. Each exit leads to
its own row of boxes with one-way doors between them. A swimmer that takes the wrong exit in a later box is taken out.

![Sorting in a crowd](../results/sorting_crowd.png)

With the guided rule, exits in the corners and circles of radius 1. "Kept" is the share of a kind that took its own exit in both boxes. "Delivered" is the number of swimmers sorted right by two boxes while one swims a distance of 1:

| Floor of the first box covered | Pure, 1 box | Pure, 2 boxes | Kept, 2 boxes | Floor of a second box covered | Delivered |
| --- | --- | --- | --- | --- | --- |
| Swimmers that don't meet | 93.6% | 99.7% | 92% | | |
| 10% | 92.1% | 99.6% | 90% | 3% | 1.5 |
| 20% | 90.7% | 99.8% | 88% | 6% | 3.0 |
| 30% | 89.7% | 99.5% | 89% | 9% | 4.3 |
| 40% | 85.7% | 99.5% | 83% | 11% | 4.8 |
| 50% | 77.1% | 98.8% | 75% | 14% | 5.1 |

- **Two boxes still sort cleanly.** A crowd spoils the first box, but two boxes give about 99.5% up to 40% covered, and 98.8% at 50%. Three boxes give 99.9% or more.
- **The second box is much emptier,** because each row gets only half of the swimmers, and they start on the far side from both exits. At 50% covered, 97% of those that went right in the first box do so again, almost as many as without
  collisions (98%). So a crowd harms mostly the first box.
- **About 30 to 40% covered is a good choice.** Up to 30%, a fuller box delivers more in proportion. From 40% to 50% it delivers only 6% more, and loses more swimmers to the wrong exit.
- **Where the exits are matters more in a crowd.** At 50% covered, two boxes give 91.7% with exits at 1 instead of in the corners, and 87.8% with push. Push delivers a little more, 5.8.
- **It is mainly the number of collisions that counts, not with whom.** If swimmers at 50% covered collide only with their own kind, one box gives 92.5%, and 93.5% if only with the other kind. That is close to the 91.3% of a box half as full, where they collide with all.
- **Circles of 0.5 and 2** give 98.2% and 95.4% with two boxes at 50% covered.

**How exact this is.** With half the step and another seed, two boxes with the guided rule and exits in the corners gave the same purity, 98.8% at 50% covered and 99.5% at 30%. One box did worse at 50%, with 73.1% instead of 77.1%. With exits at 1 and with push, two boxes gave 90.6% and 84.8%, 1 and 3 points less. Sorters kept up to 5 points less and delivered up to 10% less. A run length of 10 or 100 gives 98.0% and 99.3% for two boxes at 50% covered.
Swimmers only push each other apart. They don't stick, turn each other or stir the fluid. Doors let swimmers through only one way, and a crowd behind a door does not hold up those that come in. The [one-exit design](#better-sorting), which needs timing, was not tested in a crowd.

## Sorting circles of mixed sizes

```sh
uv run python -m cases.sorting_sizes     # uses most CPU cores for almost three minutes
```

In the sorting studies so far, all swimmers swim in circles of the same size. Real ones differ. Here the radii are spread around a median, equally for both kinds. The spread is the standard deviation of the logarithm of the radius: with a spread of 0.5, two thirds of the radii lie
between 0.6 and 1.65 times the median, and with 1 between 0.37 and 2.7 times. For *E. coli*, Lauga and others (2006) quote radii of 10 to 50 µm from earlier work. If that covers most cells, the spread is about 0.4, but this is only a rough guess.

The walls are guided, with two exits in the corners, as in [better sorting](#better-sorting).

![Sorting circles of mixed sizes](../results/sorting_sizes.png)

The purity for a median radius of 1 and swimmers that don't meet:

| Spread | 1 box | 2 boxes | 3 boxes | Kept, 2 boxes |
| --- | --- | --- | --- | --- |
| 0, all the same | 89.9% | 99.7% | above 99.9% | 88% |
| 0.25 | 89.4% | 99.3% | above 99.9% | 87% |
| 0.5 | 87.3% | 98.5% | 99.7% | 84% |
| 1 | 83.4% | 96.0% | 98.6% | 77% |
| 1.5 | 79.7% | 92.9% | 97.4% | 71% |

- **Moderate differences do little harm.** Up to a spread of 0.5, two boxes give 98.5% or more. With large differences a third box helps.
- **Wide circles spoil it.** With a spread of 1, a quarter of the swimmers have circles wider than 2, half the height of the box. They make up 80% of the wrong ones after two boxes. Their path is too straight for the walls to tell which way they turn.
- **One curve predicts all mixtures.** Swimmers that don't meet are sorted one by one, so a mixture is the average over its sizes. With shares measured for 17 single sizes, this predicts the purities of all ten mixtures within 0.7 points.
- **A larger box helps.** Circles that are too small do less harm than those that are too wide, so it is better to make the box about 8 times as high as the median radius, which here means a median of 0.5. Two boxes then give 99.3% instead of 98.5% with a spread of 0.5, and 97.8% instead of 96.0% with 1.
- **If one kind has wider circles,** the exits differ. With circles of 0.5 for one kind and 2 for the other, two boxes give 95.2% behind the exits of the small circles, where the wide ones stray, and 99.4% behind the others. This follows from the single sizes.

In a [crowd](#sorting-in-a-crowd), two boxes, median 1:

| Spread | Swimmers that don't meet | 30% covered | 50% covered |
| --- | --- | --- | --- |
| 0 | 99.7% | 99.6% | 98.6% |
| 0.5 | 98.5% | 99.0% | 97.8% |
| 1 | 96.0% | 96.5% | 95.0% |

**A crowd adds little to the harm.** Three boxes give 98.4% or more in all these cases.

**How exact this is.** With half the step and another seed, the purity of mixtures after two boxes changed by 0.9 points for a spread of 1.5, by up to 0.2 for smaller spreads, and by up to 0.4 in a crowd. One box did up to 4 points worse at 50% covered. The smallest circles, of 0.0625, came out up to 4 points purer, and swimmers left the first box up to 16% sooner. The single sizes still predicted the mixtures within 0.8 points. Runs twice as long in a crowd gave the same purities within 0.4 points for two boxes and a spread of 1.
Here a swimmer keeps its radius for life, and all swim at the same speed. In a crowd they also have the same body size, although for bacteria longer cells swim in wider circles.

## Sorting with leaky doors

```sh
uv run python -m cases.sorting_leaks     # uses most CPU cores for almost three minutes
```

The sorters so far join their boxes by doors that let nobody back. Real doors leak. Here a door works like a funnel: it is as wide as the exit (0.4) on the way in, and a narrower hole on the way back. The leak is the ratio of the two widths, so 0 is a one-way door and 1 a plain hole. As a rough
guide, Galajda and others (2007) found three times as many bacteria behind a wall of funnels as in front of it. For swimmers that are spread evenly on each side, that would be a leak of about 1/3. Swimmers don't meet.

![Sorting with leaky doors](../results/sorting_leaks.png)

Two boxes with two exits each. Swimmers are taken away once they are through, as in [better sorting](#better-sorting):

| Rule, height of the exits, radius of the circle | Pure, one-way doors | Pure, leak 0.25 | Pure, plain holes | Time, one-way doors | Time, plain holes |
| --- | --- | --- | --- | --- | --- |
| Guided, in the corners, 1 | 99.6% | 99.6% | 99.6% | 31.4 | 36.4 |
| Guided, 1, 1 | 98.3% | 98.2% | 98.4% | 23.5 | 25.9 |
| Push, 1, 2.5 | 97.3% | 98.0% | 99.0% | 30.9 | 40.8 |

- **One-way doors are not needed.** Even with plain holes, the purity is as good or better. Leaks only cost time: 10 to 16% with the guided rule, and 32% with push.
- **Push gets better with leaks.** They give swimmers a second chance: with plain holes, 68% of those that first took the wrong exit come out at the right end after all, against 10% with the guided rule and exits in the corners.

**What if nothing takes the sorted swimmers away?** In a closed device, a box behind each exit collects them, and they can leak back from there for ever. The purity of the collected swimmers after each has swum 100 and 1000:

| Rule, height of the exits | One-way doors | Leak 0.25 | Plain holes |
| --- | --- | --- | --- |
| Guided, in the corners | 90%, 90% | 90%, 87% | 89%, 77% |
| Guided, 1 | 83%, 83% | 80%, 62% | 73%, 42% |
| Push, 1 | 83%, 83% | 98%, 99% | **99%, 99%** |

- **Push walls sort by themselves.** Three boxes with plain holes, without doors or timing, reach 99% and stay there. About 85% of the swimmers are then in the collecting boxes, and the rest in the middle.
- **Leaks correct mistakes with push, but undo the sorting with the guided rule.** With push and plain holes, swimmers switch from the wrong box to the right one about 100 times as often as the other way. With the guided rule and exits at 1 they switch to the wrong box more often, so in the end more than half are wrong. So a
  guided device has to be emptied in time.
- **It works for a range of circles.** With push and plain holes, the purity is 98 to 99% for radii from 1.5 to 8, but 96% for 1 and 75% for 0.5.
- **It needs walls that swimmers slide along.** If all walls just bounce and there is no diffusion, swimmers stay spread evenly, and plain holes cannot sort them. The tests check this.

**How exact this is.** With half the step and another seed, the purities with two boxes changed by up to 0.3 points, and times were up to 8% shorter. In the closed device the purity changed by up to 0.3 points with push, and by up to 3 with the guided rule. With run lengths of 10 and 100, two boxes with plain holes gave 96.6 to 99.7%, and the closed device with push 97.9% and 99.5%.
Why push corrects mistakes is not worked out here, only measured. Whether plain holes also work in a [crowd](#sorting-in-a-crowd), which presses swimmers through them, was not tested.

## What sorting costs

```sh
uv run python -m cases.sorting_cost     # uses most CPU cores for about two minutes
```

Sorting lowers an [entropy](forces.md#entropy-and-information), and that cannot be free. In an even mixture, the kind of a swimmer is one unknown bit. If a share `k` of each kind ends up in its own box and `o` in the box of the other kind, sorting has told us

```
bits per swimmer = (k + o) (1 - H),     H = -P log2(P) - (1 - P) log2(1 - P),     P = k / (k + o)
```

`P` is the purity. Swimmers that are taken out stay mixed and count as 0. The least work for this is `kT ln 2 = 0.69 kT` per bit.

**What the swimmers spend.** The force that drives a swimmer through the fluid does the work `v / D` times the distance moved along its heading, in units of `kT`. That is 16 per unit of length here. Pushing against a wall without moving
costs nothing. The torque that makes it swim in circles of radius `a` spends another `L / a^2` per unit of length, with the run length `L`.

![What sorting costs](../results/sorting_cost.png)

One-way doors, a run length of 25, and all work in `kT` per swimmer, also for those that are taken out:

| Rule, height of the exits, radius of the circle | Boxes | Bits | Swimming | Turning | Work per bit | Times the least |
| --- | --- | --- | --- | --- | --- | --- |
| Guided, in the corners, 1 | 1 | 0.55 | 292 | 491 | 1420 ± 40 | 2100 |
| | 2 | 0.86 | 477 | 805 | 1500 ± 20 | 2200 |
| | 3 | 0.87 | 623 | 1056 | 1940 ± 20 | 2800 |
| Guided, 1, 1 | 2 | 0.69 | 330 | 595 | 1340 ± 20 | 1900 |
| Push, 1, 2.5 | 1 | 0.34 | 103 | 47 | 440 ± 20 | 630 |
| | 2 | 0.60 | 264 | 116 | 640 ± 10 | 920 |
| | 3 | 0.62 | 393 | 171 | 920 ± 10 | 1300 |

- **Sorting costs hundreds to thousands of times the least possible.** Of 73 settings, the cheapest takes 470 times as much. Nearly all the work goes into swimming about, not into sorting.
- **Push is the cheapest device here,** at less than half the work per bit of the guided rule. Its swimmers spend much of their time pressed against walls, which costs nothing, and their wider circles need less work.
  But it sorts fewer of them.
- **A third box hardly pays.** It adds 0.01 to 0.05 bits, and a third to a half more work.
- **Plain holes cost more work.** With two boxes, the work per bit is 11 to 15% higher than with one-way doors.
- **A medium run length is cheapest:** 5 to 10 with the guided rule, and 25 with push. With short runs, sorting is poor. With long runs, it takes a strong torque to turn steadily.
- **Slow swimmers sort more cheaply, up to a point.** The work per bit is lowest at about 1/4 of the usual speed. Below that, diffusion blurs the sorting.
- **Good sorting costs more per bit.** The cheapest of the 30 settings for each rule with two boxes, one-way doors, run lengths from 2.5 to 100 and speeds from 1/8 to 4 times the usual one:

| At least | Guided, exits in the corners | Push |
| --- | --- | --- |
| 0.5 bits | 450 | 640 |
| 0.7 bits | 670 | 1130 |
| 0.8 bits | 1000 | 1660 |

So with one-way doors, the guided rule is the cheaper one if good sorting is wanted and the run length and speed can be chosen. With plain holes, push does about as well: 0.73 bits for 710 per bit, at the usual speed. Other speeds were not tried with plain holes.

**A closed device goes on paying.** With push and plain holes, the [device that sorts itself](#sorting-with-leaky-doors) holds 0.8 bits per swimmer after about 1000 kT. It then holds no more, but spends another 13 kT for each unit of length. It is
like a refrigerator that has to keep running. Behind one-way doors, the sorted swimmers would stay sorted without any work.

**How exact this is.** With half the step and another seed, the work per bit was up to 13% lower in the 18 settings tested, and the bits changed by up to 0.05. For push walls, the work agrees with an exact relation between the work and the places and headings of the swimmers.

**What is counted.** How to define the entropy that swimmers make is debated. Here a heading stays the same if time runs backwards, as Shankar and Marchetti (2018) suggest for bacteria and active colloids. If headings are reversed as well, a
free swimmer makes no entropy at all in this model. The work here is that of the force and the torque alone. Real swimmers need far more: for *E. coli*, only about 2% of the power of its motors drives it forward (Chattopadhyay and others, 2006). The walls that turn swimmers
are assumed to do so for free.

Not found in a short search: this cost for circling swimmers. Sandford, Seeto and Grosberg (2018) worked out the cost of sorting by devices that make mistakes.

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

[Home](../README.md) | Previous: [Forces and potentials](forces.md) | Next: [References](references.md)
