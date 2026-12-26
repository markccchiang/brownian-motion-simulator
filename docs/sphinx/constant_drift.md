# Constant drift

**Question.** How do falling particles settle on a floor?

## Model

A steady force pulls particles down at speed $v$ towards a reflecting floor at $z=0$:

$$
\frac{\partial p}{\partial t} = v\frac{\partial p}{\partial z}+D\frac{\partial^2p}{\partial z^2}, \qquad
J(0,t) = -v\,p-D\frac{\partial p}{\partial z}\bigg|_{z=0}=0 .
$$

For a particle of mass $m$ under gravity, $v=mg/\gamma$.

## Theory

**Settled state.** Nothing flows any more, so $J=0$ at every height. Then $Dp'=-vp$, and

$$
p_\infty(z) = \frac vD\,e^{-vz/D}, \qquad \langle z\rangle=\frac Dv .
$$ (eq-barometric)

With $v=mg/\gamma$ and $D=kT/\gamma$, the exponent is $mgz/kT$. This is the barometric formula.

**During the fall.** For a start at $z_0$, the exact density has three parts:

$$
\begin{aligned}
p(z,t) ={}& \frac{1}{\sqrt{4\pi Dt}}\,e^{-(z-z_0+vt)^2/4Dt} && \text{(falling freely)}\\
&+\frac{1}{\sqrt{4\pi Dt}}\,e^{vz_0/D}\,e^{-(z+z_0+vt)^2/4Dt} && \text{(mirror image in the floor)}\\
&+\frac{v}{2D}\,e^{-vz/D}\,\operatorname{erfc}\frac{z+z_0-vt}{\sqrt{4Dt}} && \text{(piled up on the floor)}
\end{aligned}
$$ (eq-falling)

For long times the first two vanish and $\operatorname{erfc}\to2$, which leaves {eq}`eq-barometric`. The
slowest part of the approach decays with time constant $4D/v^2$, or 800 by default.

## Result

![Constant drift](../../results/constant_drift.png)

The mean settled height is $0.994\pm0.007$. Theory gives $D/v=1$, and finite steps raise it by
$v\,\Delta t/2=0.0025$.

## Run it

```sh
uv run python -m cases.constant_drift
```

Code: {src}`cases/constant_drift.py`. Reading: [Reif](#ref-reif), [Risken](#ref-risken).
