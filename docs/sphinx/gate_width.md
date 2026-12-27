# Gate width

**Question.** How long does a diffusing particle take to leave a chamber through a small gate?

## Model

The chamber has depth $L$ and height $H$, so its area is $A=LH$. Let $x$ be the distance from the wall with
the gate, which has width $w$ and is centred on $y=0$. The mean escape time $T(x,y)$ obeys

$$
D\nabla^2T = -1, \qquad T=0 \text{ on the gate}, \qquad \mathbf n\cdot\nabla T=0 \text{ on the walls}.
$$

We want its average $\overline T$ over an even start in the chamber.

## Theory

**Step 1: split off the simple part.** If the whole side were open, the problem would be one-dimensional:

$$
u(x) = \frac{1}{D}\left(Lx-\frac{x^2}{2}\right), \qquad \overline u = \frac{L^2}{3D}.
$$

Write $T=u+q$. The extra time $q$ is due to the narrow gate, and satisfies $\nabla^2q=0$.

**Step 2: the average of $q$ is a constant.** Average $q$ over $y$ at fixed $x$ and call the result $\bar q(x)$.
Then $\bar q''=0$, because the side walls reflect, and $\bar q'(L)=0$ at the far wall. So $\bar q$ is the same
number $C$ at every $x$, and

$$
\overline T = \frac{L^2}{3D}+C .
$$

**Step 3: find $C$ with a conformal map.** Far from the gate, $q$ no longer depends on $y$ and equals $C$.
Treat the chamber as very deep, and define $\Phi=q+Lx/D$. This is also harmonic, vanishes on the gate, and
has $\partial_x\Phi=0$ on the rest of the wall. The map

$$
s = \sinh\frac{\pi(x+iy)}{H}
$$

turns the chamber into a half plane, with the gate on the imaginary axis at $|\operatorname{Im}s|<a$, where
$a=\sin(\pi w/2H)$. The solution there is known:

$$
\Phi = \frac{LH}{\pi D}\,\operatorname{Re}\,\operatorname{arsinh}\frac sa .
$$

For large $x$ it becomes

$$
\Phi \approx \frac{LH}{\pi D}\left(\frac{\pi x}{H}-\ln a\right) = \frac{Lx}{D}+\underbrace{\frac{LH}{\pi D}\ln\frac1a}_{C}.
$$

**Result.** Adding the two parts,

$$
\overline T = \frac{A}{D}\left[\frac{L}{3H}+\frac1\pi\ln\frac{1}{\sin(\pi w/2H)}\right].
$$ (eq-gate)

The finite depth changes this only by terms of relative order $e^{-4\pi L/H}$, below 0.01% here.

**This formula is not new.** It is the result of [Rupprecht and others](#ref-rupprecht) for a rectangle, without
their small corrections for finite depth. It was rederived for this project before that paper was found, and agrees
with a separate grid solution to about 0.02%.

**Two limits.** With the side fully open, $w=H$, the logarithm vanishes and $\overline T=L^2/3D$. For a narrow
gate,

$$
\overline T \approx \frac{A}{\pi D}\ln\frac{2H}{\pi w}+\frac{L^2}{3D} .
$$

This is the narrow-escape law: halving the gate adds only a fixed time, $(A/\pi D)\ln2$.

## Filling the other chamber

Particles can also come back. One that reaches the gate goes to either side with equal chance, so for a
small gate each chamber empties into the other at a rate $1/(2\overline T)$. The share $f$ in the left chamber obeys

$$
\dot f = \frac{1-f}{2\overline T}-\frac{f}{2\overline T} \quad\Rightarrow\quad f(t)=\tfrac12\left(1-e^{-t/\overline T}\right).
$$

## Result

![Gate width](../../results/gate_width.png)

**The step size matters.** A step that is coarse next to the gate makes escapes too slow. For $w=0.4$:

| Step $\sigma$ | Simulation | {eq}`eq-gate` | Too long by |
| --- | --- | --- | --- |
| 0.1 | $2588\pm41$ | 2017 | 28% |
| 0.05 | $2278\pm36$ | 2017 | 13% |
| 0.025 | $2138\pm35$ | 2017 | 6% |

The error shrinks roughly in proportion to $\sigma$. [](zero_step.md) continues it to 0 and meets {eq}`eq-gate`.

## Run it

```sh
uv run python -m cases.gate_width
```

Code: {src}`cases/gate_width.py`. Reading: [Rupprecht and others](#ref-rupprecht),
[Holcman and Schuss](#ref-holcman),
[Schuss, Singer and Holcman](#ref-schuss).
