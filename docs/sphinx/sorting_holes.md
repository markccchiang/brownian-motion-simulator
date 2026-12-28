# Leaky doors in a crowd

**Question.** In [](sorting_leaks.md), a closed device of three boxes joined by plain holes sorts swimmers by itself if the walls let them slide. Does it still work when the swimmers block and push each other?

## Model

**Device.** A middle box has two holes of width $w=0.4$ at the heights $c$ and $-c$. Each leads to a box that collects one kind. Nobody is taken away. The wall with the holes has the rule of the exit wall for swimmers in the middle box. In the collecting boxes, that rule holds for the wall opposite the hole, as in [](sorting_leaks.md).

**Swimmers** are disks of radius $R=0.1$ that turn at the rate $\pm v/a$, half of them each way. $N$ of them cover the share

$$
\phi=\frac{N\pi R^2}{3A}
$$ (eq-holes-coverage)

of the floor of the three boxes, each of area $A$. The run length is 25.

**Collisions.** Swimmers in the same box collide, and so do those on two sides of a hole if the line between them goes through it. If two are at a distance $r<2R$ after a step, they have crossed the line of contact by $2R-r$. They are moved apart along the line between them, to the distance

$$
r'=2R+(2R-r)=4R-r ,
$$ (eq-holes-mirror)

each by half of the way. This mirrors the path at the contact, just as steps are mirrored at walls. [](crowded_swimmers.md) only moves them until they touch, $r'=2R$, which needs smaller steps. Overlaps that are left, or new, are then removed in that way. Collisions do not turn the heading.

## Theory

**Two rates.** As in {eq}`eq-switching` of [](sorting_leaks.md), let $k_a$ be the rate at which a swimmer switches from the box of its kind to the other, and $k_b$ the rate back. If they stay the same, the purity $P$ goes to $P_\infty=k_b/(k_a+k_b)$, and from any start $P_0$

$$
P(t)=P_\infty+(P_0-P_\infty)\,e^{-(k_a+k_b)t} .
$$ (eq-holes-approach)

In a crowd the rates depend on how full the boxes are and with whom, so this is only a guide.

**Two starts.** A run from mixed swimmers ($P_0=1/2$) comes from below, and one from sorted swimmers ($P_0=1$) from above. If both agree, the device has settled. If not, $P_\infty$ is expected to lie between them. The results are averages of the two, over the last 40% of the runs.

**How much is sorted.** If a share $k$ of each kind is in its own box and $o$ in the other one, a device of $N$ swimmers holds

$$
I=N\,(k+o)\,\bigl[1-H(P)\bigr],\qquad P=\frac{k}{k+o}
$$ (eq-holes-bits)

bits of sorting, with the entropy $H$ of [](sorting_cost.md). $N$ grows with $\phi$ and $P$ falls, so there can be a best $\phi$.

## Result

![Leaky doors in a crowd](../../results/sorting_holes.png)

**Push,** $c=1$, $a=2.5$, after each has swum 600:

| $\phi$ | $P$ | $k+o$ | $1000\,k_a/v$ | $1000\,k_b/v$ | $k_b/(k_a+k_b)$ | $I$ |
| --- | --- | --- | --- | --- | --- | --- |
| Don't meet | 99.2% ± 0.2% | 88% | 0.2 | 21 | 99% | |
| 0.1 | 98.0% ± 0.6% | 83% | 0.4 | 14 | 97% | 81 |
| 0.2 | 95.8% ± 0.8% | 78% | 0.4 | 8.4 | 95% | 133 |
| 0.3 | 92.5% ± 1.2% | 73% | 0.4 | 4.8 | 93% | 155 |
| 0.4 | 86.1% ± 1.4% | 69% | 0.4 | 2.5 | 87% | 132 |
| 0.5 | 76.6% ± 1.5% | 67% | 0.4 | 1.3 | 77% | 82 |

- **Plain holes still sort, but less cleanly.** Mixed and sorted swimmers end up at the same purity.
- **A crowd slows the corrections.** From $\phi=0.1$ to 0.5, $k_a$ hardly changes, while $k_b$ falls tenfold.
- **About $\phi=0.3$ sorts the most,** by {eq}`eq-holes-bits`.

**Which collisions matter,** push, $\phi=0.5$:

| Swimmers collide with | $P$ | $1000\,k_a/v$ | $1000\,k_b/v$ |
| --- | --- | --- | --- |
| All | 76.6% ± 1.5% | 0.4 | 1.3 |
| All, but not through holes | 76.4% ± 1.5% | 0.5 | 1.7 |
| Only their own kind | 89.3% ± 1.1% | 1.0 | 4.7 |
| Only the other kind | 97.4% ± 0.5% | 0.1 | 5.9 |

- **Collisions with the own kind do more harm.** The likely reason is that the right box is full of their own kind, which presses them out: $k_a$ is ten times as large as with the other kind only.
- **Blocked holes are not the cause.** Holes of 0.25 and 0.6 also give the same purity at $\phi=0.3$, 92.6% and 93.1%.
- **Collisions alone do not sort.** With walls that bounce, $P$ is 50.5% to 51.2%.

**Guided, bounce elsewhere,** $c=1.8$, $a=1$. $P$ after a distance of 600 and 2400:

| $\phi$ | Mixed, 600 | Mixed, 2400 | Sorted, 600 | Sorted, 2400 | $1000\,k_a/v$ | $1000\,k_b/v$ |
| --- | --- | --- | --- | --- | --- | --- |
| Don't meet | 67% | 69% | 94% | 87% | 0.06 | 0.20 |
| 0.3 | 74% | 86% | 98% | 95% | 0.04 | 0.50 |
| 0.5 | 69% | 84% | 99% | 98% | 0.01 | 0.56 |

- **A crowd helps the guided rule.** It raises $k_b$ and lowers $k_a$, the opposite of push.
- **At $\phi=0.5$ guided walls end up cleaner than push,** since both starts are above 77% and move towards each other. This takes a long time: by {eq}`eq-holes-approach`, the difference falls by a factor $e$ over a distance of about 1800.
- **At $\phi=0.3$ it is open.** The range includes the 92.5% of push.

**How exact this is.** With half the step and other seeds, push gave 74.8% and 76.2% at $\phi=0.5$, 91.7% at 0.3 and 97.7% at 0.1. The guided rule at $\phi=0.5$ gave 70.5% from mixed and 98.6% from sorted after a distance of 600, instead of 69.2% and 98.7%. Five pairs of runs with other seeds scattered by 1.4 points at $\phi=0.5$, as the errors say. With run lengths of 10 and 100, push gave 89.7% and 95.3% at $\phi=0.3$.

**What is left open.** Why a crowd keeps guided swimmers in the right box is only partly explained, in [](sorting_why.md), and their final purity is only known as a range. A crowded run has one to three devices, so small effects would not be seen. Swimmers do not stick, turn each other or stir the fluid.

We have not found this elsewhere, but the search was short. [Wan and others](#ref-wan) saw that denser bacteria clog barriers that concentrate them. [Ai and others](#ref-ai-demixing) found that the two kinds can separate by themselves when swimmers gather in clusters. The runs with walls that bounce show no sign of that here.

## Run it

```sh
uv run python -m cases.sorting_holes
```

Code: {src}`cases/sorting_holes.py`.
