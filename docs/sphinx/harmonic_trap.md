# Harmonic trap

**Question.** How far does a particle stray when a spring pulls it back?

## Model

A spring with stiffness $k$ gives the Ornstein–Uhlenbeck process, with relaxation rate $\kappa=k/\gamma$:

$$
\dot x = -\kappa x+\sqrt{2D}\,\xi(t), \qquad x(0)=x_0 .
$$

## Theory

Multiplying by $e^{\kappa t}$ and integrating gives the path for any noise:

$$
x(t) = x_0e^{-\kappa t}+\sqrt{2D}\int_0^t e^{-\kappa(t-s)}\,\xi(s)\,\mathrm ds .
$$

The noise averages to zero, so the mean decays to the centre. The variance is the average of the squared
integral:

$$
\langle x(t)\rangle = x_0e^{-\kappa t}, \qquad
\operatorname{Var}x(t) = 2D\int_0^te^{-2\kappa(t-s)}\,\mathrm ds = \frac D\kappa\left(1-e^{-2\kappa t}\right).
$$ (eq-trap)

For long times the variance settles to $D/\kappa=kT/k$. This is equipartition:
$\tfrac12k\langle x^2\rangle=\tfrac12kT$.

## Error from finite steps

One step is $x_{n+1}=(1-\kappa\,\Delta t)\,x_n+\sigma N$. In the settled state the variance $V$ no longer
changes, so

$$
V=(1-\kappa\,\Delta t)^2V+2D\,\Delta t \quad\Rightarrow\quad V=\frac D\kappa\;\frac{1}{1-\kappa\,\Delta t/2} .
$$

With the default $\kappa=0.01$ and $\Delta t=1$, the variance is 0.5% too large.

## Result

![Harmonic trap](../../results/harmonic_trap.png)

The mean and the variance both follow {eq}`eq-trap`. The settled variance is $0.494\pm0.007$, against 0.5 in theory.

## Run it

```sh
uv run python -m cases.harmonic_trap
```

Code: {src}`cases/harmonic_trap.py`. Reading: [Risken](#ref-risken), [Gardiner](#ref-gardiner).
