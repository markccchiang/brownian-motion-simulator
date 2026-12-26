# Resetting with a real trip back

**Question.** In [](resetting.md) a particle that starts over is back at once. How much of the gain is left if it has to travel?

## Model

Everything is as in [](resetting.md), except for the way back. At a reset, the particle stops searching and goes straight to its start at a steady speed $u$. Then it searches again.
It cannot find the target on the way: on the line and in the box, the straight way back never crosses it.

In the box, swimmers get a new random heading once they are back. Natural speeds to try are their own swimming speed $v$, and a quarter of it.

## Theory

**Mean time.** Let $t$ be the time of a try without interruptions, and $L(r)=\langle e^{-rt}\rangle$ the chance that it succeeds before the next reset. On average $1/L-1$ tries fail, and each one adds a trip back. With the mean distance $d(r)$ from the start at a
reset, {eq}`eq-restart` becomes

$$
T(r)=\frac{1-L(r)}{L(r)}\left(\frac1r+\frac{d(r)}u\right).
$$ (eq-return)

This holds for any search ([Pal, Kuśmierz and Reuveni](#ref-pal-home)). Both $L$ and $d$ can be measured *without* resetting: $d$ is the distance from the start at a random moment with density $re^{-rt}$, averaged over the tries still going on then.

**On a line.** The density of a particle that starts at $x_0$ and has not yet reached 0 follows from an image particle at $-x_0$. At a reset, with $\alpha=\sqrt{r/D}$ and $z=\alpha x_0$, it is

$$
q(x)=\frac{\alpha}{2}\,\frac{e^{-\alpha|x-x_0|}-e^{-\alpha(x+x_0)}}{1-e^{-z}},\qquad
d=\int_0^\infty|x-x_0|\,q\,\mathrm dx=\frac{1-ze^{-z}-e^{-2z}}{\alpha\,(1-e^{-z})} .
$$

With $L=e^{-z}$,

$$
T(r)=\frac{e^{z}-1}{r}+\frac{x_0}{u}\left(\frac{2\sinh z}{z}-1\right).
$$ (eq-return-line)

This is equation 9 of [Pal, Kuśmierz and Reuveni](#ref-pal-home). The second term grows with $r$, so the best rate is lower than with an instant return.

**When a few resets help.** For small $r$, {eq}`eq-return` becomes

$$
T(r)\approx\langle t\rangle+r\left(\langle t\rangle^2-\tfrac12\langle t^2\rangle+\frac{\langle t\rangle\,d(0)}u\right),
$$

where $d(0)$ is the mean distance from the start during a try. The bracket is negative if

$$
\frac{\sigma_t^2}{\langle t\rangle^2}>1+\frac{2\,d(0)}{u\,\langle t\rangle} .
$$ (eq-return-cv)

A slow way back therefore needs times that spread more than in {eq}`eq-cv`.

**A surprise without a target.** Follow free particles on a line that walk back to 0. Those still searching have the density $\frac\alpha2e^{-\alpha|x|}$ of {eq}`eq-reset-density`. In the steady state, the flow of walkers towards 0 at $x>0$ equals all resets beyond $x$. If a share $s$ of the particles is searching, their
density $w$ follows from

$$
u\,w(x)=s\,r\int_x^\infty\frac\alpha2e^{-\alpha y}\,\mathrm dy\quad\Rightarrow\quad w(x)=\frac{s\,r}{u\,\alpha}\cdot\frac\alpha2e^{-\alpha x} .
$$

The walkers have the same density as the searchers, up to a factor. So the density of all particles is {eq}`eq-reset-density` **at any speed**. Only the share on the way back depends on $u$. [Pal, Kuśmierz and Reuveni](#ref-pal-invariant) found this, for all times and not only the steady state.

## Result

![Resetting with a real trip back](../../results/resetting_returns.png)

- **On a line, the simulation follows {eq}`eq-return-line`.** At $u=D/x_0$, the shortest mean time is 2.0 times that of an instant return, and the best rate falls from $2.54\,D/x_0^2$ to $0.99\,D/x_0^2$.
- **The steady density is the same at all three speeds,** even when 61% of the particles are on their way back.
- **In the box, {eq}`eq-return` predicts the times with resetting** at all 40 points, within 2.2 standard errors.
- **Trapped swimmers still gain.** With push and a run length of 100, $vT$ falls from 424 to 92 if they return at their swimming speed, against 56 with an instant return.
- **Swimmers that turn more often don't.** At a run length of 4, the gain is gone if they return at their swimming speed.
- **Guided swimmers never gain,** and stay far ahead with $vT=8.0$.

With push and a run length of 100, resetting helps as long as the way back is faster than roughly 1/20 to 1/30 of the swimming speed. With half the step, times in the box are up to 11% shorter, and the pattern is the same.

A search in December 2026 found no study of swimmers in a box that need time to return.

## Run it

```sh
uv run python -m cases.resetting_returns
```

Code: {src}`cases/resetting_returns.py`.
