# Sorting with leaky doors

**Question.** The sorters of [](sorting_chain.md) have doors that let nobody back. How much leaking can they stand?

## Model

Boxes with two exits at the heights $c$ and $-c$, as in [](sorting_chain.md). Swimmers do not meet. Each exit, of width $w=0.4$, leads through a door in the right wall of the next box. On the way back, this door is a hole of width $w_b\le w$ with the same centre. The leak is

$$
\lambda=\frac{w_b}{w},
$$ (eq-leak)

so $\lambda=0$ is a one-way door and $\lambda=1$ a plain hole. A chance to slip back *per hit* would not do: with smaller steps, diffusion makes more hits. The width of a hole does not have this problem.

A swimmer that goes back into the first box can take either exit next. Two devices are studied:

- **Open:** swimmers are taken away at the end of a row, or where they leave a later box by the wrong exit.
- **Closed:** a middle box with one collecting box behind each exit. Nobody is taken away.

**A rough value.** [Galajda and others](#ref-galajda) found three times as many bacteria behind a wall of funnels as in front of it. If swimmers are spread evenly on each side, with the densities $n_1$ and $n_2$, the flows through the two ways balance when $n_1w=n_2w_b$, so $\lambda=n_1/n_2\approx1/3$.

## Theory of the closed device

**Two rates.** Consider swimmers of one kind. Let $k_a$ be the rate at which one switches from the collecting box of its kind to the other, and $k_b$ the rate back. If few are in the middle, the share $P$ in the right box changes as

$$
\frac{dP}{dt}=k_b\,(1-P)-k_a\,P .
$$ (eq-switching)

It settles at

$$
P_\infty=\frac{k_b}{k_a+k_b},
$$ (eq-settled)

and the difference from it decays as $e^{-(k_a+k_b)t}$. So where the purity ends up has nothing to do with how well the middle box sorted in the first place. By symmetry, $P$ is also the purity of the swimmers in each collecting box.

**A case without sorting.** Let all walls bounce, with no diffusion and plain holes. Bouncing, turning and swimming all leave an even spread with all headings alike as it is. So it is a steady state: each of the three boxes holds a third of each kind, and $P=1/2$. Sorting through plain holes needs walls that swimmers slide along.
With diffusion this is not exact, because walls do not turn swimmers that are knocked against them while they head away. Then 52% are in one collecting box and 48% in the other, for $a=2.5$ and $c=1$.

## Result

![Sorting with leaky doors](../../results/sorting_leaks.png)

**Open device,** two boxes, a run length of 25. $T_2$ is the mean time of those that come out right:

| Rule | $c$ | $a$ | $P_2$, $\lambda=0$ | $\lambda=0.25$ | $\lambda=1$ | $vT_2$, $\lambda=0$ | $\lambda=1$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Guided, bounce elsewhere | 1.8 | 1 | 99.6% | 99.6% | 99.6% | 31.4 | 36.4 |
| Guided, bounce elsewhere | 1 | 1 | 98.3% | 98.2% | 98.4% | 23.5 | 25.9 |
| Push | 1 | 2.5 | 97.3% | 98.0% | 99.0% | 30.9 | 40.8 |

- **One-way doors are not needed.** Even plain holes sort as well or better. They cost 10 to 32% more time.
- **Push gains,** because leaks give a second chance. With $\lambda=1$, 68% of those that first took the wrong exit still come out at the right end. With the guided rule it is 10% for $c=1.8$ and 15% for $c=1$.

**Closed device,** purity after each has swum 100 and 1000. The last column is {eq}`eq-settled` with measured rates:

| Rule | $c$ | $a$ | $\lambda$ | 100 | 1000 | $1000\,k_a/v$ | $1000\,k_b/v$ | $P_\infty$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Guided, bounce elsewhere | 1.8 | 1 | 0.25 | 89.9% | 86.7% | 0.05 | 0.09 | 63% |
| Guided, bounce elsewhere | 1.8 | 1 | 1 | 89.3% | 76.6% | 0.26 | 0.55 | 67% |
| Guided, bounce elsewhere | 1 | 1 | 0.25 | 80.0% | 62.2% | 0.38 | 0.26 | 40% |
| Guided, bounce elsewhere | 1 | 1 | 1 | 72.9% | 41.9% | 1.83 | 1.20 | 40% |
| Push | 1 | 2.5 | 0.25 | 97.8% | 99.2% | 0.12 | 16.2 | 99% |
| Push | 1 | 2.5 | 1 | 99.1% | 99.2% | 0.26 | 25.2 | 99% |

- **Push walls sort by themselves.** With plain holes, $k_b$ is about 100 times $k_a$. The device reaches 99% and stays there, with about 85% of the swimmers in the collecting boxes and the rest in the middle.
- **With the guided rule, leaks undo the sorting,** and for $c=1$ in the end more than half are in the wrong box. Such a device has to be emptied in time. With $c=1.8$ this is easy: after a distance of 100, it is still as pure as with one-way doors, within 1 point.
- **It works for a range of circles.** With push and $\lambda=1$, the purity after 1000 is 75% for $a=0.5$, 96% for 1, 98.9% for 1.5, 99.4% for 2, 98.3% for 4 and 97.9% for 8.

**How exact this is.** With half the step and another seed, $P_2$ changed by up to 0.3 points, and times were up to 8% shorter. In the closed device the purity changed by up to 0.3 points with push, and by up to 3 with the guided rule.
The rates are found by looking at the swimmers after every distance of 25, which misses some quick switches. Looking twice as often, in the run with half the step, gave $1000\,k_b/v=35$ instead of 25 for push with plain holes, but the same $P_\infty$. With run lengths of 10 and 100, $P_2$ for plain holes was 96.6 to 99.7%, and the closed device with push gave 97.9% and 99.5%.

**What is left open.** The rates $k_a$ and $k_b$ are measured, not derived, so why push corrects mistakes and the guided rule does not is not explained. Swimmers do not meet here. In a crowd ([](sorting_crowd.md)), pressure would push some of them through the holes, which was not tested.

We have not found this elsewhere, but the search was short.

## Run it

```sh
uv run python -m cases.sorting_leaks
```

Code: {src}`cases/sorting_leaks.py`.
