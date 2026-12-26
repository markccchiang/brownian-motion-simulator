# Stochastic resetting

**Question.** You have searched for a while without success. Is it faster to go back and start again? And does this free swimmers that are stuck at a wall?

## Model

At random moments, at a constant rate $r$, the particle is put back at its start. The chance of no reset during a time $t$ is $e^{-rt}$. The return takes no
time. Two cases are studied:

- **On a line.** A particle diffuses from $x_0$ and stops when it reaches $x=0$, as in [](first_passage.md).
- **In the box.** Swimmers follow {eq}`eq-abp` in [](self_propelled.md), with the walls and exit of [](guided_checks.md). They start in the middle of the chamber and
  get a new random heading at each reset.

## Theory

**From times without resetting to times with it.** Let $t$ be the time a try would take if it were not interrupted, and

$$
L(r)=\left\langle e^{-rt}\right\rangle
$$

its Laplace transform. This is also the chance that a try succeeds before the next reset. Every reset is a fresh start, so on average $1/L$ tries are needed, and
$1/L-1$ of them fail. Resets happen at the rate $r$ for as long as the search lasts, so their mean number is $r\,T(r)$. The two numbers must agree:

$$
T(r)=\frac{1-L(r)}{r\,L(r)} .
$$ (eq-restart)

This holds for any search ([Reuveni](#ref-reuveni), [Pal and Reuveni](#ref-pal)). The effect of resetting therefore follows from escape times measured *without* it.

**When a little resetting helps.** For small $r$, $L\approx1-r\langle t\rangle+\tfrac12r^2\langle t^2\rangle$, and {eq}`eq-restart` becomes

$$
T(r)\approx\langle t\rangle+r\left(\langle t\rangle^2-\tfrac12\langle t^2\rangle\right).
$$

The bracket is negative if the standard deviation $\sigma_t$ of the times is larger than their mean:

$$
\frac{\sigma_t}{\langle t\rangle}>1 .
$$ (eq-cv)

Then some tries take far longer than most, and it pays to break them off. If times are exponential, the ratio is 1 and resetting changes nothing.

**On a line.** The arrival times of [](first_passage.md) have $L(r)=e^{-x_0\sqrt{r/D}}$, so

$$
T(r)=\frac{e^{x_0\sqrt{r/D}}-1}{r} .
$$ (eq-reset-line)

Without resetting this time is infinite. Too many resets also make it grow without limit, because the particle never gets far. In between is a best rate. With
$z=x_0\sqrt{r/D}$, setting the derivative to zero gives

$$
\frac z2=1-e^{-z},\qquad z=1.5936,\qquad r_\text{best}=2.54\,\frac D{x_0^2} .
$$

**Steady density.** Without a target, a particle that is sent back to 0 no longer spreads for ever. The time since its last reset is exponential, so its density is an average over Gaussians:

$$
p(x)=\int_0^\infty r\,e^{-rt}\,\frac{e^{-x^2/4Dt}}{\sqrt{4\pi Dt}}\,\mathrm dt=\frac12\sqrt{\frac rD}\;e^{-|x|\sqrt{r/D}} .
$$ (eq-reset-density)

The results for the line are due to [Evans and Majumdar](#ref-evans).

## Result

![Stochastic resetting](../../results/resetting.png)

- **On a line, the simulation follows {eq}`eq-reset-line` and {eq}`eq-reset-density`.** For $x_0=1$ and $D=0.005$, the time at the best rate is 307.1 ± 3.5, against 308.8.
- **In the box, {eq}`eq-restart` predicts the times with resetting** from those without, within the errors.
- **Resetting frees swimmers that push.** With a run length of 100, $vT$ falls from 418 to 56.
- **It slows guided swimmers down.** Their times spread less than their mean, so by {eq}`eq-cv` even a few resets cost time.
- **The guided rule stays far ahead,** with $vT=8.1$. The shortest time measured for push with resetting is 44.4.

For bounce and swimmers that line up, $\sigma_t/\langle t\rangle$ is 1 within the errors, so the simulation does not decide whether resetting helps them.

[Zhang and others](#ref-zhang) found before that resetting helps swimmers with long runs to leave a circular cavity, where they spend most of their time at the wall. We have not found a
comparison of wall rules.

In reality the way back takes time. [](resetting_returns.md) includes it.

## Run it

```sh
uv run python -m cases.resetting
```

Code: {src}`cases/resetting.py`.
