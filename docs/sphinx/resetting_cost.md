# What resetting costs

**Question.** How much work does it take to start a search over, and is it worth it?

## Model

The searches are those of [](resetting.md) and [](resetting_returns.md), with resets at the rate $r$. All work is in units of $k_BT$. Three parts are studied:

1. **On a line.** A steady force drags the particle back to its start, at the distance $x_0$ from the target.
2. **One reset in a harmonic trap,** without a target. After the reset the particle is not exactly at its start, but normally distributed around it, with the standard deviation $s$.
3. **In the box.** Swimmers go back to the middle of the chamber at their own speed $v$.

## Theory

**Dragging.** To drag a particle at the mean speed $u$ takes the force $k_BTu/D$, so a way back of length $d$ costs $ud/D$. The time it takes is random, with mean $d/u$ and an inverse Gaussian distribution. By the results on [](resetting_returns.md), the mean length of all ways back is

$$
\ell=x_0\left(\frac{2\sinh z}{z}-1\right),\qquad z=x_0\sqrt{r/D},
$$ (eq-way-length)

and the search takes the mean time $T=(e^z-1)/r+\ell/u$. With the work $W=u\ell/D$, the speed can be replaced:

$$
T=\frac{e^z-1}{r}+\frac{\ell^2}{DW} .
$$ (eq-reset-tradeoff)

This is the trade-off of [Pal and others (2023)](#ref-pal-cost). For a given $W$, one rate makes $T$ shortest. An instant return needs infinite work.

**A sudden trap.** A trap with the stiffness $k$ (over $k_BT$) is switched on for a while, then off. Switching on costs $\tfrac12kx^2$, and switching off gives back the same with the new $x$. In a steady cycle, $\langle x^2\rangle$ grows by $2D/r$ while the particle is free, and the trap removes it again. So

$$
\langle W\rangle=\frac{k}{2}\cdot\frac{2D}{r}=\frac{kD}{r}=\frac{D}{r\,s^2} ,
$$ (eq-sudden-reset)

however long the trap is on. The last step holds if it is on long enough for equilibrium, $s^2=1/k$. [Olsen and others (2024)](#ref-olsen) derived this.

**The least work.** Before a reset the particle has the exponential density of [](resetting.md), blurred by $s$, and afterwards a normal one. As on the page [](entropy.md), a reset must cost at least the entropy that it removes. For small $s$,

$$
W_\text{min}=\ln(2e)-\tfrac12\ln(2\pi e)-\ln\!\left(s\sqrt{r/D}\right) .
$$ (eq-least-reset)

It grows only with the logarithm of $1/s$, while {eq}`eq-sudden-reset` grows as $1/s^2$.

**Knowing the time.** If the time $t$ since the last reset is known, the density is normal, with variance $s^2+2Dt$. A trap that is matched to it and then slowly stiffened needs only

$$
W_\text{min}=\left\langle\tfrac12\ln\!\left(1+\frac{2Dt}{s^2}\right)\right\rangle .
$$ (eq-least-known)

[Goerlich and others](#ref-goerlich) approached a slow limit of this kind in an experiment. The difference to {eq}`eq-least-reset` is the mean information that $t$ gives about $x$, which is 0.22 for small $s$. As in the [information engine](information_engine.md), it can be turned into work.

**In a hurry.** The best trap for a known $t$ makes the width shrink from $w=\sqrt{s^2+2Dt}$ to $s$ at a steady rate. This is the [information engine](information_engine.md) run backwards. Within a time $\tau$ it costs

$$
\langle W\rangle=W_\text{min}+\frac{\left\langle(w-s)^2\right\rangle}{D\tau} .
$$ (eq-hurried-reset)

**The bound of the second law with resetting.** [Fuchs, Goldt and Seifert (2016)](#ref-fuchs) follow the entropy of a whole crowd that is reset at random moments. For a free particle, their least power is

$$
r\int p(x)\ln\frac{p(0)}{p(x)}\,\mathrm dx=r\,\langle|x|\rangle\sqrt{r/D}=r ,
$$

which is exactly 1 $k_BT$ per reset. This is less than {eq}`eq-least-reset` for small $s$, as it does not contain how exactly each particle is put back.

**Swimmers.** The force that drives a swimmer does the work $v/D$ times the distance moved along its heading, as on the page [](sorting_cost.md). A swimmer held by a wall does none. At full power all the time, the work is $v/D$ times $vT$ instead.

## Solving it

- **The line** uses the steps of [](resetting.md). The time of each way back is drawn from its exact distribution.
- **The traps** use the exact solution for a fixed stiffness. The best trap changes in 1000 small jumps.
- **The box** uses the swimmers of [](guided_checks.md). The work is added up step by step. Counting it does not change the paths.

## Result

![What resetting costs](../../results/resetting_cost.png)

- **The line** follows {eq}`eq-reset-tradeoff`, within 2.7 standard errors at 16 combinations of rate and speed. With 10 $k_BT$ the shortest time is 19% longer than with free resets, and with 100 $k_BT$ 2%.
- **A sudden trap** follows {eq}`eq-sudden-reset`. For $s=0.1\sqrt{D/r}$ it costs 100.0 ± 0.6, about 39 times the least work of 2.58.
- **The best trap** follows {eq}`eq-hurried-reset`: 20.0 ± 0.3 within $0.1/r$ and 2.55 ± 0.01 within $10/r$, against a least work of 2.38 if the time is known.
- **Swimmers that push do more work on the fluid if they are reset.** With a run length of 100 and one reset per 2 units of length, $vT$ falls from 416 to 91, but the work grows from 158 to 1137.
- **At full power they save.** The same swimmers then need 1460 instead of 6660.
- **Guided swimmers are the cheapest,** with 96 on the fluid and 127 at full power, without any resets.

**Why the two counts differ.** Without resets, swimmers with long runs spend most of their time pressed against a wall. This takes time but no work on the fluid. Resetting frees them, and then they swim. Whether that saves energy depends on what a swimmer burns while it is stuck.

**How exact this is.** With half the step and another seed, times and work in the box changed by at most 4% in the six settings tested. Swimmers are assumed to go straight back, and steering is not counted.

A short search found no other study of this cost for swimmers that leave a chamber.

## Run it

```sh
uv run python -m cases.resetting_cost
```

Code: {src}`cases/resetting_cost.py`.
