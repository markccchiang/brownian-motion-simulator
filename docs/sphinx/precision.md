# The price of precision

**Question.** A driven particle moves on steadily, but not evenly. How much energy does it take to make its motion regular?

## Model

The particle slides down the tilted washboard of [](washboard.md), with bumps of height $A$, period $\ell$ and a tilt $f$, in units of $k_BT$. In the steady state it covers a distance $x$ in a time $t$. The slope gives up the energy $f\,\langle x\rangle$, which ends up as heat. The relative error of the distance is

$$
\epsilon=\frac{\sqrt{\operatorname{Var}x}}{\langle x\rangle} .
$$

With inertia, the velocity $\dot x=v$ follows

$$
\dot v=-\gamma\left[v+D\,\frac{V'(x)}{k_BT}\right]+\sqrt{2D}\,\gamma\,\xi(t),
$$ (eq-precision-inertia)

which becomes the motion without inertia for a large friction $\gamma$.

## Theory

**The limit.** Energy and error cannot both be small. For any steady motion without inertia ([Barato and Seifert](#ref-barato-tur); proved by [Gingrich and others](#ref-gingrich), and for all times by [Horowitz and Gingrich](#ref-horowitz)),

$$
\frac{f\langle x\rangle}{k_BT}\,\epsilon^2\ge2 \qquad\text{or}\qquad C\equiv\frac{f\,\operatorname{Var}x}{2\langle x\rangle}\ge1 .
$$ (eq-price)

$C$ is the cost over the least possible one. In the second form, $f$ is measured in $k_BT$ per unit of length.

**Long times.** With $\langle x\rangle=vt$ and $\operatorname{Var}x=2D_\text{eff}\,t$,

$$
C=\frac{f\,D_\text{eff}}v ,
$$ (eq-price-long)

and the exact $v$ and $D_\text{eff}$ are given in [](washboard.md). Without bumps $v=Df$ and $D_\text{eff}=D$, so $C=1$. For $f\to0$, Einstein's relation $D_\text{eff}=v/f$ gives 1 again. [Hyeon and Hwang](#ref-hyeon) studied this case.

**Rare hops.** High bumps leave only hops at random times, forwards at a rate $k$ and backwards at $k\,e^{-f\ell}$. Their numbers are Poisson distributed, so

$$
\langle x\rangle=\ell k\,(1-e^{-f\ell})\,t, \qquad \operatorname{Var}x=\ell^2k\,(1+e^{-f\ell})\,t, \qquad C=\frac{f\ell}2\coth\frac{f\ell}2 .
$$ (eq-price-hops)

Hops that release much energy are wasteful, because their number still varies like that of any random events.

**Short times.** Without inertia, only the kicks count at first, $\operatorname{Var}x\approx2Dt$, while the mean is $vt$ from the start. So $C\to Df/v$, which is the speed without bumps over the speed with them.

**With inertia.** A free particle that is pulled steadily spreads around its mean like one that is not pulled, as in [](langevin.md):

$$
C_\text{free}(t)=1-\frac{1-e^{-\gamma t}}{\gamma t} .
$$ (eq-price-free)

For short times this is $\gamma t/2$, far below 1: the particle coasts. So {eq}`eq-price` fails there. [Fischer and others](#ref-fischer) conjectured that for motion in one dimension the free particle sets the limit instead, $C(t)\ge C_\text{free}(t)$ with the same friction. They found no exception among 500 random potentials. In two dimensions
[Pietzonka](#ref-pietzonka) found a device like a pendulum clock that beats {eq}`eq-price` at all times.

## Solving it

- **Without inertia,** steps and long-time values are those of [](washboard.md). For the dependence on time, particles start from the exact steady density.
- **With inertia,** each step is half a push by the force, an exact step of the velocity without force, and the other half of the push. Measuring starts after a time of $10\,\ell^2/D$.

## Result

![The price of precision](../../results/precision.png)

- **Bumps make precision expensive.** For $A=5$ at $0.75f_c$ the cost is 8.28 ± 0.14, against 8.26 from {eq}`eq-price-long`. The maximum lies at $1.14f_c$, $0.75f_c$ and $0.67f_c$ for $A=1$, 2 and 5. For high bumps and weak tilts the cost follows {eq}`eq-price-hops`.
- **Without inertia the cost never falls below 1.** For $A=2$ at $0.3f_c$ it starts near 3.9 and ends at 1.76 ± 0.01. At $f_c$ it starts near 1.6 and ends at 2.53 ± 0.02.
- **With inertia it does,** at short times, and without bumps it follows {eq}`eq-price-free`.
- **At long times inertia works both ways.** For $A=2$ at $f_c$ the cost is 2.54 without inertia, 4.30 ± 0.03 for $\gamma=50\,D/\ell^2$, and 1.60 ± 0.01 for $\gamma=10\,D/\ell^2$.

**A small repeat of the test of the conjecture.** We ran $A=0.5$, 1, 2 and 4, $f/f_c=0.1$, 0.3, 1 and 2, and $\gamma\ell^2/D=3$, 10 and 30, each at 15 times. The lowest of the 720 values was 2.5 standard errors below $C_\text{free}$, which is not unusual for so many. That case, $A=2$, $f=2f_c$ and $\gamma=3$, was repeated
with 32 times as many particles, and then lay between 0.01% below and 0.9% above $C_\text{free}$, with errors of 0.2%. So we found no exception, which is no proof.

**How exact this is.** Long-time values without inertia agree with theory within 2.9 standard errors. In 16 more runs, the case with the largest difference gave 1.764 ± 0.005, against 1.763. Half the time step and another seed changed the values by up to 3.5 standard errors. That largest change was for a free particle with inertia, and 8 more runs agree with {eq}`eq-price-free`.

## Run it

```sh
uv run python -m cases.precision
```

Code: {src}`cases/precision.py`.
