[Home](../README.md) | Previous: [Forces and potentials](forces.md) | Next: [References](references.md)

# Active motion

Particles that swim as well as diffuse, such as bacteria or self-driven colloids.

## Self-propelled particles

```sh
uv run python -m cases.self_propelled
```

Each particle swims at a steady speed `v` in the direction it is heading. The heading
turns at random, with rotational diffusion constant `Dr`, and the particle also
diffuses as usual with `D`. This is the active Brownian particle model.

**Free motion.** In 2-D the mean squared displacement is

```
4 D t + (2 v^2 / Dr) [t - (1 - exp(-Dr t)) / Dr]
```

With strong swimming, the motion is diffusive at first, then ballistic, then diffusive
again with a larger constant `D' = D + v^2 / (2 Dr)`.

**Escape through the gate.** Swimmers start evenly spread over the right chamber of
the two-chamber box, with random headings. The study measures the mean time to first
pass the 0.4-wide gate. It compares this with the [gate-width](walls-and-gates.md#gate-width)
formula, using `D'` in place of `D`.

![Self-propelled particles](../results/self_propelled.png)

- Swimming always shortened the escape at the speeds tried, by up to 3.5 times.
- The effective-diffusion formula fails once the run length `v / Dr` is no longer small
  compared with the gate: it predicts escapes that are much too fast. With `Dr = 0.01`
  and `v = 0.08`, swimmers take about 27 times longer than it says.
- Turning slowly helps slow swimmers, but not fast ones. At `v = 0.02` the slower
  turners (`Dr = 0.01`) escape sooner, and at `v = 0.08` the faster turners do. The
  [next study](#best-turning-rate) follows this up.

The formula has no walls that hold swimmers back. In the simulation, a wall stops a
particle but does not turn it, so a swimmer pushes against the wall until its heading
drifts away. This is a modelling choice, and the next study shows that it matters.

The escape part uses steps of `sigma = 0.025`. In a check at four
settings, halving them shortened the escape time by up to 6%, with statistical errors of
about 2%, so expect these times to be a few percent too long.

The options `--speed`, `--turning`, `--steps` and `--dt` apply to the free-motion part.
The escape speeds and turning rates are constants at the top of
[`cases/self_propelled.py`](../cases/self_propelled.py).

Reading: Romanczuk and others on active Brownian particles; Bechinger and others on
active particles in complex environments.

## Best turning rate

```sh
uv run python -m cases.turning_rate     # uses most CPU cores for about a minute
```

Is there a turning rate that gives the fastest escape? This study scans `Dr` from 0.001
to 0.5 at four speeds, in the same box and gate, for two wall rules:

- **Push:** a wall stops a swimmer but does not turn it, as above.
- **Bounce:** a swimmer that hits a wall is turned to head away from it, at the mirrored
  angle.

![Best turning rate](../results/turning_rate.png)

**With push, there is a clear best rate.** It rises with speed, roughly as `v^0.6` over
this range:

| Speed `v` | Best `Dr` (68% range) | Run length `v / Dr` | Shortest escape time |
| --- | --- | --- | --- |
| 0.02 | 0.022 (0.021 to 0.023) | 0.9 | 1580 ± 18 |
| 0.04 | 0.031 (0.030 to 0.032) | 1.3 | 1045 ± 12 |
| 0.08 | 0.047 (0.047 to 0.048) | 1.7 | 588 ± 7 |
| 0.16 | 0.077 (0.075 to 0.079) | 2.1 | 333 ± 4 |

The ranges cover statistical error only. The best rate comes from a parabola fitted to
up to five points of the scan, so the choice of points adds some uncertainty.

**With bounce, there is no clear best rate.** The escape time levels off for slow turning
and only rises for fast turning. So the optimum depends on how walls treat swimmers, not
on swimming alone.

A likely explanation is that turning has two effects. Fast turning makes swimming less
effective, under either rule. Slow turning leaves swimmers stuck against walls for a time
of order `1 / Dr`, but only under the push rule. At the best rate, pushing swimmers
escape sooner than bouncing ones, perhaps because they slide along the wall to the gate.
The study does not test these explanations directly.

The default step is `sigma = 0.05`. A repeat with `--sigma 0.025`, 4,000 particles and
another seed gave best rates within about 7% of these, and again no clear optimum for
bounce. The escape times themselves were typically 6% shorter, and up to 10%, so expect
the times above to be too long by about that much or slightly more.

---

[Home](../README.md) | Previous: [Forces and potentials](forces.md) | Next: [References](references.md)
