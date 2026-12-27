# Sorting by turning direction

**Question.** Some swimmers circle to the left and others to the right. Can a plain box separate them, just by where its exit is?

## Model

Swimmers follow {eq}`eq-circling` in [](circling_swimmers.md) with $\omega=+v/a$ (counterclockwise) or $\omega=-v/a$ (clockwise). The exit is on
the left wall, with its centre a height $c$ above the middle.

**An exit in the middle cannot sort.** Mirroring the box from top to bottom changes $\omega$ to $-\omega$ and $c$ to $-c$, and leaves
everything else as it was. So the mean escape times satisfy

$$
T(\omega,c)=T(-\omega,-c),
$$ (eq-mirror)

and for $c=0$ both kinds take equally long. An exit off centre breaks this symmetry.

## Theory: push on all walls

In [](circling_swimmers.md) we saw that, without noise, a circling swimmer with $a>L/2$ goes around the box and leaves each wall at a distance $a$ from the corner
it came from. The exit wall has the height $L=4$, and the exit the width $w$.

- Counterclockwise swimmers come *down* the exit wall from the upper corner. The near edge of the exit is at the distance
  $L/2-c-w/2$.
- Clockwise swimmers come *up* from the lower corner. The near edge is at $L/2+c-w/2$.

A swimmer gets out if it is still on the wall at the near edge. So only the counterclockwise kind gets out on its rounds if

$$
\frac L2<a<\frac L2+c-\frac w2 .
$$ (eq-window)

For $c=1$ and $w=0.4$ this is $2<a<2.8$. The tests confirm it with almost no noise: at $a=2.4$ all counterclockwise swimmers leave, but no clockwise ones after
the first two laps. At $a=3.2$ both do. Noise blurs this, but the preference stays.

## Theory: guided rule

**Pushing on a flat wall moves no one along it on average.** The wall only stops the motion into it. The motion along it is
that of a free swimmer, and a free circle comes back to where it began:

$$
\Delta y=\int_0^{2\pi/\omega}v\sin(\theta_0+\omega t)\,\mathrm dt=0 .
$$ (eq-no-drift)

So what happens at the ends of the exit wall decides. A counterclockwise swimmer that pushes on the left wall turns from heading up to
heading down, and leaves the wall heading down.

- **Lower corner.** The bottom wall bounces it, and it heads up. Circling counterclockwise turns "up" into "left", back to the exit
  wall. It comes down again, and is caught in the corner.
- **Upper corner.** A swimmer that heads up is bounced by the top wall and heads down. Circling turns "down" into "right", away from the
  exit wall. It is not caught.

For clockwise swimmers, up and down change places, by {eq}`eq-mirror`. With the exit near the upper corner, they gather next to it, and
the counterclockwise ones far from it. This is the opposite of push.

The simulation confirms this. With the exit closed and $a=1$, 40% of the counterclockwise swimmers were in the lower $1\times1$ corner at the exit wall and
2% in the upper one. Evenly spread, it would be $1/12=8.3\%$ each. Under push and bounce it was 6 to 8% in both.

## How pure is the result?

Start with equal numbers, and let $F(t)$ and $S(t)$ be the shares of the faster and the slower kind that have left. The faster
kind's share outside, and the slower kind's share inside, are

$$
P_\text{out}=\frac{F}{F+S},\qquad P_\text{in}=\frac{1-S}{(1-F)+(1-S)} .
$$ (eq-purity)

## Result

![Sorting by turning direction](../../results/sorting_swimmers.png)

Exit at $c=1$, unless stated otherwise. The run length is 25 for all.

| Rule | $a$ | $vT$, counterclockwise | $vT$, clockwise | $P_\text{out}$ at $F=0.5$ | $P_\text{in}$ at $F=0.9$ |
| --- | --- | --- | --- | --- | --- |
| Push | 2.5 | 14.8 | 39.3 | 66% | 83% |
| Bounce | 1 | 60.8 | 60.9 | 49% | 51% |
| Lines up | 2.5 | 27.5 | 86.5 | 70% | 83% |
| Guided, bounce elsewhere | 1 | 94.2 | 16.6 | 78% | 87% |
| The same, exit in the corner ($c=1.8$) | 1 | 434 | 24.2 | 88% | 90% |

- **A plain box can sort**, and its walls decide which kind leaves first.
- **The guided rule sorts best for small circles**, and better the closer the exit is to the corner.
- **Sorting is far from clean.** Mean times that differ sixfold give 78% outside, because slower swimmers that start near the exit leave early.
  What stays inside gets purer with time. [](sorting_chain.md) does much better.

Half the step and another seed changed the times by up to 16%, the ratios by up to 14%, $P_\text{out}$ by up to 4 points and $P_\text{in}$ by up to 8. Run lengths of
10 and 100 gave the same pattern.

Sorting circling swimmers is not new: [Mijalkov and Volpe](#ref-mijalkov), [Reichhardt and Olson Reichhardt](#ref-reichhardt) and [Ai and others](#ref-ai)
did it in simulations with obstacles of special shapes or arrangements. We have not found it done with the position of an exit and the wall rule.

## Run it

```sh
uv run python -m cases.sorting_swimmers
```

Code: {src}`cases/sorting_swimmers.py`.
