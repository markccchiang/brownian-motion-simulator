# Checks on the guided rule

**Question.** Does the gain in the box survive when the model changes?

## Model

The standard case is a point swimmer following {eq}`eq-abp` in [](self_propelled.md), with an exit 0.4 wide in the middle of a wall. One thing
changes at a time.

**Size.** The swimmer is a disk of radius $R$. Its centre stays at least $R$ from the walls and from the two edges
$\mathbf c$ of the exit:

$$
|\mathbf r-\mathbf c|\ge R .
$$

When it hits an edge, the direction away from the "wall" is $\mathbf n=(\mathbf r-\mathbf c)/|\mathbf r-\mathbf c|$. It
has left once its centre passes the exit wall.

**Exit position.** The exit is moved half the way to the corner, or into it.

**Speed.** Swimming 8 times faster makes ordinary diffusion unimportant ($\mathrm{Pe}=384$).

**Tumbling.** Instead of turning gradually, the heading jumps to a random direction at a rate $D_r=v/\ell$. The chance
of a jump in one step is

$$
P=1-e^{-D_r\Delta t} .
$$

A jump erases the old direction, so $\langle\mathbf e(0)\cdot\mathbf e(t)\rangle=e^{-D_rt}$. This is the same as for
gradual turning, and so is the free motion {eq}`eq-active-msd` in [](self_propelled.md). Only the paths differ.

## Comparing rules fairly

Each rule has its own best run length, so each is run at several and judged by its shortest time:

$$
T^*_\text{rule}=\min_\ell T_\text{rule}(\ell), \qquad
G=\frac{\min\left(T^*_\text{push},\ T^*_\text{bounce},\ T^*_\text{line up}\right)}{T^*_\text{guided}} .
$$ (eq-gain)

The gain $G$ says how many times faster the guided rule is than the best single rule. Its relative error combines
those of the two times:

$$
\left(\frac{\delta G}{G}\right)^2=\left(\frac{\delta T^*_\text{single}}{T^*_\text{single}}\right)^2
+\left(\frac{\delta T^*_\text{guided}}{T^*_\text{guided}}\right)^2 .
$$

## Result

![Checks on the guided rule](../../results/guided_checks.png)

Gain $G$ for two guided rules. Both push on the exit wall. On the other walls, swimmers bounce or leave at 45°:

| Case | Bounce elsewhere | 45° elsewhere |
| --- | --- | --- |
| Standard | 3.8 | 5.6 |
| Disks, $R=0.05$ | 4.3 | 6.9 |
| Disks, $R=0.1$ | 4.1 | 6.4 |
| Disks, $R=0.15$ | 4.5 | 6.8 |
| Exit off centre | 2.8 | 4.0 |
| Exit in a corner | about 1.2 | about 2.0 |
| 8 times faster | 4.3 | 6.8 |
| Tumbling | 4.0 | 6.7 |

With steps continued to 0, the gains are 3.5 and 5.4 for the standard case and about 2.2 and 3.3 off centre, see [](zero_step.md).

- **Size, speed and the way of turning** leave the gain at about 4 to 7.
- **The exit's position matters.** Swimmers that line up with the walls are led into a corner, so a single rule
  already works well there.

The errors of the gains are up to about 10%, and halving the step changed them by up to about 17%. The corner values
come from a larger run than the figure, as the
{src}`study notes <docs/active-motion.md>` explain.

## Run it

```sh
uv run python -m cases.guided_checks
```

Code: {src}`cases/guided_checks.py`.
