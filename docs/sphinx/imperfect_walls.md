# Imperfect walls

**Question.** The guided rule needs an exit wall that holds swimmers and other walls that don't. How much of the gain is left if
they do this only some of the time?

## Model

Swimmers follow {eq}`eq-abp` in [](self_propelled.md) in the standard box of [](guided_checks.md). Other walls turn them away at
45°. Four imperfections are added.

**Visits.** What a wall does is decided once per visit, not once per step. A visit starts when a swimmer hits the wall, and ends when it
heads away and is farther than 0.2 from it. Deciding at every step would make the result depend on $\Delta t$, because a swimmer that
pushes against a wall hits it many times.

**1. The exit wall misses swimmers.** It turns away a share $f$ of its visitors, at random angles. If each visit is independent, the
mean number of visits until one is held is

$$
1+f+f^2+\dots=\frac1{1-f}.
$$ (eq-visits)

**2. It lets go early.** While a held swimmer pushes, it is released at a steady rate $v/\Lambda$, so that it swims a distance
$\Lambda$ on average. The chance in one step, and the chance of still being held after swimming a distance $x$, are

$$
P=1-e^{-v\Delta t/\Lambda},\qquad S(x)=e^{-x/\Lambda}.
$$ (eq-release)

**3. The other walls leak.** They hold a share $g$ of their visitors, which then push until their heading turns away. That takes a time
of order $1/D_r=\ell/v$, so slow turners lose most.

**4. Scattered angles.** The exit wall turns each visitor to an angle drawn from a normal distribution with mean $\mu$ and standard
deviation $\sigma_a$. If the angle is negative, the swimmer still points into the wall and is held. The chance of that is

$$
P(\text{held})=\frac12\left[1-\operatorname{erf}\!\left(\frac{\mu}{\sqrt2\,\sigma_a}\right)\right],
$$ (eq-held)

which is 0.02 for 20° ± 10°, but 0.16 for 20° ± 20° and 0.31 for 20° ± 40°.

The gain $G$ is {eq}`eq-gain` in [](guided_checks.md), always against the best single rule with *perfect* walls. Best run lengths are found in a
first search and run again with new random numbers.

## Result

![Imperfect walls](../../results/imperfect_walls.png)

| Imperfection | $G$ |
| --- | --- |
| None | 5.7 times |
| Exit wall turns away 20%, 40%, 80% of its visitors | 5.0, 3.9, 1.8 |
| Exit wall lets go after swimming 8, 4, 1 on average (the wall is 4 long) | 4.4, 3.4, 1.7 |
| Other walls trap 5%, 10%, 40% of their visitors | 3.4, 2.9, 1.8 |
| Swimmers leave the exit wall at 0 ± 20, 20 ± 20, 40 ± 20 degrees | 3.1, 1.5, 0.8 |
| Three together: 10% turned away, let go after 16, 10% trapped | 2.4 |
| Three together: 20%, after 8, 20% | 1.4 |
| Three together: 40%, after 4, 40% | 0.9 |

- **The exit wall can fail often.** Swimmers that it misses come back, which costs {eq}`eq-visits` visits instead of one.
- **It has to hold them long enough.** By {eq}`eq-release`, $\Lambda$ must be about the length of the wall or more to keep more than half of the gain.
- **The other walls must hardly ever trap swimmers.** Trapping 5% lowers the gain from 5.7 to 3.4. Faster turning frees trapped swimmers, but also
  makes them leave the exit wall. So a best run length appears again, about 4 to 25.
- **Scattered angles help**, as {eq}`eq-held` suggests: some swimmers stay pointed into the wall and slide to the exit.
- **Small faults add up.**

Half the step and another seed changed the times by up to 14% and the gains by up to about 10%. The distance that ends a visit changed the times
checked by up to about 15%, between 0.1 and 0.4. These are simple models, not measurements of real walls.

## Run it

```sh
uv run python -m cases.imperfect_walls
```

Code: {src}`cases/imperfect_walls.py`. Reading: [Souzy and others](#ref-souzy), [Angelani](#ref-angelani).
