# Self-propelled particles

**Question.** How does swimming change the way particles spread and escape?

## Model

An active Brownian particle swims at a steady speed $v$ along its heading $\theta$, which turns at random:

$$
\dot{\mathbf r} = v\,(\cos\theta,\ \sin\theta)+\sqrt{2D}\,\boldsymbol\xi(t), \qquad
\dot\theta=\sqrt{2D_r}\,\xi_\theta(t).
$$ (eq-abp)

It is described by its **run length**, the distance it swims before it forgets its direction:

$$
\ell=\frac{v}{D_r} .
$$

## Theory: free motion

The change of heading in a time $t$ is normal with variance $2D_rt$. Since $\langle\cos X\rangle=e^{-s^2/2}$ for a
normal $X$ with variance $s^2$, the direction $\mathbf e=(\cos\theta,\sin\theta)$ is forgotten exponentially:

$$
\langle\mathbf e(0)\cdot\mathbf e(t)\rangle = \langle\cos[\theta(t)-\theta(0)]\rangle = e^{-D_rt} .
$$

As for [](langevin.md), the mean squared displacement from swimming is
$2v^2\int_0^t(t-s)\,e^{-D_rs}\,\mathrm ds$. Adding ordinary diffusion,

$$
\langle r^2(t)\rangle = 4Dt+\frac{2v^2}{D_r}\left[t-\frac{1-e^{-D_rt}}{D_r}\right].
$$ (eq-active-msd)

For long times this is diffusion again, with a larger constant:

$$
\langle r^2\rangle\approx4D't, \qquad D' = D+\frac{v^2}{2D_r} .
$$ (eq-active-d)

## Escape through a gate

If runs are short compared with the gate, a swimmer should behave like a diffusing particle with constant
$D'$. Putting $D'$ into the [gate formula](gate_width.md) gives the estimate

$$
T \approx \frac{A}{D'}\left[\frac{L}{3H}+\frac1\pi\ln\frac{1}{\sin(\pi w/2H)}\right], \qquad \ell\ll w .
$$ (eq-effective)

In the simulation, a wall stops a swimmer but does not turn it. This is the "push" rule of the
[next study](turning_rate.md).

## Result

![Self-propelled particles](../../results/self_propelled.png)

- The free motion follows {eq}`eq-active-msd`.
- Swimming shortened the escape at all speeds tried, by up to 3.5 times.
- {eq}`eq-effective` fails when runs are not short. For $D_r=0.01$ and $v=0.08$, where $\ell=8$, the real escape
  takes about 27 times longer than it says, because swimmers get stuck at the walls.

Steps of $\sigma=0.025$ make these escape times a few percent too long.

## Run it

```sh
uv run python -m cases.self_propelled
```

Code: {src}`cases/self_propelled.py`. Reading: [Romanczuk and others](#ref-romanczuk),
[Bechinger and others](#ref-bechinger).
