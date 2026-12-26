# Wall sliding

**Question.** Why is there a best turning rate only when walls hold swimmers?

## Model

Swimmers follow {eq}`eq-abp` in [](self_propelled.md). Each wall can follow push or bounce, as defined in [](turning_rate.md). The dividing wall
contains the gate, and the outer walls are the other three:

| Rule | Dividing wall | Outer walls |
| --- | --- | --- |
| Push | push | push |
| Bounce | bounce | bounce |
| Push on dividing wall only | push | bounce |
| Bounce on dividing wall only | bounce | push |

## Why walls can help and hurt

Under push, let $\psi$ be the angle between the heading and a flat wall. While the heading points into the wall,
the swimmer slides along it at speed

$$
v_\parallel = v\cos\psi .
$$

It leaves only once its heading has turned away. Changing the heading by an angle of order 1 takes a time of
order $1/D_r$, so a held swimmer slides a distance of order $v/D_r=\ell$. This has two effects:

- **On the dividing wall it helps.** Sliding carries the swimmer past the gate.
- **On the outer walls it hurts.** There is no gate, so time of up to order $1/D_r$ is lost.

These are estimates of size only, not exact results.

## What is measured

- **Stay at a wall** (gate closed): it starts within 0.1 of a wall and ends more than 0.3 from every wall.
- **Arrival along the wall:** the share of swimmers that enter the half circle of radius 0.6 around the gate
  within 0.1 of the dividing wall.

## Result

![Wall sliding](../../results/wall_sliding.png)

Mean escape times at $v=0.08$:

| $D_r$ | Push | Bounce | Push on dividing wall only | Bounce on dividing wall only |
| --- | --- | --- | --- | --- |
| 0.001 | $4216\pm54$ | $851\pm10$ | $146\pm1$ | not run |
| 0.02 | $659\pm8$ | $834\pm9$ | $197\pm2$ | $5762\pm68$ |
| 0.05 | $604\pm7$ | $826\pm9$ | $295\pm3$ | $1915\pm22$ |
| 0.5 | $1167\pm13$ | $1310\pm15$ | $1076\pm12$ | $1422\pm16$ |

- Letting only the outer walls turn swimmers away removes the long times of slow turners.
- Letting only the dividing wall turn them away makes escape far slower.
- So the best rate under push is a compromise: slow turning guides better, but traps longer.

The mean stay grows for slow turners, but by less than $1/D_r$. It counts all stays equally, so many short ones may
hide a few long ones.

## Run it

```sh
uv run python -m cases.wall_sliding
```

Code: {src}`cases/wall_sliding.py`. Related work: [Moen and others](#ref-moen), [Souzy and others](#ref-souzy).
