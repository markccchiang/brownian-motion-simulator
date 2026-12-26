# Best turning rate

**Question.** Which turning rate gives the fastest escape, and does it depend on the walls?

## Model

Swimmers follow {eq}`eq-abp` in [](self_propelled.md), inside the right chamber. Two wall rules are compared. Let $\mathbf n$ be the direction
pointing away from the wall, and $\mathbf e$ the heading of a swimmer that hits it.

**Push.** The heading does not change. The wall cancels the motion into it, so the swimmer slides along the wall
with the remaining velocity:

$$
\mathbf e\to\mathbf e, \qquad
\dot{\mathbf r}_\text{swim} = v\,\left[\mathbf e-(\mathbf e\cdot\mathbf n)\,\mathbf n\right] \quad\text{while } \mathbf e\cdot\mathbf n<0 .
$$ (eq-push)

**Bounce.** The heading is mirrored, like light:

$$
\mathbf e\to\mathbf e-2\,(\mathbf e\cdot\mathbf n)\,\mathbf n .
$$ (eq-bounce)

## Finding the best rate

The program measures $T$ at nine turning rates. Near the minimum, it fits a parabola in logarithms,

$$
\ln T = c_0+c_1\ln D_r+c_2\,(\ln D_r)^2, \qquad D_r^* = \exp\!\left(-\frac{c_1}{2c_2}\right),
$$

through up to five points. Repeating the fit with the times varied within their errors gives a 68% range.

## Result

![Best turning rate](../../results/turning_rate.png)

**With push there is a clear best rate**, which rises roughly as $v^{0.6}$ over this range:

| $v$ | Best $D_r$ | Run length $\ell$ | Shortest $T$ |
| --- | --- | --- | --- |
| 0.02 | 0.022 | 0.9 | $1580\pm18$ |
| 0.04 | 0.031 | 1.3 | $1045\pm12$ |
| 0.08 | 0.047 | 1.7 | $588\pm7$ |
| 0.16 | 0.077 | 2.1 | $333\pm4$ |

**With bounce there is none.** The time levels off for slow turning and only rises for fast turning. So the best
rate comes from the walls, not from swimming alone. [](wall_sliding.md) looks at why, and [](run_length.md)
explains the power 0.6.

Halving the step made the times typically 6% shorter, and moved the best rates by up to about 7%.

## Run it

```sh
uv run python -m cases.turning_rate
```

Code: {src}`cases/turning_rate.py`. Related work: [Angelani](#ref-angelani),
[Debnath and others](#ref-debnath).
