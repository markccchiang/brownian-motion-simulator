# Single-file diffusion

**Question.** In a channel so narrow that particles cannot pass each other, how far does one of them get?

## Model

Points diffuse on a line with density $\rho$ and diffusion constant $D$. They cannot pass each other, so their order never changes. We follow one of them and measure its mean
squared displacement $\langle X^2\rangle$.

## Theory

**Swapping names.** When two equal points meet, bouncing off looks the same as passing through and swapping names. So let all points move freely, and give the names back at the end in
the first order. The marked point is then not one free particle, but whichever is at its place in the order.

**Long times.** Let the marked point start at 0. In the free motion, $A$ points from the left end up beyond a position $y$, and $B$ points from the right end up below it. For a random start,
both numbers have Poisson distributions. With $s=\sqrt{2Dt}$, the normal density $\varphi$ and its tail $Q(u)=\int_u^\infty\varphi$, their means are

$$
\langle A\rangle=\rho s\left[\varphi\!\left(\tfrac ys\right)-\tfrac ys\,Q\!\left(\tfrac ys\right)\right], \qquad \langle B\rangle=\langle A\rangle+\rho y .
$$

At $y=0$ both means are $\rho\sqrt{Dt/\pi}$. If more points cross to the right than to the left, everyone's place shifts to the right by the difference over $\rho$. The variance
of $A-B$ is the sum of the two means, so

$$
\langle X^2\rangle\approx\frac{\operatorname{Var}(A-B)}{\rho^2}=\frac2\rho\sqrt{\frac{Dt}\pi} .
$$ (eq-single-file)

This is the law of [Harris](#ref-harris). It grows as $\sqrt t$, not $t$: to get far, a particle has to wait until its neighbours have moved too.

**All times.** The marked point is beyond $y$ if $A+I-B\ge1$, where $I=1$ if its own free particle ends beyond $y$, and 0 otherwise. Hence

$$
P(X>y)=Q\!\left(\tfrac ys\right)P(A\ge B)+\left[1-Q\!\left(\tfrac ys\right)\right]P(A>B), \qquad \langle X^2\rangle=4\int_0^\infty y\,P(X>y)\,\mathrm dy .
$$ (eq-single-file-exact)

For short times this gives $2Dt$. The program adds up the Poisson distributions numerically. [Cividini and Kundu](#ref-cividini) give the full distribution for other starting positions too.

**An even start.** If the points start evenly spaced instead of at random, $A$ and $B$ vary less, and the long-time law is smaller by a factor $\sqrt2$, for ever
([Leibovich and Barkai](#ref-leibovich), [Krapivsky and others](#ref-krapivsky)).

**A small ring.** On a ring with $N$ points, all of them can move round together. The centre of mass diffuses freely with $D/N$, so in the end $\langle X^2\rangle\approx2Dt/N$, which grows as $t$ again.

**Disks.** Disks of diameter $a$ on a line are points in the free length: shorten the line by $a$ for each disk. The displacements stay the same, so the formulas hold with
$\rho'=\rho/(1-\rho a)$.

## Solving it

**Points** need no time steps. The free positions at time $t$ are drawn from a normal distribution and sorted. On a ring, the laps that the points make shift the names along.

**Disks in a channel** are moved in steps and pushed apart as in [](crowded_swimmers.md), with $R=0.1$ and 0.4 of channel for each disk. This gives $\rho'=5$, as for the points.
In channels wider than two diameters, they can pass each other.

## Result

![Single-file diffusion](../../results/single_file.png)

- **On a line, the simulation follows {eq}`eq-single-file-exact` at all times,** from $2Dt$ to $\sqrt t$. At $t=1000$, $\langle X^2\rangle$ is 0.500 ± 0.004, against 0.497, and 10 for free particles.
- **The start is never forgotten.** At $t=10^4$, the ratio between a random and an even start is 1.38 ± 0.03, near $\sqrt2=1.41$.
- **A ring of 10 points** follows $\sqrt t$ only until about $t=100$, and then its centre of mass.
- **Passing brings diffusion back.** In channels 1 and 1.8 diameters wide, disks follow the single-file curve. At 2.2 diameters they just fit past each other, and by $t=400$ they have
  $\langle X^2\rangle=1.33$, about 4 times as much as on a line. At 3 diameters it is 2.37, against 4 for free particles.

**Error from finite steps.** With the default steps, disks on a line are about 3% above the exact curve, and in the channel 2.2 diameters wide about 4% to 7% above the value with half the step.

Single-file diffusion was seen in experiments with small beads in channels ([Wei and others](#ref-wei)). [Siems and others](#ref-siems) studied how it ends in wider ones.

## Run it

```sh
uv run python -m cases.single_file
```

Code: {src}`cases/single_file.py`.
