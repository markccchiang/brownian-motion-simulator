# Double well

**Question.** How long does a particle take to hop over an energy barrier?

## Model

The potential has two wells, at $x=\pm a$, separated by a barrier of height $B$ in units of $kT$:

$$
\frac{U(x)}{kT} = B\left[\left(\frac xa\right)^2-1\right]^2, \qquad
\dot x = -D\,\frac{U'(x)}{kT}+\sqrt{2D}\,\xi(t).
$$

We want the mean time $T$ to first reach $x=a$ from $x=-a$.

## Exact time

Below, $U$ is in units of $kT$. The mean time $T(x)$ to reach $a$ from $x$ obeys

$$
D\,T''-D\,U'\,T'=-1, \qquad T(a)=0 .
$$

Multiplying by $e^{-U}$ makes the left side a derivative:

$$
\left(e^{-U}\,T'\right)' = -\frac1D\,e^{-U} .
$$

Integrate once from $-\infty$, where $e^{-U}T'$ vanishes, and once more from $-a$ to $a$:

$$
T = \frac1D\int_{-a}^{a}\mathrm dy\;e^{U(y)}\int_{-\infty}^{y}\mathrm dz\;e^{-U(z)} .
$$ (eq-crossing)

This holds for any barrier. The program evaluates it numerically.

## Kramers' formula

For a high barrier, the outer integral comes almost entirely from the top at $y=0$, and the inner one from the
well at $z=-a$. Near each point $U$ is a parabola, so both are Gaussian integrals:

$$
\int e^{U}\mathrm dy\approx e^{B}\sqrt{\frac{2\pi}{|U''(0)|}}, \qquad
\int e^{-U}\mathrm dz\approx\sqrt{\frac{2\pi}{U''(a)}} .
$$

Here $U''(\pm a)=8B/a^2$ and $U''(0)=-4B/a^2$, so

$$
T_\text{K} = \frac{2\pi\,e^{B}}{D\sqrt{U''(a)\,|U''(0)|}} = \frac{\pi a^2}{2\sqrt2\,B\,D}\;e^{B} .
$$ (eq-kramers)

The time grows exponentially with the barrier.

## How the program solves it

The time step is a set fraction, 0.02, of the relaxation time $a^2/(8BD)$ in a well. In a check with 10,000 particles, this made the time
about 3% too long at $B=1$. No error was detected at $B=2$, 4 and 5, with statistical errors of 1%.

## Result

![Double well](../../results/double_well.png)

| Barrier $B$ | Simulation | Exact {eq}`eq-crossing` | Kramers {eq}`eq-kramers` |
| --- | --- | --- | --- |
| 1 | $722\pm14$ | 714 | 604 |
| 2 | $1034\pm22$ | 1026 | 821 |
| 4 | $3337\pm71$ | 3463 | 3032 |
| 6 | $16278\pm380$ | 16181 | 14937 |

The simulation agrees with the exact time. Kramers' formula is about 20% too short at $B=2$ and 8% at $B=6$.

## Run it

```sh
uv run python -m cases.double_well
```

Code: {src}`cases/double_well.py`. Reading: [Risken](#ref-risken),
[Hänggi, Talkner and Borkovec](#ref-hanggi).
