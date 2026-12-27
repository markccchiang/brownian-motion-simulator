[Home](../README.md) | Previous: [Active motion](active-motion.md) | Next: [Sorting](sorting.md)

# Crowds

Swimmers that block each other on their way out, and what would help them. The wall rules are explained [here](active-motion.md#the-wall-rules).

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

---

[Home](../README.md) | Previous: [Active motion](active-motion.md) | Next: [Sorting](sorting.md)
