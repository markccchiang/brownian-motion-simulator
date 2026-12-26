# Why crowds let swimmers out faster

**Question.** In [](crowded_swimmers.md), swimmers that push on all walls leave faster in a crowd. We guessed that others knock them off the walls. Is that so?

## Model

Swimmers are disks of radius $R=0.1$ that cannot overlap, as in [](crowded_swimmers.md), with a run length of 4. The number $N$ in the chamber is constant, and the mean
escape time $T$ follows from {eq}`eq-little`. One that leaves is put back anywhere in the chamber, and others then push it to a free place. A swimmer counts as
**held** if it is within $R/2$ of a wall and heads into it.

Three effects of the crowd can be switched off:

- **Knocks at walls:** collisions do not move swimmers that are held.
- **Limited room at walls:** held swimmers pass through all others, so any number fits along a wall.
- **Shoves out:** collisions do not move swimmers in the exit outwards.

As a comparison, the same disks are run without swimming, so that they only diffuse.

## Theory: pressure drives disks out

Disks that only diffuse push on each other, and the crowd has a pressure. For hard disks at coverage $\phi$ and density $\rho$ it is $P=\rho\,k_BT\,Z(\phi)$, with
[Henderson's](#ref-henderson) approximation

$$
Z(\phi)=\frac{1+\phi^2/8}{(1-\phi)^2} .
$$ (eq-henderson)

The current flows down the pressure, not just down the density:

$$
\mathbf J=-\frac{D}{k_BT}\nabla P=-D\,\nabla(\rho Z) .
$$

So $\rho Z$ obeys the same equation as the density of disks that don't meet. If the exit is narrow, $\rho Z$ is nearly the same everywhere except close to it. The
number that leaves per unit of time is then $Z$ times larger than for the same number of disks that don't meet, whose escape time is $T_0$:

$$
T\approx\frac{T_0}{Z(\phi)} .
$$ (eq-pressure-time)

This is an estimate. The pressure of a large crowd is used right up to an exit that lets only one disk through at a time.

## Result

![Why crowds let swimmers out faster](../../results/crowd_causes.png)

$vT$ alone and at $\phi=0.5$:

| | Alone | In the crowd | Without shoves out |
| --- | --- | --- | --- |
| Push | 64.6 ± 0.9 | 44.9 ± 0.7 | 48.8 ± 1.0 |
| Bounce | 129.3 ± 3.0 | 73.7 ± 3.2 | 111.1 ± 4.2 |
| Lines up | 87.9 ± 1.8 | 61.4 ± 2.2 | 86.3 ± 2.4 |
| Not swimming | 241.9 ± 7.1 | 72.9 ± 1.4 | |

- **Knocks don't matter.** Without them, push takes 44.2 ± 0.9, the same as with them. Our guess was wrong.
- **Pressure lets everyone out faster, even disks that don't swim.** Their time falls by a factor of 3.3, and {eq}`eq-pressure-time` gives 4.1.
- **For bounce and swimmers that line up, shoves out are the main reason.** Without them, most or all of the change is gone.
- **For push, limited room at the walls probably matters too.** Alone, 45% of the swimmers are held at walls. At $\phi=0.5$ it is 21%, because the walls fill up. With unlimited
  room, push takes 47.5 ± 1.0, only 2 standard errors more. Without shoves out as well, it is 53.9 ± 1.1.

**A simple picture for push.** Only swimmers that are not held can find the exit. If they find it at the same rate in a crowd as alone, then $vT(1-h)$ is constant, where $h$ is
the share held. It is 35.7 alone and between 35.4 and 38.7 at all coverages. This fits, but does not prove it.

**What is left open.** Switching off both effects brings back a little under half of the change for push. Held swimmers that pass through others also thin out the crowd elsewhere, so the effects
cannot be separated cleanly.

**How exact this is.** With half the step, half the distance and another seed, times changed by up to 14%. For push, the effect of shoves out alone was then too small to be sure of. The other
conclusions stayed the same.

[Agranov and Meerson](#ref-agranov) treat interacting particles that diffuse through a small hole, with a similar equation for their density. For swimmers, we have not found this
question studied.

## Run it

```sh
uv run python -m cases.crowd_causes
```

Code: {src}`cases/crowd_causes.py`.
