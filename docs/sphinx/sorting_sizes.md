# Sorting circles of mixed sizes

**Question.** In [](sorting_chain.md) and [](sorting_crowd.md), all swimmers swim in circles of the same radius. Real ones differ. How much of the clean sorting is left?

## Model

Boxes with guided walls and two exits in the corners, as in [](sorting_chain.md). Each swimmer has its own radius $a$, which it keeps, so it turns at the rate $\pm v/a$. The logarithm of the radius is normally distributed around that of the median $m$, with the standard deviation $s$:

$$
a=m\,e^{sz},\qquad f(z)=\frac{1}{\sqrt{2\pi}}\,e^{-z^2/2} .
$$ (eq-sizes)

The two kinds have the same distribution. For $s=0.5$, two thirds of the radii lie between $0.6\,m$ and $1.65\,m$. For *E. coli*, [Lauga and others](#ref-lauga) quote radii of 10 to 50 µm from earlier work. If this covers most cells, about $\pm2$ standard deviations, then $4s=\ln5$ and $s\approx0.4$. This is only a rough guess.

In a crowd, a swimmer that leaves the first box is replaced by one with a new random radius.

## Theory: a mixture is an average

Swimmers that do not meet are sorted one by one. Let $G_n(a)$ and $B_n(a)$ be the shares {eq}`eq-two-exits` for swimmers of radius $a$ that took the right exit in each of $n$ boxes, or the wrong one each time. For the mixture they are averages over the sizes,

$$
\bar G_n=\int G_n\!\left(m\,e^{sz}\right)f(z)\,dz,\qquad \bar B_n=\int B_n\!\left(m\,e^{sz}\right)f(z)\,dz ,
$$ (eq-size-average)

and the purity is

$$
\bar P_n=\frac{\bar G_n}{\bar G_n+\bar B_n} .
$$ (eq-size-purity)

So $G_n(a)$ and $B_n(a)$, measured once for single sizes, predict every mixture. Note that $\bar P_n$ is not the average of the purities: swimmers that go astray more often also count for less among those sorted right.

**If the kinds differ in size,** with the radius $a_1$ for one and $a_2$ for the other, the wrong ones behind the exits of the first kind are of the second. The purities there are

$$
P_n^{(1)}=\frac{G_n(a_1)}{G_n(a_1)+B_n(a_2)},\qquad P_n^{(2)}=\frac{G_n(a_2)}{G_n(a_2)+B_n(a_1)} .
$$ (eq-size-kinds)

**In a crowd** swimmers affect each other, and {eq}`eq-size-average` need not hold.

## Result

![Sorting circles of mixed sizes](../../results/sorting_sizes.png)

Swimmers that do not meet, $m=1$. In brackets the prediction of {eq}`eq-size-purity`:

| $s$ | $P_1$ | $P_2$ | $P_3$ | $G_2$ |
| --- | --- | --- | --- | --- |
| 0 | 89.9% (90.5%) | 99.7% (99.6%) | above 99.9% | 88% |
| 0.25 | 89.4% (89.3%) | 99.3% (99.3%) | above 99.9% | 87% |
| 0.5 | 87.3% (87.3%) | 98.5% (98.4%) | 99.7% (99.7%) | 84% |
| 0.75 | 85.0% (85.2%) | 97.1% (97.1%) | 99.2% (99.2%) | 80% |
| 1 | 83.4% (83.2%) | 96.0% (95.8%) | 98.6% (98.6%) | 77% |
| 1.5 | 79.7% (79.6%) | 92.9% (93.3%) | 97.4% (97.4%) | 71% |

- **Moderate differences do little harm.** Up to $s=0.5$, two boxes give 98.5% or more.
- **The prediction holds** within 0.7 points for all ten mixtures simulated, four of them with $m=0.5$ or 2. The standard errors are up to 0.3 points for each mixture, and similar for the single sizes.
- **Wide circles spoil it.** For $s=1$, those with $a>2$ are 24% of the swimmers, but 80% of the wrong ones after two boxes. Their path is nearly straight on the scale of the box, so the walls cannot tell which way they turn.
- **The best box is larger for mixed sizes.** By {eq}`eq-size-purity`, $P_2$ is highest for $m\approx0.7$ if $s=0$, but for $m\approx0.5$ if $s=0.5$ and $m\approx0.4$ if $s=1$. With $m=0.5$, where the box is 8 median radii high, the simulation gives $P_2=99.3\%$ for $s=0.5$ and 97.8% for $s=1$. Swimmers with smaller circles stay longer in each box.
- **If one kind has wider circles,** {eq}`eq-size-kinds` gives $P_2^{(1)}=95.2\%$ and $P_2^{(2)}=99.4\%$ for $a_1=0.5$ and $a_2=2$. The kind with small circles gets the strays of the other.

In a crowd, $P_2$ for $m=1$, with the share $\phi$ of the first box covered:

| $s$ | Don't meet | $\phi=0.3$ | $\phi=0.5$ |
| --- | --- | --- | --- |
| 0 | 99.7% | 99.6% | 98.6% |
| 0.5 | 98.5% | 99.0% | 97.8% |
| 1 | 96.0% | 96.5% | 95.0% |

The standard errors in a crowd are 0.1 to 0.4 points. **A crowd adds little to the harm,** and three boxes give 98.4% or more in all these cases.

**How exact this is.** With half the step and another seed, the purity of mixtures after two boxes changed by 0.9 points for $s=1.5$, by up to 0.2 for smaller spreads, and by up to 0.4 in a crowd. One box did up to 4 points worse at $\phi=0.5$. The smallest circles, $a=0.0625$, came out up to 4 points purer, and swimmers left the first box up to 16% sooner. The single sizes still predicted the mixtures within 0.8 points. Runs twice as long in a crowd gave the same purities within 0.4 points for two boxes and $s=1$.

**What is left out.** All swim at the same speed. In a crowd they also have the same body size, although longer bacteria swim in wider circles ([Lauga and others](#ref-lauga)).

We have not found this question answered elsewhere, but the search was short. [Mijalkov and Volpe](#ref-mijalkov) sort swimmers by how fast they turn, which here would be a way to remove those with wide circles first.

## Run it

```sh
uv run python -m cases.sorting_sizes
```

Code: {src}`cases/sorting_sizes.py`.
