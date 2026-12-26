[Home](../README.md) | Details: [Active motion](active-motion.md) | [References](references.md)

# Walls that guide swimmers to the exit

*Research summary, draft of December 2026. Not peer reviewed.*

**Self-propelled particles leave a box much sooner if they push along the wall with the
exit but are turned away by the other walls.** In simulations with the exit in the middle
of a wall, this was about 3.5 to 7 times faster than the best rule we tried that treats all walls
alike, for exits up to a fifth of the wall. The gain falls to about 1.2 to 2 times for an exit in a corner. It is gone in a circular chamber, where
swimmers that line up with the whole wall do better still. We have not found this
combination in published work and would like to know if it is known.

## Question

Bacteria, algae and self-driven colloids swim steadily while their heading turns at random. When
they meet a wall, many keep pushing against it and slide along it. That has two effects on
how soon they find a way out, both already known:

- **Walls guide.** A swimmer sliding along the wall with the exit in it comes to the exit.
- **Walls trap.** A swimmer pushing against any other wall stays there until its heading turns.

Can a chamber keep the first effect and lose the second?

## Model

Each swimmer moves at speed `v`, its heading diffuses at a turning rate `Dr`, and it also
diffuses with constant `D`. Swimmers don't affect each other, except in the study of crowds, and there is no fluid flow.
Three wall rules are compared first:

- **Push:** all walls stop a swimmer but leave its heading unchanged.
- **Bounce:** all walls turn a swimmer away, at the mirrored angle.
- **Guided:** the wall with the exit acts as in push, and the others as in bounce.

Later studies add walls that swimmers leave at a set angle, including 0, which lines them up
with the wall. In a box, guided escape is usually faster if the other walls send swimmers off at 45° instead of bouncing them. From
the checks on the model onwards, both versions are used, and a single gain is for the faster one.

![One example path for each rule](../results/example_paths.png)

*One simulated swimmer per rule, with the same start and heading. Each was picked from 40
because its escape time is close to the mean for its rule.*

The box is 3 deep and 4 high, with an exit 0.4 wide in the middle of one long side. Unless
stated otherwise, `v = 0.08` and `D = 0.005`, so swimming clearly outweighs diffusion over
the size of the box (`v * depth / D = 48`). Swimmers start spread evenly, with random headings.

## Results

**Guided escape was fastest for every exit width and turning rate tried.** For slow
turners (`Dr = 0.005`), the mean escape times are:

| Exit width | Push | Bounce | Guided |
| --- | --- | --- | --- |
| 0.1 | 1555 ± 33 | 2274 ± 46 | **209 ± 4** |
| 0.4 | 1252 ± 27 | 832 ± 17 | **153 ± 2** |
| 1.6 | 907 ± 20 | 211 ± 4 | **101 ± 2** |

Push does much better at faster turning rates, so the fairest comparison lets each rule
use its best of the four rates tried. Guided escape is then 4.2 times faster than the better of the
two at a width of 0.1, 3.9 times at 0.4 and 2.1 times at 1.6.

**The exit width hardly matters to guided swimmers.** Making the exit 16 times narrower
doubles their escape time, against 11 times for bounce. The left panel shows this.

![Escape time against exit width](../results/guided_escape.png)

**It holds in other chambers.** With the dividing wall from 2 to 16 long, or the chamber
from 1.5 to 12 deep, guided escape was always fastest. For slow turners its lead over
bounce grew with the chamber, from about 4 to 8 times.

**The other walls can do almost anything but hold swimmers.** With the exit wall as in push, slow
turners escaped in 128 to 218 whether the other walls bounced them, lined them up or sent
them off at any angle. The best single rule for all walls, lining up, took 592 ± 22.

**The exit wall has to hold them.** If swimmers line up with it instead of pushing on it, most of the
gain is lost, and if they leave it at 30° or more, all of it. The left panel shows every
combination.

![Other wall rules](../results/wall_angles.png)

**It survives changes to the model, but depends on where the exit is.** Below, each row changes one
thing, and each rule is shown at its best run length (speed over turning rate). Swimmers with a
size, faster swimmers and sudden tumbles all leave a gain of about 4 to 7 times. An exit off centre gives
2.8 to 4.0 times, and one in a corner about 1.2 to 2.0, because swimmers that line up with the walls are led
into the corner.

![Checks on the guided rule](../results/guided_checks.png)

**In a circle, lining up with the whole wall is better.** There, swimmers can push along an arc
around the exit and bounce elsewhere. This beats push and bounce, and there is a best arc, which
shrinks from about 170° to 57° as turning slows. But slow turners that line up with the whole
curved wall follow it to the exit, and escape sooner still: in 7.3 against 12.4 for the best
arc, in units of radius over speed. On flat walls they drift off or slide past the exit.

**A flat wall around the exit makes the difference.** We changed the chamber step by step from a square
to a circle, with everything else the same. With little diffusion, a circle with one long flat wall that
holds the exit gives nearly the same gain as the square (4.2 against 4.4), and a square whose exit wall is slightly
bowed gives none. Lined-up swimmers drift off a flat wall and slide past the exit, while a curved
wall keeps bringing them back. With more diffusion, a slightly bowed wall still leaves a gain of 2 to 4.
[Details](active-motion.md#from-box-to-circle).

![From box to circle](../results/box_to_circle.png)

**It survives imperfect walls, if the other walls rarely trap swimmers.** The exit wall can turn away 40% of its
visitors and still leave a gain of 3.9 times. But if the other walls trap only 5% of theirs, it falls from 5.7 to 3.4. With 20% of both,
and an exit wall that also lets go early, 1.4 times is left. [Details](active-motion.md#imperfect-walls).

**It mostly disappears for swimmers that swim in circles.** Many bacteria do so near surfaces. If their circle is about as
large as the box, push alone leads them around the walls to the exit, and the gain falls from 5.7 to about 1.3.
It is still 3.7 for circles about three times larger. [Details](active-motion.md#circling-swimmers).

![Circling swimmers](../results/circling_swimmers.png)

With an exit off centre, such swimmers are also sorted by the direction they turn, and the guided rule favours the opposite kind to
push. [Details](active-motion.md#sorting-by-turning-direction).

**It survives crowds, with a smaller gain.** When swimmers are disks that block each other, the gain falls from 7.6 to about 3 as they cover half
of the floor. The exit is not the limit: swimmers that head straight for it would leave about 1.7 times sooner still. [Details](active-motion.md#crowded-swimmers).

**The guiding wall has to reach the corners,** which turn back swimmers that slide the wrong way. Two one-way ridges near the exit do the same
and shorten the escape time by about 20% for single swimmers. [Details](active-motion.md#how-long-the-guiding-wall-must-be).

**In a dense crowd, guided swimmers lose their time in a queue before the exit wall,** not at the exit. A better exit wall could save only
10 to 14% there. [Details](active-motion.md#what-holds-guided-swimmers-back).

![Crowded swimmers](../results/crowded_swimmers.png)

## How far to trust it

- **Agreement with theory and published work.** The simulation reproduces formulas for
  escape by plain diffusion in the box and the circle. In the circle, push is fastest at
  a persistence length `v / Dr` of 1.88 radii, close to the published estimate of 2, and swimmers
  that line up take 4.12 ± 0.05, against 4.09 from Angelani (2024).
- **Robustness.** The pattern is the same with half-size steps and other random seeds, and in
  the box at half and double the speed. Step size changes escape times by up to about
  20% in the box, far less than the gains reported. In crowds it is up to 36% for the slowest rules and 27% for the guided one, so those
  gains are less certain.
- **Idealised walls.** The gain needs swimmers that keep pushing on the exit wall. Algae tend to
  leave walls at 30° to 50°, and many bacteria line up with them, so they would gain little or
  less, unless their leaving angles are widely scattered. The guided rule also assumes that one chamber can have two kinds of wall, which
  we have not tried to design.
- **Left out.** Fluid flow, friction and sticking between swimmers, shapes other than disks, and three
  dimensions.
- **Explanation only partly tested.** Guided times grow with the length of the wall, as
  sliding along it should give, but they grow nearly as fast with the depth of the chamber.

The code, simulations and text were produced with an AI assistant (Claude). The
derivations below have not been checked independently.

## What is known, and what may be new

| Finding | Status |
| --- | --- |
| Walls guide swimmers to openings | Known: Khatami and others (2016), Caprini and others (2019), Souzy and others (2022) |
| Walls trap slow turners, so one turning rate is best | Known: Debnath and others (2021), Angelani (2024) |
| The best rate depends on the wall rule, and lining up gives fast escape from a circle | Known: Angelani (2024) |
| In a box, a different rule for the exit wall gives a much faster escape | Not found |
| With little diffusion, this gain needs a flat wall around the exit, because lined-up swimmers slide past an exit in it | Not found, but wall curvature is known to matter for finding openings in a maze (Khatami and others, 2016) |
| Swimmers that circle escape fastest from a circular chamber at one circling rate | Known: Upadhyaya and Akella (2024) |
| In a box, circling removes most of the gain | Not found |
| An exit off centre sorts circling swimmers by direction, and the wall rule decides which kind leaves first | Not found. Sorting them with obstacles is known: Mijalkov and Volpe (2013) |
| In a circle, a best length of guiding wall when swimmers push | Not found |
| Slow turners in a circle take longer than the published formula, because they lag behind their heading | The general formula is known: Hagan and others (1989), for particles driven by noise with a short memory. Its use for swimmers in a circle was not found |

The search covered openly available papers and did not follow every citation, so "not
found" does not mean new. Full details are in the [references](references.md#self-propelled-particles).

## Questions for a reader who knows the field

1. Is the guided effect in a box already known, perhaps under another name?
2. Is the [lag correction](active-motion.md#against-published-results) sound? It uses the
   Milne length of a particle with inertia, and gives 368 where the simulation gives
   366 ± 9 and the published formula 322.
3. Is there a slip of `ln(pi)` in equation 8 of Debnath and others? The
   [check](active-motion.md#against-published-results) suggests so.
4. Could a real chamber have walls that some swimmers slide along and others that turn them away?

## Reproducing the figures

```sh
uv sync
uv run python -m cases.example_paths
uv run python -m cases.guided_escape
uv run python -m cases.chamber_size
uv run python -m cases.circular_chamber
uv run python -m cases.wall_angles
uv run python -m cases.guided_checks
uv run python -m cases.box_to_circle
uv run python -m cases.imperfect_walls
uv run python -m cases.circling_swimmers
uv run python -m cases.sorting_swimmers
uv run python -m cases.crowded_swimmers
uv run python -m cases.guide_length
uv run python -m cases.crowd_delays
```

Each takes up to about 90 seconds, except `guided_checks`, `box_to_circle`, `crowded_swimmers` and `crowd_delays` (two to five minutes), and all use fixed random seeds. The data are in
[`results/`](../results).

---

[Home](../README.md) | Details: [Active motion](active-motion.md) | [References](references.md)
