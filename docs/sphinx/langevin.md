# Langevin motion with inertia

**Question.** What happens at times so short that inertia matters?

## Model

The particle now has a mass $m$ and a velocity $\mathbf v$, which friction damps and random kicks restore:

$$
\dot{\mathbf r} = \mathbf v, \qquad
\dot{\mathbf v} = -b\,\mathbf v + \sqrt{\frac{2b\,kT}{m}}\;\boldsymbol\xi(t), \qquad b=\frac{\gamma}{m}.
$$

## Theory

**Velocity.** The kicks after time 0 are independent of $\mathbf v(0)$, so the correlation only decays. In
equilibrium each axis has $\langle v_x^2\rangle = kT/m$, so in two dimensions

$$
C(t) = \langle\mathbf v(0)\cdot\mathbf v(t)\rangle = \frac{2kT}{m}\,e^{-bt} .
$$

**Position.** Integrating the velocity twice gives

$$
\langle r^2(t)\rangle = \int_0^t\!\!\int_0^t C(|s-s'|)\,\mathrm ds\,\mathrm ds'
= 2\int_0^t (t-s)\,C(s)\,\mathrm ds .
$$

With $D = kT/(mb)$, the integral is

$$
\langle r^2(t)\rangle = 4D\left[t - \frac{1-e^{-bt}}{b}\right].
$$ (eq-langevin-msd)

**Limits.** Expanding the exponential for short times, and dropping it for long ones:

$$
\langle r^2\rangle \approx
\begin{cases}
\dfrac{2kT}{m}\,t^2 & t\ll 1/b \quad\text{(ballistic: the particle coasts)}\\[2ex]
4Dt & t\gg 1/b \quad\text{(diffusive, as without inertia)}
\end{cases}
$$

## How the program solves it

In each step the particle coasts for half the step, its velocity is damped and kicked, and it coasts for
the other half. The velocity update is exact for any step:

$$
\mathbf v \to e^{-b\Delta t}\,\mathbf v + \sqrt{\frac{kT}{m}\left(1-e^{-2b\Delta t}\right)}\;\mathbf N .
$$

The defaults are $b=1$ and $\Delta t=0.02$.

## Result

![Langevin motion](../../results/langevin.png)

The simulation follows {eq}`eq-langevin-msd` from the ballistic to the diffusive range, and the velocity correlation decays as $e^{-bt}$. At $t=0.02$ the mean squared displacement is
$(3.97\pm0.06)\times10^{-6}$, against $3.97\times10^{-6}$ in theory, and at $t=100$ it is $1.93\pm0.03$, against 1.98.

## Run it

```sh
uv run python -m cases.langevin
```

Code: {src}`cases/langevin.py`. Reading: [Reif](#ref-reif).
