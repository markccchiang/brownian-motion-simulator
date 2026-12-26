# Guided escape and gate width

**Question.** How much do guiding walls speed up escape, and does the width of the gate matter?

## Model

Swimmers follow {eq}`eq-abp` in [](self_propelled.md) at $v=0.08$. The **guided** rule is push on the dividing wall and bounce on the outer
walls. It is compared with push and with bounce for gates of width $w$ from 0.1 to 1.6.

## Theory: an estimate for bounce

Suppose runs are long, and bouncing keeps swimmers evenly spread over the chamber, with even headings. The density is then $1/A$. Only
swimmers heading towards the gate cross it, each with speed $v\cos\theta$ across the line. The number crossing per
unit time is

$$
k_\text{swim} = \frac wA\int_{-\pi/2}^{\pi/2}v\cos\theta\,\frac{\mathrm d\theta}{2\pi} = \frac{vw}{\pi A} .
$$ (eq-flux)

Without ordinary diffusion, the mean escape time would be $\pi A/(vw)$. Adding the rate of
[escape by diffusion](gate_width.md), $1/T_D$, gives

$$
\frac1T\approx\frac{vw}{\pi A}+\frac{1}{T_D} .
$$ (eq-bounce-estimate)

This is a rough estimate, not an exact result. Adding the rates treats the two ways out as independent.

There is no such formula here for the guided rule. The likely picture is that swimmers sweep along the dividing
wall and pass the gate whatever its width.

## Result

![Guided escape and gate width](../../results/guided_escape.png)

For slow turners, $D_r=0.005$:

| $w$ | Push | Bounce | Estimate {eq}`eq-bounce-estimate` | Guided | Bounce / guided |
| --- | --- | --- | --- | --- | --- |
| 0.1 | $1555\pm33$ | $2274\pm46$ | 1860 | $209\pm4$ | 10.9 |
| 0.2 | $1385\pm29$ | $1348\pm28$ | 1223 | $172\pm3$ | 7.8 |
| 0.4 | $1252\pm27$ | $832\pm17$ | 744 | $153\pm2$ | 5.4 |
| 0.8 | $1102\pm24$ | $434\pm9$ | 423 | $126\pm2$ | 3.4 |
| 1.6 | $907\pm20$ | $211\pm4$ | 228 | $101\pm2$ | 2.1 |

- The guided rule was fastest at every width and turning rate tried.
- A gate 16 times narrower makes escape 11 times slower with bounce, but only about 2 times slower with the guided
  rule.
- For these slow turners the estimate is within 11% for $w\ge0.2$, and 18% too short at $w=0.1$. It needs runs that are long next to the chamber. At $D_r=0.2$, where a
  run is 0.4 long, it is 20 to 39% too short.

Halving the step changed times by up to about 11%.

## Run it

```sh
uv run python -m cases.guided_escape
```

Code: {src}`cases/guided_escape.py`. A short version of the main result is in the
{src}`research summary <docs/guided-escape-summary.md>`.
