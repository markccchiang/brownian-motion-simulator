# Escape times without the step size error

**Question.** Finite steps make escapes too slow. How long would they take with infinitely small steps, and how much faster is the guided rule then?

## Model

The box and the wall rules are those of [](guided_checks.md), with an exit 0.4 wide in the middle of the exit wall, halfway to its corner (off centre) or in the corner. As a test, particles that only diffuse leave through the gates of [](gate_width.md), for which theory is known.

## Theory

**Where the error comes from.** The program looks at a particle only at the end of each step. A path that crosses the exit line and comes back within one step is missed. In one dimension, a line that is watched in this way acts as if it were further away by

$$
\delta=0.5826\,\sigma,\qquad 0.5826=-\frac{\zeta(1/2)}{\sqrt{2\pi}},
$$ (eq-overshoot)

for small steps with standard deviation $\sigma$ ([Siegmund, 1979](#ref-siegmund); [Broadie and others, 1997](#ref-broadie)). If the whole side of a box of depth $L$ is open, the mean time $L^2/3D$ becomes

$$
T(\sigma)\approx\frac{L^2}{3D}\left(1+\frac{3\delta}{L}\right) .
$$ (eq-open-side-step)

*Why:* moving the open side by $\delta$ makes the box deeper, but no particle starts in the added strip. For particles at the distance $x$ from the closed side, the mean time is $[(L+\delta)^2-x^2]/2D$, and its average over $0<x<L$ is $L^2/3D+L\delta/D$, up to $\delta^2$.

**A narrow exit** suffers more, since its edges matter too. We know no formula for this case. The error may still be expected to be proportional to $\sigma$, perhaps with a factor $\ln(w/\sigma)$, because the flow through an exit of width $w$ is largest at its edges.
The simulation has to decide.

**Continuing to 0.** With results $T_i\pm s_i$ at the steps $\sigma_i$, the line $T=T_0+b\,\sigma$ is chosen to make

$$
\chi^2=\sum_i\left(\frac{T_i-T_0-b\,\sigma_i}{s_i}\right)^2
$$

as small as possible. With four steps and two unknowns, $\chi^2$ should be about 2 if a line describes the results.

## Result

![Escape times without the step size error](../../results/zero_step.png)

- **Diffusing particles meet theory.** At four gate widths, $T_0$ is within 0.5 standard errors of the formula in [](gate_width.md). With $\sigma\ln(w/\sigma)$ in place of $\sigma$, it is 5.1 and 2.6 standard errors too small for the two narrowest gates, so the line is the better choice at these steps.
- **The open side follows** {eq}`eq-open-side-step`. A separate test at $\sigma=0.1$ agrees with it.
- **Swimmers.** Straight lines fit all eleven cases, with $\chi^2$ between 0.3 and 3.9. $vT$ at two steps:

| Rule, run length | $\sigma=0.05$ | $\sigma\to0$ |
| --- | --- | --- |
| Push, 1.6 | 47.6 ± 0.4 | 42.9 ± 0.7 |
| Bounce, 10 | 66.7 ± 0.6 | 57.9 ± 0.9 |
| Lines up, 4 | 46.4 ± 0.4 | 38.7 ± 0.6 |
| Guided, bounce elsewhere, 160 | 12.0 ± 0.1 | 11.0 ± 0.2 |
| Guided, 45° elsewhere, 160 | 7.72 ± 0.04 | 7.17 ± 0.06 |

- **The gain** over the best single rule falls from 3.86 to 3.52 ± 0.07 if the other walls bounce swimmers, and from 6.01 to 5.39 ± 0.09 if they leave at 45°.
- **With the exit off centre** lining up is 36% too slow at $\sigma=0.05$, the most of all cases. The gains fall from 2.81 to 2.23 ± 0.05 and from 4.38 to 3.32 ± 0.06.
- **With the exit in the corner** the error is at most 3% here, and the gains are 1.25 ± 0.02 and 1.95 ± 0.03. Swimmers that line up have a run length of 1000 there. At small steps this is better than the 160 of an earlier version, which gave gains of 1.32 and 2.06.

**A check with new numbers.** Runs at $\sigma=0.0125$, which the lines had not seen, agree with all but one within 1.6 standard errors. Lining up with an exit in the corner came out 2.7 lower. A larger repeat of that case gave 19.1 ± 0.2 at $\sigma\to0$, against 19.7 ± 0.3 here, so the gains in the corner may be nearer to 1.21 and 1.88. At $\sigma=0.00625$, lining up and both guided rules agree with their lines within 1.2 standard errors for the exit in the middle. Lining up off centre is 2.5 above, so that line may bend. A line through all six steps gives gains of 2.3 and 3.4. The errors cover chance only, not a possible bend of the line below the smallest step.

## Run it

```sh
uv run python -m cases.zero_step
```

Code: {src}`cases/zero_step.py`.
