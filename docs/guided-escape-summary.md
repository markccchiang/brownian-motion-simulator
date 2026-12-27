[Home](../README.md) | Details: [Active motion](active-motion.md) | [References](references.md)

# Walls that guide swimmers to the exit

*Research summary, draft of December 2026. Not peer reviewed.*

**Self-propelled particles leave a box much sooner if they push along the wall with the exit but are turned away by the
other walls.** In simulations with the exit in the middle of a wall, this was about 3.5 to 7 times faster than the best rule we
tried that treats all walls alike, for exits up to a fifth of the wall. We have not found this combination in published
work and would like to know if it is known.

## Question

Bacteria, algae and self-driven colloids swim steadily while their heading turns at random. When they meet a wall, many
keep pushing against it and slide along it. This has two known effects on how soon they find a way out:

- **Walls guide.** A swimmer that slides along the wall with the exit in it comes to the exit.
- **Walls trap.** A swimmer that pushes against any other wall stays there until its heading turns.

Can a chamber keep the first effect and lose the second?

## Model

Each swimmer moves at speed `v`, its heading diffuses at a turning rate `Dr`, and it also diffuses with constant `D`. The box is 3 deep and
4 high, with an exit 0.4 wide in the middle of a long side. Here `v = 0.08` and `D = 0.005`, so swimming outweighs diffusion
over the size of the box (`v * depth / D = 48`). Swimmers start spread evenly and do not affect each other, unless stated otherwise. The wall rules are:

- **Push:** all walls stop a swimmer but leave its heading unchanged.
- **Bounce:** all walls turn a swimmer away, at the mirrored angle.
- **Line up:** all walls turn a swimmer parallel to them.
- **Guided:** the wall with the exit acts as in push. The others turn swimmers away, at the mirrored angle or at 45°.

![One example path for each rule](../results/example_paths.png)

*One simulated swimmer per rule, with the same start and heading. Each was picked from 40 because its escape time is
close to the mean for its rule.*

## Main result

Mean escape times for slow turners (`Dr = 0.005`), with the mirrored angle for the guided rule:

| Exit width | Push | Bounce | Guided |
| --- | --- | --- | --- |
| 0.1 | 1555 ± 33 | 2274 ± 46 | **209 ± 4** |
| 0.4 | 1252 ± 27 | 832 ± 17 | **153 ± 2** |
| 1.6 | 907 ± 20 | 211 ± 4 | **101 ± 2** |

Push does better at faster turning rates. If each rule may use its best of four rates, the guided rule is still 4.2, 3.9 and 2.1 times
faster than the better of the other two. It was the fastest at [every exit width](active-motion.md#guided-escape-and-gate-width) and in
[every size of box](active-motion.md#chamber-size-and-shape) tried.

![Escape time against exit width](../results/guided_escape.png)

## When the gain survives

The gain is the shortest mean time of push, bounce and line up, divided by that of the guided rule. Each rule uses its best run length `v / Dr` of
those tried.

| Case | Gain, others mirror | Gain, others at 45° |
| --- | --- | --- |
| [Standard box](active-motion.md#checks-on-the-guided-rule) | 3.8 | 5.6 |
| The same, [without the step size error](active-motion.md#without-the-step-size-error) | 3.5 | 5.4 |
| Swimmers with a size, 8 times faster, or with sudden tumbles | 4.0 to 4.5 | 6.4 to 6.9 |
| Exit halfway to the corner | 2.8 | 4.0 |
| The same, without the step size error | 2.2 | 3.3 |
| Exit in the corner | 1.2 | 2.0 |
| [Exit wall turns away 40% of its visitors](active-motion.md#imperfect-walls) | not run | 3.9 |
| Other walls trap 5% of their visitors | not run | 3.4 |
| [Swimmers go round in circles](active-motion.md#circling-swimmers) about as large as the box | 1.3 | 1.2 |
| [A crowd](crowds.md#crowded-swimmers) of disks that covers half of the floor | 2.6 | 3.3 |

- **The exit wall has to hold swimmers, and the others must not.** If swimmers leave the exit wall at 30° or more, the gain is
  [gone](active-motion.md#walls-between-push-and-bounce).
- **It needs a flat exit wall.** In a circle, swimmers that line up with the whole wall do better than any guided rule tried, because the curved
  wall leads them to the exit. On a flat wall they drift off and [slide past it](active-motion.md#from-box-to-circle).

## How far to trust it

- **Agreement with theory and published work.** The simulation reproduces formulas for escape by plain diffusion. In a circle, push is fastest at a
  persistence length of 1.88 radii, close to the published estimate of 2, and swimmers that line up take 4.12 ± 0.05, against 4.09 from Angelani (2024).
- **Step size.** Smaller steps change most escape times in the box by up to about 20%, one by 36%, and in crowds by up to 36%. The gains checked changed by up to 23%, and the pattern stayed the same. Steps were
  [continued to 0](active-motion.md#without-the-step-size-error) for three exit positions. This lowers the gains by about 10% in the standard box, by about a fifth to a quarter with the exit halfway to the corner, and hardly in the corner. The other rows of the table were not corrected.
- **Idealised walls.** Algae tend to leave walls at 30° to 50°, and many bacteria line up with them, so they would gain little. The guided rule also needs
  two kinds of wall in one chamber, which we have not tried to design.
- **Left out.** Fluid flow, friction and sticking between swimmers, shapes other than disks, and three dimensions.

The code, simulations and text were produced with an AI assistant (Claude) and have not been checked independently.

## What is known

That walls guide swimmers to openings is known (Khatami and others, 2016; Caprini and others, 2019; Souzy and others, 2022). So is
that they trap slow turners, and that the best turning rate depends on the wall rule (Debnath and others, 2021; Angelani, 2024). We have not found a
comparison in which the wall with the exit follows one rule and the other walls another. The search covered openly available
papers and did not follow every citation, so this does not prove that it is new. The [comparison with published work](active-motion.md#comparison-with-published-work) lists all
findings, and the [references](references.md#self-propelled-particles) give full details.

## Questions for a reader who knows the field

1. Is the guided effect in a box already known, perhaps under another name?
2. Could a real chamber have walls that some swimmers slide along and others that turn them away?
3. For slow turners that push in a circle, is our [correction](active-motion.md#against-published-results) for the swimmer's lag behind its heading sound? It
   gives 368 where the simulation gives 366 ± 9 and the published formula 322.
4. Is there a slip of `ln(pi)` in equation 8 of Debnath and others? The same section suggests so.

To repeat the results, see [how to run the studies](studies.md#running-a-study). The first figure comes from `uv run python -m cases.example_paths`. The data are in [`results/`](../results).

---

[Home](../README.md) | Details: [Active motion](active-motion.md) | [References](references.md)
