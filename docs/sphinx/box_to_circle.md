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

This section derives the chance that a swimmer finds an exit in a flat wall, and then the escape time.

**Setting.** A swimmer that lines up with walls enters a flat wall of length $s$ at one end, on the wall and parallel to it. Let $y$ be
its distance from the wall, so $y=0$ at time 0. It moves along the wall at speed $v$. The exit, of width $w$, is in the middle, so the
swimmer passes it between the times

$$
t_1=\frac{s-w}{2v},\qquad t_2=\frac{s+w}{2v}.
$$

It escapes if it touches the wall in that time, because there is no wall there to stop it. Otherwise it slides past. So we need the
chance $p$ of a touch between $t_1$ and $t_2$.

### Diffusion takes it off the wall

Here $y$ is a random walk that is mirrored at the wall.

1. **Where it is at $t_1$.** The distance is $y_1=\sqrt{2Dt_1}\,|N_1|$, where $N_1$ is a standard normal number.
2. **Whether it comes back.** By the reflection principle, the furthest that a random walk gets towards the wall in the time $t_2-t_1$ is
   distributed as $\sqrt{2D(t_2-t_1)}\,|N_2|$, with a second, independent normal number. It touches the wall if this is more than $y_1$:

   $$
   \frac{|N_2|}{|N_1|}>\sqrt{\frac{t_1}{t_2-t_1}} .
   $$

   $D$ has cancelled.
3. **An angle.** The point $(|N_1|,|N_2|)$ has an evenly distributed direction $\phi$ between 0 and $\pi/2$, and the condition is
   $\tan\phi>\sqrt{t_1/(t_2-t_1)}$. The share of directions that satisfy it is

$$
p=\frac2\pi\arctan\sqrt{\frac{t_2-t_1}{t_1}}=\frac2\pi\arccos\sqrt{\frac{t_1}{t_2}}=\frac2\pi\arccos\sqrt{\frac{s-w}{s+w}} .
$$ (eq-touch)

This is Lévy's arcsine law. For $s=w$ the exit takes up the whole wall and $p=1$.

### Turning takes it off the wall

Now the heading $\theta$, measured from the wall, diffuses, and $\dot y=v\theta$ for small angles. So $y$ is a randomly accelerated particle, as
[Fily and others](#ref-fily) noted for a flat edge. Each touch lines the swimmer up again, which resets both $y$ and $\theta$ to 0.

**Both cases in one formula.** After each touch the motion starts afresh. Two facts are enough:

- The chance of no touch for a time $t$ after leaving the wall falls as $t^{-\alpha}$, with some exponent $\alpha$.
- It follows that touches happen near a time $u$ with a density that falls as $u^{\alpha-1}$. (There are of order $t^\alpha$ touches up to $t$.)

If the *last* touch before $t_2$ is at $u$, there is a touch near $u$ and then none for the time $t_2-u$. The density is the product
$u^{\alpha-1}(t_2-u)^{-\alpha}$. With $z=u/t_2$ and a factor that makes the total 1,

$$
f(z)=\frac{\sin\pi\alpha}{\pi}\,z^{\alpha-1}(1-z)^{-\alpha},\qquad p=\int_{t_1/t_2}^1 f(z)\,dz .
$$ (eq-last-touch)

The swimmer escapes exactly if this last touch comes after $t_1$, which gives the integral. This is the generalised arcsine law
([background](#ref-subordinators)).

**The exponents.** For diffusion $\alpha=\tfrac12$. Substituting $z=\cos^2\phi$ then turns the integral into {eq}`eq-touch`. For turning
$\alpha=\tfrac14$, as proved by [Bertoin](#ref-bertoin). A rough argument shows where it comes from:

1. The heading $\theta$ is itself a random walk. In a time $t$ it returns to zero of order $n\sim t^{1/2}$ times.
2. Between returns, $y$ goes up or down with equal chance. So at the returns, $y$ is a symmetric random walk with $n$ steps.
3. Such a walk stays positive with a chance that falls as $n^{-1/2}\sim t^{-1/4}$.

In a simulation of this motion, the chance of no touch falls with an exponent of 0.249.

**Which case applies.** Diffusion gives $\langle y^2\rangle=2Dt$, and turning gives $\tfrac23D_rv^2t^3$. They are equal at

$$
t_c=\sqrt{\frac{3D}{D_rv^2}} .
$$

Turning wins at later times. $D$ and $D_r$ decide which $\alpha$ applies, but neither appears in $p$, which depends only on $s/w$. If neither case
clearly wins, $p$ is expected to lie between the two values.

**Long walls.** For $s\gg w$, {eq}`eq-last-touch` becomes

$$
p\approx\frac{\sin\pi\alpha}{\pi(1-\alpha)}\left(\frac{2w}{s}\right)^{1-\alpha},
$$

so $p$ falls as $(w/s)^{1/2}$ for diffusion and faster, as $(w/s)^{3/4}$, for turning.

### Escape time

In a circle with one flat wall, a swimmer that misses the exit follows the wall round and tries again after one more trip, over the perimeter $P$.
If every try succeeds with the same chance $p$, the number of misses is $k$ with probability $(1-p)^kp$, and its mean is

$$
\sum_{k\ge0}k\,(1-p)^kp=\frac{1-p}{p}=\frac1p-1 .
$$

Each miss costs about $P/v$, so

$$
T\approx T_\text{circle}+\left(\frac1p-1\right)\frac Pv .
$$ (eq-slide-past)

$T_\text{circle}$ is the time in a full circle. From the centre, a swimmer needs $1/v$ to reach the wall. With $\delta=2\arcsin(w/2)$ the
angle of the exit, it then hits the wall with probability $(2\pi-\delta)/2\pi$, and slides $(2\pi-\delta)/2$ on average:

$$
T_\text{circle}=\frac1v\left[1+\frac{(2\pi-\delta)^2}{4\pi}\right]=3.94 .
$$

An even start gives nearly the same time, $3.98\pm0.05$ in the simulation. Nothing is fitted.

**Example.** For $s=1$ and $w=0.2$ the perimeter is $P=6.33$:

| | $p$ | Mean number of misses | $T$ |
| --- | --- | --- | --- |
| Diffusion, $\alpha=\frac12$ | 0.392 | 1.55 | $3.94+1.55\times6.33=13.8$ |
| Turning, $\alpha=\frac14$ | 0.149 | 5.70 | $3.94+5.70\times6.33=40.0$ |

**What is approximate.** Equations {eq}`eq-touch` and {eq}`eq-last-touch` are exact for a swimmer that starts on the wall and parallel to it, moves along it at
exactly $v$, and leaves it in only one of the two ways. Equation {eq}`eq-slide-past` also assumes that every trip takes $P/v$ and that every
try starts lined up at the end of the flat wall. A swimmer that has missed has first drifted off the wall and cuts across part of the chamber,
so neither is quite true.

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
