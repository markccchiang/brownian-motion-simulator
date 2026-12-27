# First passage

**Question.** How long does a particle survive near a boundary that absorbs it?

## Model

A particle starts at $x_0>0$ on a line and is removed when it first reaches $x=0$:

$$
\frac{\partial p}{\partial t} = D\frac{\partial^2p}{\partial x^2}, \qquad p(0,t)=0, \qquad p(x,0)=\delta(x-x_0).
$$

## Theory

**Method of images.** Subtract the density of an imaginary particle that starts at $-x_0$. The two cancel at
$x=0$, so the boundary condition holds:

$$
p(x,t) = \frac{1}{\sqrt{4\pi Dt}}\left[e^{-(x-x_0)^2/4Dt} - e^{-(x+x_0)^2/4Dt}\right].
$$

**Survival.** The chance that the particle is still there is the integral over $x>0$:

$$
S(t) = \int_0^\infty p\,\mathrm dx = \operatorname{erf}\!\left(\frac{x_0}{\sqrt{4Dt}}\right).
$$ (eq-survival)

**Arrival times.** Their density is

$$
f(t) = -\frac{\mathrm dS}{\mathrm dt} = \frac{x_0}{\sqrt{4\pi D t^3}}\;e^{-x_0^2/4Dt} .
$$

For long times $S\approx x_0/\sqrt{\pi Dt}$. Every particle arrives in the end, but this decays so slowly
that the mean arrival time is infinite.

## Correcting for finite steps

Looking only at where each step ends misses particles that touch the boundary and come back within the
step. Take a step from $a$ to $b$, both positive. By the same mirror argument, paths that touch 0 on the
way are as likely as paths from $-a$ to $b$. Dividing by all paths from $a$ to $b$,

$$
P_\text{touch} = \frac{e^{-(b+a)^2/4D\Delta t}}{e^{-(b-a)^2/4D\Delta t}} = \exp\!\left(-\frac{ab}{D\,\Delta t}\right).
$$ (eq-bridge)

The program removes a particle with this probability at each step. For this problem, the correction is exact.

## Result

![First passage](../../results/first_passage.png)

Without the correction too many particles survive. With it, the simulation follows {eq}`eq-survival`.
At $t=1000$ theory gives 0.248. The simulation gives $0.270\pm0.003$ without the correction and $0.255\pm0.003$ with it, 2 standard errors high.

## Run it

```sh
uv run python -m cases.first_passage
```

Code: {src}`cases/first_passage.py`. Reading: [Redner](#ref-redner), [Risken](#ref-risken).
