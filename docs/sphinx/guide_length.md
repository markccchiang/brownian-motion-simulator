# How long the guiding wall must be

**Question.** In a crowd, guided swimmers line the whole exit wall. In [](crowded_swimmers.md), swimmers that head straight for the exit leave much sooner. Would it be better if
the wall held swimmers only near the exit?

## Model

Swimmers are disks of radius $R=0.1$ with a run length of 100, as in [](crowded_swimmers.md). The exit wall is 4 long, with the exit in the middle. Two things change:

- **The length $g$ of the guiding wall.** Swimmers push on the exit wall within $g/2$ of its middle. Beyond that they leave it at 45°, as they do all other walls.
- **Ridges.** Two ridges across the exit wall, a distance $h$ apart, turn back swimmers that move away from the exit. Swimmers can pass them towards it. A ridge acts on swimmers whose
  centre is within one diameter of the wall.

## Theory: what the corners do

A swimmer that pushes on the exit wall slides towards the exit or away from it. Take one that slides up, away from the exit, with the heading $\mathbf e=(e_x,e_y)$, where $e_x<0$ points into the wall
and $e_y>0$. What happens next depends on where the guiding wall ends. The rule for leaving at 45° is {eq}`eq-leave` in [](wall_angles.md).

**The guiding wall reaches the corner.** The swimmer hits the top wall, which points it away from there with $\mathbf n=(0,-1)$ and keeps its direction along that wall:

$$
\mathbf e\to\tfrac1{\sqrt2}\,(-1,\,-1) .
$$ (eq-corner)

It still points into the exit wall, but now it slides *down*, back towards the exit. So a swimmer that went the wrong way gets a second chance.

**The guiding wall ends before the corner.** The swimmer hits the exit wall where it does not guide. There $\mathbf n=(1,0)$, and

$$
\mathbf e\to\tfrac1{\sqrt2}\,(1,\,1) .
$$ (eq-lost)

It leaves for the middle of the chamber, and has to find the guiding wall again.

A ridge does the same as the corner. If this explanation is right, ridges at the ends of a short guiding wall should bring back most of the speed.

## Result

![How long the guiding wall must be](../../results/guide_length.png)

$vT$ for a guiding wall of length $g$, without ridges and with ridges at its ends ($h=g$):

| $g$ | Alone | With ridges | 50% covered | With ridges |
| --- | --- | --- | --- | --- |
| 0.8 | 66.1 ± 2.3 | 31.7 ± 0.8 | 52.2 ± 5.3 | 37.5 ± 2.5 |
| 2 | 30.5 ± 1.1 | 14.6 ± 0.3 | 28.3 ± 0.7 | 23.0 ± 0.9 |
| 3 | 20.3 ± 0.6 | 10.7 ± 0.1 | 19.1 ± 1.0 | 14.1 ± 0.4 |
| 4 (the whole wall) | 8.9 ± 0.1 | | 13.3 ± 0.3 | |

- **A shorter guiding wall is slower,** alone and in a crowd. The idea behind this study was wrong.
- **The corners matter.** Leaving out the last 0.5 at each end more than doubles the time for single swimmers. Ridges at the new ends bring most of that back, as {eq}`eq-corner` suggests.
- **Ridges on the full wall are faster still.** With $h=1.2$, $vT$ falls from 8.9 ± 0.1 to 6.9 ± 0.1 alone, and from 11.1 ± 0.3 to 9.4 ± 0.2 at 20% covered. Any distance from 0.6 to 2 does nearly as well.
- **In a dense crowd they help little, if at all.** At 50% it is 12.0 ± 0.2 instead of 13.3 ± 0.3, but with half the step there was no clear gain.

**What is left open.** Swimmers that head straight for the exit take 4.4 at 20% and 7.7 at 50%. So most of the difference in a crowd has another cause, which this study does not find.

**How exact this is.** With half the step and another seed, times changed by up to 11% alone. At 20% covered most changed by less than 10%, and some of the longer ones by up to 32%. At 50% they were up to 37% longer, or 40% shorter
for the shortest guiding wall, where few swimmers leave. The ridges are ideal: no swimmer passes them the wrong way close to the wall.

One-way barriers are known. [Galajda and others](#ref-galajda) used a wall of funnels to gather swimming bacteria on one side. We have not found ridges on a guiding wall studied, but the search was short.

## Run it

```sh
uv run python -m cases.guide_length
```

Code: {src}`cases/guide_length.py`.
