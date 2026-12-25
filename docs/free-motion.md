[Home](../README.md) | Previous: [Studies](studies.md) | Next: [Walls and gates](walls-and-gates.md)

# Free motion

Particles far from any wall, without and with inertia.

## Free diffusion

```sh
uv run python -m cases.free_diffusion
```

With no walls, the mean squared displacement in 2-D is `4 D t`, and the final
positions are Gaussian with variance `2 D t` along each axis. The script also
fits `D` from the simulated paths.

![Free diffusion](../results/free_diffusion.png)

Reading: Reif, *Fundamentals of Statistical and Thermal Physics*; Berg, *Random
Walks in Biology*.

## Langevin motion with inertia

```sh
uv run python -m cases.langevin
```

The other studies ignore inertia. Here particles have a velocity, which friction
damps at a rate `b = gamma / m` and random kicks restore. In 2-D the mean squared
displacement is `4 D [t - (1 - exp(-b t)) / b]`, with `D = kT / (m b)`. For
`t << 1 / b` this is ballistic, `2 (kT / m) t^2`; for `t >> 1 / b` it is diffusive,
`4 D t`. The velocity correlation decays as `exp(-b t)`.

![Langevin motion](../results/langevin.png)

Reading: Reif.

---

[Home](../README.md) | Previous: [Studies](studies.md) | Next: [Walls and gates](walls-and-gates.md)
