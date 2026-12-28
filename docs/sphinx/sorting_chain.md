# Better sorting

**Question.** In [](sorting_swimmers.md) one box sorts swimmers by the direction they turn, but only roughly. How clean does it get with several boxes in a row, or with two exits?

## Model

Swimmers, walls and exits are those of [](sorting_swimmers.md). A swimmer that leaves a box goes on into the next one, which is the same. It enters through a door in the right wall, at the height at which it left and with
the heading it had, and cannot come back. Only the first box starts evenly filled, with equal numbers of both kinds. Two designs are studied:

- **One exit per box,** at the height $c$ above the middle. The mixture is sorted by *time*.
- **Two exits per box,** at $c$ and $-c$. The mixture is sorted by *exit*. Each exit leads to its own row of boxes.

## Theory

**One exit: times add up.** The time to get through $n$ boxes is the sum of $n$ times. If each has the mean $m$ and the standard deviation $s$, and they are nearly independent,

$$
\langle t_n\rangle=nm,\qquad \sigma_n=\sqrt n\,s .
$$

The means of the two kinds move apart as $n$, but the spread of each grows only as $\sqrt n$:

$$
\frac{\langle t_n\rangle_\text{slow}-\langle t_n\rangle_\text{fast}}{\sigma_n}\propto\sqrt n .
$$ (eq-resolution)

So with enough boxes the two kinds come out one after the other, as in chromatography. The price is a time that grows as $n$. No swimmers are lost.

**The alternative: spread them out again.** Suppose that one stops after each box, takes those that are out, and spreads them evenly in a new box. If the shares $F$ and $S$ of the two kinds get out each time, the ratio of their numbers is

$$
\frac{P_\text{out}}{1-P_\text{out}}=\left(\frac FS\right)^n ,
$$ (eq-spread-again)

but only the share $F^n$ of the faster kind is left. For the same final share, each box has to let out more, and sorts less well.

**Two exits: symmetry does the work.** By {eq}`eq-mirror`, if a clockwise swimmer takes the upper exit with probability $g$, a counterclockwise one takes the lower exit with the same probability. All swimmers leave in the end. So with equal numbers, the purity behind each exit is

$$
P_1=g ,
$$

whenever one looks after all have left, without any timing.

**Two exits in a row.** Let a swimmer that enters by the door of its own kind take the right exit again with probability $g'$, and one that enters by the wrong door take the wrong exit again with probability $b'$. If the boxes after the first act alike, the shares that went right every time, or wrong every time, are

$$
G_n=g\,g'^{\,n-1},\qquad B_n=(1-g)\,b'^{\,n-1},\qquad P_n=\frac{G_n}{G_n+B_n} .
$$ (eq-two-exits)

$G_n$ is also the share of each kind that is kept.

## Result

![Better sorting](../../results/sorting_chain.png)

One exit. $P_\text{out}$ once half of the faster kind is through all boxes. The run length is 25:

| Rule | $c$ | $a$ | 1 box | 2 boxes | 3 boxes |
| --- | --- | --- | --- | --- | --- |
| Push | 1 | 2.5 | 65.3% | 80.6% | 89.1% |
| Guided, bounce elsewhere | 1 | 1 | 76.1% | 97.4% | 99.8% |
| Guided, bounce elsewhere | 1.8 | 1 | 88.5% | 99.7% | above 99.9% |

Two exits:

| Rule | $c$ | $a$ | $P_1$ | $P_2$ | $P_3$ | $G_2$ |
| --- | --- | --- | --- | --- | --- | --- |
| Guided, bounce elsewhere | 1.8 | 1 | 90.2% | 99.4% | above 99.9% | 88% |
| Guided, bounce elsewhere | 1 | 1 | 81.3% | 98.6% | 99.9% | 77% |
| Push | 1 | 2.5 | 82.5% | 97.2% | 99.7% | 72% |
| Lines up | 1 | 2.5 | 71.5% | 85.2% | 93.1% | 50% |
| Bounce | 1.8 | 1 | 55.5% | 68.3% | 79.7% | 38% |

- **A second box makes the sorting clean,** with one exit or with two.
- **A row is better than spreading the swimmers out again.** For the guided rule with $c=1$, {eq}`eq-spread-again` gives 91.8% after two boxes, against 97.4%. In a row, all enter the next box opposite its exit, so none starts next to it.
- **Two exits need no timing,** and could sort all the time. With one exit the slower kind follows sooner or later.
- **The boxes after the first act alike.** For the first row of the table, $g'=0.979$ and $b'=0.054$ in the second box. {eq}`eq-two-exits` then gives $G_3=86.5\%$ and $B_3=0.028\%$, and the simulation 86.6% and 0.031%, with an error of 0.014%.
- **Small circles sort best.** With exits in the corners, $P_2$ is above 98% for $a$ from 0.25 to 1.5, but 94% at $a=2$ and 79% at $a=4$.

With half the step and another seed, the purities with the guided rule changed by less than 2 points and the others by up to 3. Run lengths of 10 and 100 gave the same pattern, with $P_2=99.1\%$ and $99.7\%$ for the first row of the second table. In that row, $P_2$ is a little low by chance: 16 more runs gave 99.58% ± 0.01%.

Swimmers do not meet here. [](sorting_crowd.md) lets them collide.

Doors that work only one way are assumed. [](sorting_leaks.md) finds that plain holes work as well. Rows of funnels do something like it for bacteria ([Galajda and others](#ref-galajda)). Sorting in several steps has been done in experiments: [Hulme and others](#ref-hulme) sorted bacteria by length at
three junctions in a row. We have not found it for swimmers that circle in opposite directions, but the search was short.

## Run it

```sh
uv run python -m cases.sorting_chain
```

Code: {src}`cases/sorting_chain.py`.
