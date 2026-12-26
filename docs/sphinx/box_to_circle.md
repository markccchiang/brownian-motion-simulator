# From box to circle

**Question.** The guided rule wins in a box and loses in a circle. Which part of the shape decides this?

## Model

Swimmers follow {eq}`eq-abp` in [](self_propelled.md) at speed $v=1$. All chambers have the same area, $\pi$, and an exit of
width $w=0.2$. Swimmers start spread evenly. Only the shape changes:

- regular polygons with 4 to 24 sides,
- squares with round corners,
- a circle with one flat wall, which holds the exit,
- a square whose exit wall is an arc, bowed outwards.

The gain $G$ is defined by {eq}`eq-gain` in [](guided_checks.md). Guided swimmers push along a wall centred on the exit and leave the rest
at 45°. Each rule's best settings are found in a first search and then run again with new random numbers.

## Sliding past the exit

Swimmers that line up with the wall start along a flat wall of length $s$ at its end, at distance $y=0$ from it. They move at
speed $v$, so they pass the exit, in the middle, between the times

$$
t_1=\frac{s-w}{2v},\qquad t_2=\frac{s+w}{2v}.
$$

They escape if they touch the wall in that time. Otherwise they slide past.

**Diffusion takes them off the wall.** Then $y$ is a random walk that is reflected at 0. The chance that it returns to 0 between
$t_1$ and $t_2$ is Lévy's arcsine law:

$$
p=\frac2\pi\arccos\sqrt{\frac{t_1}{t_2}}=\frac2\pi\arccos\sqrt{\frac{s-w}{s+w}} .
$$ (eq-touch)

**Turning takes them off the wall.** Now the heading $\theta$ diffuses and $\dot y=v\theta$, so $y$ is a randomly accelerated
particle, as [Fily and others](#ref-fily) noted for a flat edge. Each touch lines the swimmer up again, which resets $y$ and $\theta$ to 0. In both cases the last touch before $t_2$, as a
fraction $z$ of $t_2$, follows a beta distribution

$$
f(z)=\frac{\sin\pi\alpha}{\pi}\,z^{\alpha-1}(1-z)^{-\alpha},\qquad p=\int_{t_1/t_2}^1 f(z)\,dz .
$$ (eq-last-touch)

The chance of not touching the wall for a time $t$ falls as $t^{-\alpha}$. For diffusion $\alpha=\tfrac12$, which gives {eq}`eq-touch`. For
random acceleration with a reset at each touch $\alpha=\tfrac14$, as proved by [Bertoin](#ref-bertoin). The distribution {eq}`eq-last-touch` is
known as the generalised arcsine law ([background](#ref-subordinators)).

Neither $D$ nor $D_r$ appears in $p$, only the ratio $s/w$. They decide which case applies: turning wins after a time of about
$\sqrt{3D/(D_rv^2)}$, when $2Dt=\tfrac23D_rv^2t^3$.

**Escape time.** In a circle with one flat wall, a swimmer that misses goes round once more, over the perimeter $P$. The mean number of
misses is $1/p-1$, so

$$
T\approx T_\text{circle}+\left(\frac1p-1\right)\frac Pv .
$$ (eq-slide-past)

$T_\text{circle}=3.94$ is the time in a full circle. For $s=w$ there are no misses. Nothing is fitted.

## Result

![From box to circle](../../results/box_to_circle.png)

**The formula.** Swimmers that line up with a circle that has one flat wall:

| $s$ | Diffusion only | {eq}`eq-slide-past`, $\alpha=\frac12$ | Turning only | {eq}`eq-slide-past`, $\alpha=\frac14$ |
| --- | --- | --- | --- | --- |
| 0.3 | $6.4\pm0.2$ | 6.6 | $11.1\pm0.3$ | 13.7 |
| 0.6 | $10.1\pm0.3$ | 10.2 | $23.2\pm0.7$ | 26.3 |
| 1.0 | $13.7\pm0.4$ | 13.8 | $37.4\pm1.2$ | 40.0 |
| 1.5 | $18.2\pm0.6$ | 17.5 | $51.3\pm1.6$ | 55.8 |

With turning only, the simulation is 7 to 19% lower. With steps 4 times smaller it is still about 7 to 10% lower, so
the formula is an estimate there.

**The gain** with little diffusion, $D=10^{-4}$:

| Chamber | $s$ | Best single rule | Guided | $G$ |
| --- | --- | --- | --- | --- |
| Square | 1.77 | $26.3\pm0.7$ | $6.0\pm0.1$ | 4.4 |
| Circle with a flat wall | 1.5 | $25.0\pm0.7$ | $6.0\pm0.1$ | 4.2 |
| Hexagon | 1.10 | $19.6\pm0.5$ | $10.3\pm0.3$ | 1.9 |
| Circle with a flat wall | 1.0 | $19.9\pm0.5$ | $9.5\pm0.2$ | 2.1 |
| Square with round corners | 0.9 | $17.1\pm0.4$ | $8.5\pm0.2$ | 2.0 |
| Circle with a flat wall | 0.4 | $9.2\pm0.2$ | $9.5\pm0.2$ | 1.0 |
| Circle | none | $4.0\pm0.1$ | $9.6\pm0.2$ | 0.4 |
| Square, exit wall bowed by 0.1 | none | $5.3\pm0.1$ | $7.1\pm0.2$ | 0.75 |

- **The flat wall around the exit decides, not the corners.** A circle with one long flat wall behaves like the square. A
  square with a slightly bowed exit wall behaves like the circle.
- **Two things happen as the flat wall gets shorter.** Swimmers that line up miss the exit less often, and guided swimmers
  have less flat wall to lead them to it.
- **More diffusion blurs this.** At $D=0.032$, as in the box of the other studies, the gain falls from 4.3 in the square to 1.0
  in the circle, but bowing the exit wall by 0.2 still leaves 2.1. Diffusion then takes swimmers off a gently curved wall too.

**What is known.** The mathematics above is known. Its use for swimmers that miss an exit was not found in a literature search
in December 2026, which was not complete. [Khatami and others](#ref-khatami) found that wall curvature changes how fast
swimmers find openings in a maze, for swimmers that push on walls. [Simma and others](#ref-simma) report that sliding along
a circular wall keeps rods *from* the exit of a channel. Rods have to turn to fit through, unlike the points used here, which may
explain the difference. This was not tested.

Halving the step changed the times by up to 11%, and the gains checked by up to about 10%.

## Run it

```sh
uv run python -m cases.box_to_circle
```

Code: {src}`cases/box_to_circle.py`. Reading: [Angelani](#ref-angelani), [Bertoin](#ref-bertoin),
[Fily and others](#ref-fily), [Khatami and others](#ref-khatami), [Redner](#ref-redner).
