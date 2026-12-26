# Tilted washboard

**Question.** Particles slide down a bumpy slope. Bumps slow them down, but do they also make them spread less?

## Model

A particle diffuses in a periodic potential of period $\ell$ that is tilted by a force $f$ (both in units of $k_BT$):

$$
\frac{V(x)}{k_BT}=A\cos\frac{2\pi x}\ell-fx, \qquad \dot x=-D\,\frac{V'(x)}{k_BT}+\sqrt{2D}\,\xi(t) .
$$ (eq-washboard)

$A$ is half the height from the bottom of a dip to the top of a bump, without tilt. The dips disappear at the critical tilt

$$
f_c=\frac{2\pi A}\ell .
$$

At long times the particle drifts at a speed $v$ and spreads with an effective diffusion constant $D_\text{eff}$, where $\operatorname{Var}x\approx2D_\text{eff}\,t$.

## Theory

**From passage times.** Let $T$ be the time to move down by one period for the first time. Each period is a fresh start, so after a time $t$ the particle has made about $t/\langle T\rangle$ of them. Then

$$
v=\frac\ell{\langle T\rangle}, \qquad D_\text{eff}=\frac{\ell^2}2\,\frac{\operatorname{Var}T}{\langle T\rangle^3} .
$$ (eq-hop-diffusion)

Spreading comes from the *variation* of the passage times.

**The exact result.** The moments of $T$ are double integrals over the potential, as for the [double well](double_well.md). [Reimann and others](#ref-reimann) brought them into a simple form. With $U=V/k_BT$ and

$$
I_\pm(x)=\int_0^\ell e^{\pm U(x)\mp U(x\mp y)}\,\mathrm dy ,
$$

and with a bar for the average over a period of $x$,

$$
v=D\,\frac{1-e^{-f\ell}}{\overline{I_+}}, \qquad D_\text{eff}=D\,\frac{\overline{I_+^2\,I_-}}{\overline{I_+}^{\,3}} .
$$ (eq-giant)

**Checks in known limits**, which are also in the tests:

- Without bumps, $I_+=I_-$ is constant, and $v=Df$, $D_\text{eff}=D$.
- Without tilt, $D_\text{eff}=D\big/\,\overline{e^U}\;\overline{e^{-U}}$, always less than $D$ ([Lifson and Jackson](#ref-lifson)).
- If hops are rare, they happen at random times. Then $\operatorname{Var}T=\langle T\rangle^2$, and $D_\text{eff}=\ell v/2$.

**Why spreading is so fast near the critical tilt.** There the slope has a nearly flat place in each period, close to which $U\approx-c\,x^3$ with $c\sim A/\ell^3$. Diffusion has to carry the particle across the part where $|U|\lesssim1$, which has the
width $\delta\sim\ell A^{-1/3}$ and takes a time $T\sim\delta^2/D$. This time varies about as much as its mean, while the rest of the period is passed quickly. So {eq}`eq-hop-diffusion` gives

$$
D_\text{eff}\sim\frac{\ell^2}{T}\sim D\,A^{2/3} .
$$ (eq-two-thirds)

The higher the bumps, or the colder the bath, the larger the gain.

## Solving it

The force is averaged over the start of a step and a first guess of its end, so the error falls with $\Delta t^2$. Particles start in a dip. Fast ones first move in step, and
the measurement starts only after diffusion has spread them over a period, after a time of $4\,(\ell/2\pi)^2/D$ and 5 more periods. With a shorter wait, the drift at the steepest tilt was 0.1% too low.

## Result

![Tilted washboard](../../results/washboard.png)

- **The simulation follows {eq}`eq-giant`** for all 31 combinations of tilt and height, within 2.5 standard errors.
- **Bumps can speed spreading up.** For $A=20$, particles at the critical tilt spread 6.25 ± 0.12 times faster than without bumps, against 6.38 in theory. For $A=40$ it is 9.96 ± 0.20, against 9.98.
- **At small tilts they slow it down.** For $A=5$ at half the critical tilt, $D_\text{eff}/D=0.38$.
- **The gain grows as $A^{2/3}$** for high bumps, as in {eq}`eq-two-thirds`.

The paths in the figure show the reason: some particles wait on a flat place while others slide on.

[Lee and Grier](#ref-lee) saw spreading more than a hundred times faster in an experiment with small beads driven round a ring of light.

## Run it

```sh
uv run python -m cases.washboard
```

Code: {src}`cases/washboard.py`.
