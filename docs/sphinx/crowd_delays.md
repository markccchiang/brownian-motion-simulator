# What holds guided swimmers back in a crowd

**Question.** In a crowd, swimmers that head straight for the exit leave much sooner than guided ones ([](crowded_swimmers.md)). Where do guided swimmers lose the time, and could a better wall save it?

## Model

Swimmers are disks of radius $R=0.1$ with a run length of 100, as in [](crowded_swimmers.md). They push on the exit wall and leave the others at 45°. To find out what would help, some get one or both of two skills:

- **They know the way to the wall:** until they first reach the exit wall, they head straight for it.
- **They slide the right way:** at the exit wall, a heading that points away from the exit is mirrored, so that they slide towards it.

Real swimmers do not have these skills. They show what is lost without them.

## Theory: splitting the escape time

**Time spent in a place.** The number of swimmers $N$ is constant, and $J$ of them leave per unit of time. If on average $N_i$ swimmers are in a state $i$, the argument of {eq}`eq-little` holds for each state by itself. The mean time that a
swimmer spends in it is

$$
T_i=\frac{N_i}J=\frac{N_i}N\,T, \qquad \sum_iT_i=T .
$$ (eq-parts)

So the share of swimmers in a state gives the time spent there, and the parts add up exactly. The states are:

1. before reaching the exit wall for the first time, where "reaching" means that the centre is within one diameter of it,
2. away from the wall again,
3. along the wall,
4. at the exit, within 0.4 of its middle.

**Moving or blocked.** In a step, a free swimmer advances by $v\,\Delta t$ along its heading $\mathbf e$, plus a random part that averages to zero. One that is blocked advances less. This splits the first part in two:

$$
T_\text{moving}=\int\frac{\dot{\mathbf r}\cdot\mathbf e}v\,\mathrm dt, \qquad T_\text{blocked}=T_1-T_\text{moving} .
$$ (eq-blocked)

$v\,T_\text{moving}$ is the distance swum before reaching the wall.

**A check.** A single swimmer that knows the way starts at a distance between 0.1 and 2.9 from the wall and swims straight until 0.2 is left. On average that is $2.7^2/(2\times2.8)=1.30$. The simulation gives 1.29.

## Result

![What holds guided swimmers back](../../results/crowd_delays.png)

$v$ times the mean time that guided swimmers spend in each part:

| $\phi$ | Moving, before the wall | Blocked, before the wall | Away again | Along the wall | At the exit | Sum |
| --- | --- | --- | --- | --- | --- | --- |
| Alone | 3.7 | 0.0 | 1.7 | 2.7 | 0.7 | 8.8 |
| 0.2 | 4.5 | 2.3 | 1.8 | 1.7 | 0.5 | 10.7 |
| 0.35 | 4.4 | 4.9 | 1.0 | 1.3 | 0.4 | 12.0 |
| 0.5 | 4.1 | 7.4 | 0.5 | 1.0 | 0.4 | 13.5 |

$vT$ with the two skills:

| | Alone | $\phi=0.2$ | $\phi=0.5$ |
| --- | --- | --- | --- |
| Guided | 8.81 ± 0.04 | 10.73 ± 0.25 | 13.46 ± 0.38 |
| Slides the right way | 6.12 ± 0.03 | 8.47 ± 0.04 | 12.08 ± 0.06 |
| Knows the way to the wall | 7.46 ± 0.04 | 7.02 ± 0.07 | 9.32 ± 0.05 |
| Both | 6.05 ± 0.03 | 6.58 ± 0.02 | 9.11 ± 0.01 |
| Heads straight for the exit | 2.22 ± 0.00 | 4.41 ± 0.01 | 7.66 ± 0.04 |

- **Swimmers lose the time in the queue before the wall.** The distance that they swim to it hardly changes. But at $\phi=0.5$ they are blocked for more than half of their escape time, mostly at 0.5 to 1.5 from the wall, behind those already there.
- **At the wall and the exit they spend *less* time than alone.** So the exit does not hold them up directly.
- **For single swimmers, sliding the right way helps most.** One-way ridges ([](guide_length.md)) do part of this.
- **In a dense crowd, knowing the way to the wall helps most.** Sliding the right way as well adds almost nothing. So a better exit wall can save only 10 to 14% at $\phi=0.5$.
- **A queue remains in any case.** Even swimmers that head straight for the exit are blocked for more than half of the time at $\phi=0.5$.

**What this does not show.** Swimmers that know the way also arrive heading straight into the wall, and then slide more slowly. The two effects are not separated.

**How exact this is.** With half the step and another seed, times changed by up to 1% alone, 6% at 20% covered and 15% at 50%, where they were longer. The pattern is the same: at 50% guided swimmers took 14.85 (error 0.31),
of which they were blocked for 8.7. Sliding the right way then saved 14% there instead of 10%, and knowing the way 30%.

Swimmers are known to crowd at walls and hold each other up there ([Yang and others](#ref-yang)). We have not found their escape time split in this way, but the search was short.

## Run it

```sh
uv run python -m cases.crowd_delays
```

Code: {src}`cases/crowd_delays.py`.
