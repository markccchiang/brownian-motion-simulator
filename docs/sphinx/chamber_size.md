# Chamber size and shape

**Question.** How does the escape time grow with the size of the chamber?

## Model

Swimmers follow {eq}`eq-abp` in [](self_propelled.md) at $v=0.08$, with a gate of width 0.4. One side of the chamber changes at a time: the
height $H$ (the length of the dividing wall) from 2 to 16, or the depth $L$ from 1.5 to 12.

## Theory

**Bounce.** If the gate is hit by chance, {eq}`eq-flux` in [](guided_escape.md) gives $T\approx\pi LH/(vw)$. The time then grows with the
area, whichever side grows:

$$
T\propto L^1H^1 .
$$

**Guided, simplest picture.** If a swimmer only had to sweep along the dividing wall, the time would grow with $H$
and not depend on $L$.

**Measuring the growth.** Writing $T\propto S^p$ for a side $S$, the program takes the power from the two ends of the
scan, with errors $\delta T$:

$$
p = \frac{\ln(T_2/T_1)}{\ln(S_2/S_1)}, \qquad
\delta p = \frac{1}{\ln(S_2/S_1)}\sqrt{\left(\frac{\delta T_1}{T_1}\right)^2+\left(\frac{\delta T_2}{T_2}\right)^2} .
$$

## Result

![Chamber size and shape](../../results/chamber_size.png)

| Rule | Power of $H$ | Power of $L$ |
| --- | --- | --- |
| Push, $D_r=0.005$ | 0.58 | 0.15 |
| Bounce, $D_r=0.005$ | 1.05 | 1.05 |
| Guided, $D_r=0.005$ | 0.83 | 0.69 |
| Guided, $D_r=0.05$ | 1.02 | 1.05 |

The errors are about 0.01.

- Bounce follows the area, as expected.
- **The simplest picture of guiding is incomplete.** Depth matters nearly as much as height. Swimmers must also reach
  the dividing wall, probably several times, but this was not measured.
- With faster turning, the guided time follows the area too.

Halving the step made the times up to about 14% shorter, with the same pattern.

## Run it

```sh
uv run python -m cases.chamber_size
```

Code: {src}`cases/chamber_size.py`.
