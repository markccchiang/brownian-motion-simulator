# Walls between push and bounce

**Question.** What if swimmers leave a wall at a set angle, as real ones tend to?

## Model

Swimmers follow {eq}`eq-abp` in [](self_propelled.md). Let $\mathbf n$ point away from the wall and $\mathbf t$ along it. A swimmer that hits
the wall with heading $\mathbf e$ leaves at an angle $\alpha$ from the wall and keeps its direction along it:

$$
\mathbf e\to\sin\alpha\;\mathbf n+\cos\alpha\;\operatorname{sign}(\mathbf e\cdot\mathbf t)\;\mathbf t .
$$ (eq-leave)

With $\alpha=0$ the swimmer **lines up** with the wall, and with $\alpha=90°$ it swims straight off. The exit wall and
the other walls can have different rules.

## Theory: lining up in a circle

Take a circle of radius 1, and a swimmer that never turns on its own. It reaches the wall in a time $1/v$, at a random
place. It then follows the curved wall in one direction, because the wall keeps turning into its path.

With $\Delta=2\pi-\delta$, a share $\Delta/2\pi$ of swimmers arrives beside the opening. They have to swim a distance
between 0 and $\Delta$, which is $\Delta/2$ on average:

$$
T=\frac1v\left[1+\frac{\Delta}{2\pi}\cdot\frac\Delta2\right] = \frac1v\left[1+\frac{(2\pi-\delta)^2}{4\pi}\right].
$$ (eq-aligned)

This is the limit found by [Angelani](#ref-angelani), 4.09 for $v=1$ and $\delta=0.05$.

On a **flat** wall nothing turns the swimmer back into the wall. Half of all small turns point it away, so it soon
drifts off.

## Result

![Walls between push and bounce](../../results/wall_angles.png)

**In the box,** for slow turners ($D_r=0.005$) and with bounce on the other walls:

| Rule of the exit wall | Mean escape time |
| --- | --- |
| Push | 151 |
| Line up, $\alpha=0$ | 381 |
| $\alpha=10°$ | 551 |
| $\alpha=30°$ | 840 |
| Bounce | 867 |

- If swimmers push on the exit wall only, they escape in 128 to 218, whatever the other walls do.
- The best single rule for all walls is lining up, with $592\pm22$. Mixing rules is 4.6 times faster.

**In the circle,** lining up with the whole wall wins. At $\ell=100$ it takes $7.3\pm0.2$, against 12.4 for the best
arc at any run length in the [circular chamber](circular_chamber.md) study. In the limit of
{eq}`eq-aligned`, the simulation gives $4.12\pm0.05$.

Halving the step made the box times up to 18% shorter, without changing the order of the main cases.

## Run it

```sh
uv run python -m cases.wall_angles
```

Code: {src}`cases/wall_angles.py`. Reading: [Angelani](#ref-angelani), [Souzy and others](#ref-souzy).
