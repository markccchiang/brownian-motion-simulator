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
  turners (`Dr = 0.01`) escape sooner, and at `v = 0.08` the faster turners do.

The formula has no walls that hold swimmers back. In the simulation, a wall stops a
particle but does not turn it, so a swimmer pushes against the wall until its heading
drifts away. This is a modelling choice, and other wall rules would give other escape
times.

The escape part uses steps of `sigma = 0.025`. In a check at four
settings, halving them shortened the escape time by up to 6%, with statistical errors of
about 2%, so expect these times to be a few percent too long.

The options `--speed`, `--turning`, `--steps` and `--dt` apply to the free-motion part.
The escape speeds and turning rates are constants at the top of
[`cases/self_propelled.py`](../cases/self_propelled.py).

Reading: Romanczuk and others on active Brownian particles; Bechinger and others on
active particles in complex environments.

---

[Home](../README.md) | Previous: [Forces and potentials](forces.md) | Next: [References](references.md)
