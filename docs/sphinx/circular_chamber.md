# Circular chamber

**Question.** Does the simulation agree with published results for a circle, and does guiding help there?

## Model

Swimmers follow {eq}`eq-abp` in [](self_propelled.md), inside a disk of radius 1 at speed $v=1$, starting at the centre. The wall has an opening
of angle $\delta=0.05$, and $D=10^{-4}$. With $\varphi$ the position on the wall, the outward direction is
$(\cos\varphi,\sin\varphi)$, and bounce turns the heading to

$$
\theta\to\pi+2\varphi-\theta .
$$

For the guiding arc, swimmers push within an arc centred on the opening and bounce on the rest.

## Theory

### Fast turners: diffusion

Swimmers with very short runs diffuse with $D'=D+v^2/2D_r$. The argument used for the [gate](gate_width.md) works
here too. Without the narrow opening the time would be $(1-r^2)/4D'$, which is $1/4D'$ from the centre and $1/8D'$ on
average. The opening adds a constant, so from the centre

$$
T = \frac{1}{D'}\left[\ln\frac{1}{\sin(\delta/4)}+\frac14\right]\approx\frac{1}{D'}\left[\ln\frac4\delta+\frac14\right].
$$ (eq-disk)

The constant is also given by [Rupprecht and others](#ref-rupprecht).

### Bounce

The flux estimate {eq}`eq-flux` in [](guided_escape.md) with $A=\pi$ and $w=\delta$ gives $T\approx\pi^2/(v\delta)=197$.

### Slow turners that push

**Following the heading.** A slow turner swims to the wall in a time $1/v$. It then slides to where its heading
points, $\varphi=\theta$, and stays there until the heading turns to the opening. The heading diffuses on an arc
of length $\Delta=2\pi-\delta$ that is absorbing at both ends. From a point $x$ on it, the mean time is
$x(\Delta-x)/2D_r$. Averaging over $x$ gives $\Delta^2/12D_r$. A share $\Delta/2\pi$ of swimmers starts on the arc,
so

$$
T_0 = \frac1v+\frac{\Delta}{2\pi}\cdot\frac{\Delta^2}{12D_r} = \frac1v+\frac{(2\pi-\delta)^3}{24\pi D_r} .
$$ (eq-slow)

This is the published formula of [Debnath and others](#ref-debnath).

**Lagging behind.** In fact the swimmer needs time to follow. Under push it slides at

$$
\dot\varphi=v\sin(\theta-\varphi)\approx v\,(\theta-\varphi) .
$$

Take the time derivative, and write $\omega=\dot\varphi$:

$$
\dot\omega=-v\,\omega+v\sqrt{2D_r}\,\xi_\theta .
$$

This is the equation of a [particle with inertia](langevin.md), with friction rate $b=v$ and diffusion constant
$D_r$. Such a particle does not see an absorbing end exactly where it is. Its density extrapolates to zero beyond the
end, at the **Milne length**

$$
\lambda=-\zeta(\tfrac12)\;\frac{\sqrt{\langle\omega^2\rangle}}{b}, \qquad
\langle\omega^2\rangle=bD_r=vD_r \quad\Rightarrow\quad \lambda=1.4603\sqrt{\frac{D_r}{v}} ,
$$

where $\zeta$ is the Riemann zeta function, with $\zeta(\tfrac12)=-1.4603$. Moving both ends outwards by $\lambda$
changes the mean time from $x$ to $(x+\lambda)(\Delta+\lambda-x)/2D_r$. Averaging over the arc,

$$
T = \frac1v+\frac{\Delta}{2\pi}\cdot\frac{\Delta^2/6+\lambda\Delta+\lambda^2}{2D_r} .
$$ (eq-lag)

For $\lambda\to0$ this is {eq}`eq-slow` again. It needs $\lambda\ll1$.

**How far to trust it.** Only the term $\lambda\Delta$ is well founded. The extrapolation is inaccurate for swimmers
that start within about $\lambda$ of an end of the arc. They are a share of order $\lambda/\Delta$, and the error in
their time is of order $\lambda\Delta/D_r$. This changes the mean by about $\lambda^2/D_r$, as much as the $\lambda^2$
term itself. The small-angle step also leaves out corrections of relative order $\lambda^2$. For $\ell=4$, where
$\lambda=0.73$, the formula is already too short: 23.9 against $26.5\pm0.6$.

**What is known.** The step with $\lambda$ is not new. [Hagan, Doering and Levermore](#ref-hagan) solved the same
equation for a particle driven by noise with a short memory. For a start at distances $a$ and $b$ from the two ends,
with $\omega=0$, they find $(a+\lambda)(b+\lambda)/2D_r+0.227/v$, with the same $\lambda$. {eq}`eq-lag` is the average
of the first term over the arc. The small constant $0.227/v$ is left out, and is another reason not to rely on the
$\lambda^2$ term. Only the use for swimmers in a circle was worked out for this project, and no independent expert has
checked it.

## Result

![Circular chamber](../../results/circular_chamber.png)

**Slow turners under push:**

| $\ell$ | Simulation | {eq}`eq-slow` | With lag {eq}`eq-lag` |
| --- | --- | --- | --- |
| 100 | $365.7\pm9.1$ | 322.2 | 368.4 |
| 30 | $121.8\pm3.0$ | 97.4 | 123.1 |
| 10 | $47.9\pm1.2$ | 33.1 | 48.5 |
| 4 | $26.5\pm0.6$ | 13.8 | 23.9 |

**Best run length under push:** 1.88 (68% range 1.83 to 1.93). Debnath and others estimate the diameter, 2.

**Bounce** matches the flux estimate to within about 6% for $\ell\ge0.5$.

**A likely slip in print.** Debnath and others have $\ln(4\pi/\delta)$ where {eq}`eq-disk` has $\ln(4/\delta)$.
Diffusion alone, with $\delta=0.4$, $D=1$ and an even start, gave $2.44\pm0.06$. Their version predicts
3.57, and {eq}`eq-disk` with the even start predicts 2.43.

**A guiding arc helps, up to a point:**

| $\ell$ | Bounce | Push | Best arc tried |
| --- | --- | --- | --- |
| 2 | $194.3\pm4.3$ | $21.3\pm0.5$ | $12.4\pm0.2$ at 172° |
| 10 | $197.5\pm4.4$ | $47.9\pm1.2$ | $13.5\pm0.3$ at 115° |
| 100 | $208.8\pm4.6$ | $365.7\pm9.1$ | $26.6\pm0.5$ at 57° |

A long arc holds slow turners in place, because they stop where $\varphi=\theta$. The next study shows a single rule
for the whole wall that is faster than any of these arcs.

## Run it

```sh
uv run python -m cases.circular_chamber
```

Code: {src}`cases/circular_chamber.py`. Reading: [Debnath and others](#ref-debnath),
[Hagan, Doering and Levermore](#ref-hagan),
[Rupprecht and others](#ref-rupprecht),
[Singer, Schuss and Holcman](#ref-singer), [Burschka and Titulaer](#ref-burschka),
[Marshall and Watson](#ref-marshall).
