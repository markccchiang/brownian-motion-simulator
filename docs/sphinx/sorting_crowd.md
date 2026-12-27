# Sorting in a crowd

**Question.** In [](sorting_chain.md), two boxes with two exits each sort swimmers cleanly by the direction they turn, but the swimmers pass through each other. Does it still work when they block each other?

## Model

Swimmers are disks of radius $R=0.1$ that turn at the rate $\pm v/a$, as in [](sorting_swimmers.md). Collisions push them apart, as in [](crowded_swimmers.md). They do not turn the heading.

**A sorter that runs all the time.** The first box holds $N$ swimmers, half of each kind, which cover the share $\phi$ of its floor {eq}`eq-coverage`. One that leaves is replaced by one of the same kind at a random free place. Each box has exits at the heights
$c$ and $-c$. Each exit of the first box leads to its own row of boxes. A swimmer goes on along its row as long as it takes the same exit again, and is taken out if it takes the other.

**One-way doors.** A swimmer enters the next box at the right wall, at the height at which it left and with the heading it had. A crowd behind the door does not hold it up: it pushes the others aside.

**What is counted.** The first 40% of each run is left out, while the boxes fill. Then the swimmers that leave each box are counted, by kind and exit.

## Theory

**Shares from flows.** Let $J$ be the number of swimmers that leave the first box per unit of time. Once the numbers inside are steady, as many enter each box as leave it. If $J_n^+$ of the right kind and $J_n^-$ of the wrong kind come through $n$ boxes in either row, the shares {eq}`eq-two-exits` of [](sorting_chain.md) are

$$
G_n=\frac{J_n^+}{J},\qquad B_n=\frac{J_n^-}{J},\qquad P_n=\frac{J_n^+}{J_n^++J_n^-} .
$$ (eq-crowd-shares)

$P_n$ is the purity, and $G_n$ the share that is kept.

**How full the later boxes are.** Each of the two second boxes gets $J/2$ swimmers per unit of time. If they stay for the mean time $T_2$, and those in the first box for $T_1$, then by {eq}`eq-little` there are $JT_1$ swimmers in the first box and $JT_2/2$ in a second one. So

$$
\frac{\phi_2}{\phi}=\frac{T_2}{2T_1} .
$$ (eq-second-coverage)

Even if swimmers stayed as long, the second box would be only half as full.

**What a sorter delivers.** While a swimmer swims a distance of 1, the number sorted right is

$$
Q_n=\frac{J\,G_n}{v} .
$$ (eq-delivered)

## Result

![Sorting in a crowd](../../results/sorting_crowd.png)

Guided, bounce elsewhere, with $c=1.8$, $a=1$ and a run length of 25:

| $\phi$ | $P_1$ | $P_2$ | $G_2$ | $\phi_2$ | $Q_2$ |
| --- | --- | --- | --- | --- | --- |
| Don't meet | 93.6% | 99.7% | 92% | | |
| 0.1 | 92.1% | 99.6% | 90% | 0.03 | 1.5 |
| 0.2 | 90.7% | 99.8% | 88% | 0.06 | 3.0 |
| 0.3 | 89.7% | 99.5% | 89% | 0.09 | 4.3 |
| 0.4 | 85.7% | 99.5% | 83% | 0.11 | 4.8 |
| 0.5 | 77.1% | 98.8% | 75% | 0.14 | 5.1 |

The standard errors of $P_2$ are 0.05 to 0.23 points. All options at $\phi=0.5$:

| Rule | $c$ | $a$ | $P_1$ | $P_2$ | $P_3$ | $G_2$ | $Q_2$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Guided, bounce elsewhere | 1.8 | 1 | 77.1% | 98.8% | 99.9% | 75% | 5.1 |
| Guided, bounce elsewhere | 1.8 | 0.5 | 71.7% | 98.2% | above 99.9% | 68% | 4.1 |
| Guided, bounce elsewhere | 1.8 | 2 | 78.0% | 95.4% | 98.9% | 73% | 6.2 |
| Guided, bounce elsewhere | 1 | 1 | 66.3% | 91.7% | 99.4% | 50% | 3.9 |
| Push | 1 | 2.5 | 67.9% | 87.8% | 97.1% | 53% | 5.8 |

- **Two boxes still sort cleanly,** although a crowd spoils the first one.
- **The second box works almost as well as without collisions.** At $\phi=0.5$, the probabilities of {eq}`eq-two-exits` are $g'=0.97$ and $b'=0.04$, against 0.98 and 0.04 without collisions. It is emptier than half of the first box, since $T_2<T_1$ in {eq}`eq-second-coverage`, and all enter on the far side from its exits.
- **What a sorter delivers levels off.** $Q_2$ grows with $\phi$ up to about 0.3, but only by 6% from 0.4 to 0.5.
- **Mainly the number of collisions counts, not with whom.** If swimmers at $\phi=0.5$ collide only with their own kind, $P_1=92.5\%$, and 93.5% if only with the other. That is close to the 91.3% at $\phi=0.25$, where they collide with all, half as many. So the crowd does not spoil the sorting because the two kinds get in each other's way.

**How exact this is.** With half the step and another seed, two boxes with the guided rule and exits in the corners gave the same purity, 98.8% at $\phi=0.5$ and 99.5% at $\phi=0.3$. One box did worse at $\phi=0.5$, with 73.1% instead of 77.1%. With exits at 1 and with push, two boxes gave 90.6% and 84.8%, 1 and 3 points less. Sorters kept up to 5 points less and delivered up to 10% less. A run length of 10 or 100 gives 98.0% and 99.3% for two boxes at $\phi=0.5$.

**What is left out.** All circles have the same size; [](sorting_sizes.md) mixes them. Swimmers do not stick, turn each other or stir the fluid. A crowd behind a door does not block it. The design with one exit, which needs timing, was not tested in a crowd.

We have not found this question answered elsewhere, but the search was short. Related sorters exist. [Teixeira and others](#ref-teixeira) sort fast rollers from slow ones in a row of curved channels, where the crowd itself does the sorting. [Kant and others](#ref-kant) sort grains that turn left from those that turn right,
even single ones, by how they move along walls.

## Run it

```sh
uv run python -m cases.sorting_crowd
```

Code: {src}`cases/sorting_crowd.py`.
