# Barrier crossing with inertia

**Question.** Without inertia, more friction always makes barrier crossing slower. What changes if the particle has a mass?

## Model

A particle moves in the double well $U/kT=B\,[(x/a)^2-1]^2$ of [](double_well.md), with a velocity as in [](langevin.md):

$$
\dot x=v, \qquad \dot v=-v_T^2\,\frac{U'(x)}{kT}-bv+\sqrt{2b}\,v_T\,\xi(t), \qquad v_T^2=\frac{kT}m .
$$ (eq-inertial-well)

$b=\gamma/m$ is the friction rate. The particle swings at the angular frequency $\omega_0=\sqrt{8B}\,v_T/a$ at the bottom of a well. The barrier top has the curvature
$\omega_b=\omega_0/\sqrt2$. We want the rate $k$ of crossings from one well to the other, for each value of $b/\omega_0$.

## Theory

**Transition-state theory** gives the largest possible rate. It assumes that each well stays in equilibrium, and that whoever reaches the top moving outwards crosses for good:

$$
k_\text{TST}=\frac{\omega_0}{2\pi}\,e^{-B} .
$$

Friction breaks one assumption or the other.

**High friction: crossing back.** Near the top the particle diffuses and may return. [Kramers](#ref-kramers) found

$$
\frac k{k_\text{TST}}=\kappa=\sqrt{1+\frac{b^2}{4\omega_b^2}}-\frac b{2\omega_b} .
$$ (eq-spatial)

For large $b$ this is $\omega_b/b$, and gives the formula {eq}`eq-kramers` without inertia.

**Low friction: too little energy.** Weak friction also means weak kicks, so particles gain energy slowly. The few with enough energy leave, and are not replaced fast enough. On one swing through a well from the top and back, friction takes
the energy

$$
\delta=\frac{b}{v_T^2}\oint v\,\mathrm dx=\frac83\sqrt{8}\,B\,\frac b{\omega_0}
$$ (eq-energy-loss)

in units of $kT$. For small $\delta$, particles reach the top at the rate $\delta\,k_\text{TST}$. They then pass over both wells many times before they lose their energy, and end up in either with equal chance. So
$k\approx\tfrac12\delta\,k_\text{TST}$, which *grows* with friction.

**In between.** [Mel'nikov and Meshkov](#ref-melnikov) joined the two for high barriers:

$$
\frac k{k_\text{TST}}=\kappa\,\frac{\Upsilon(\delta)^2}{\Upsilon(2\delta)}, \qquad
\Upsilon(\delta)=\exp\!\left\{\frac1{2\pi}\int_{-\infty}^\infty\ln\!\left[1-e^{-\delta(s^2+1/4)}\right]\frac{\mathrm ds}{s^2+1/4}\right\} .
$$ (eq-turnover)

## Numerical solution for any barrier

The density of $x$ and $v$ follows a linear equation (the Klein-Kramers equation). Its slowest decay is that of the difference between the two wells, at the rate $2k$. The program writes the density as

$$
p(x,v,t)=e^{-U/2kT}\,\sum_{m\ge0}c_m(x,t)\,H_m(v),
$$

where the $H_m$ are oscillator functions of the velocity. Friction makes $c_m$ decay at the rate $mb$, and the motion only couples neighbours $m\pm1$. The $c_m$ are written as sums of oscillator functions of $x$. This leaves a chain of
small matrices, from which the slowest decay follows without random numbers. More functions change the results by less than 0.1% for $B=5$, and by about 0.3% for $B=12$ at the lowest friction.

## Simulation

Each step is half a push by the force, a step of free Langevin motion, and the other half of the push. Particles start in equilibrium. The chance to be in the same well after a time $t$ tends to $\tfrac12(1+c\,e^{-2kt})$, and its decay gives $k$.

The step must be short against the damping as well as against a swing. The Langevin step makes a free particle diffuse too fast by a share of about $(b\,\Delta t)^2/12$. With $b\,\Delta t=1$, the rate came out 10% too high. The program keeps $b\,\Delta t\le0.3$.

## Result

![Barrier crossing with inertia](../../results/kramers_turnover.png)

For $B=5$, the rate over $k_\text{TST}$:

| $b/\omega_0$ | Simulation | Numerical solution | {eq}`eq-turnover` |
| --- | --- | --- | --- |
| 0.01 | 0.109 ± 0.002 | 0.109 | 0.139 |
| 0.1 | 0.591 ± 0.009 | 0.593 | 0.655 |
| 0.3 | 0.747 ± 0.012 | 0.746 | 0.782 |
| 1 | 0.508 ± 0.008 | 0.490 | 0.518 |
| 10 | 0.066 ± 0.001 | 0.064 | 0.070 |

- **Crossing is fastest at medium friction,** near $b/\omega_0\approx0.25$ for $B=5$. For higher barriers the best friction is lower, about 0.13 for $B=12$.
- **The simulation agrees with the numerical solution** within 2.4 standard errors at all seven frictions.
- **At high friction** the numerical solution agrees with the exact time {eq}`eq-crossing` without inertia, to about 1%.
- **The formula {eq}`eq-turnover` is too high,** by 5% to 27% for $B=5$ and by 2% to 10% for $B=12$, most at low friction. It assumes a high barrier.

[Rondin and others](#ref-rondin) measured this turnover with a glass bead held by light in a gas, where the friction can be set by the pressure.

## Run it

```sh
uv run python -m cases.kramers_turnover
```

Code: {src}`cases/kramers_turnover.py`.
