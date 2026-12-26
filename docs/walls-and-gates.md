[Home](../README.md) | Previous: [Free motion](free-motion.md) | Next: [Forces and potentials](forces.md)

# Walls and gates

Particles that meet absorbing or reflecting boundaries.

## First passage

```sh
uv run python -m cases.first_passage
```

Particles start at `x0` and are removed when they first reach `x = 0`. The
fraction left at time `t` is `erf(x0 / sqrt(4 D t))`.

Checking only where each step ends leaves too many survivors, because it misses
particles that touch the boundary and return within a step. For a step from `a`
to `b`, that happens with probability `exp(-a b / (D dt))`. Including it removes
the error.

![First passage](../results/first_passage.png)

The mean time to reach `x = 0` is infinite. [Stochastic resetting](active-motion.md#stochastic-resetting) makes it finite.

Reading: Redner, *A Guide to First-Passage Processes*; Risken, *The Fokker-Planck
Equation*.

## Closed box

```sh
uv run python -m cases.closed_box
```

Particles start at one point in the right chamber with the gate closed. The density
along `x` is a sum of cosine waves, each decaying at its own rate, and ends up
uniform. The slowest wave decays with time constant `L^2 / (pi^2 D)`, about 182 for
the chamber length `L = 3`.

![Closed box](../results/closed_box.png)

Reading: Berg; Gardiner.

## Gate width

```sh
uv run python -m cases.gate_width
```

This study uses the two-chamber box, with particles spread evenly over the right
chamber at the start. For a chamber of length `L = 3` and height `H = 4` and a
gate of width `w`, the mean time to first reach the gate is

```
T = (L H / D) * [ L / (3 H) + (1/pi) ln(1 / sin(pi w / (2 H))) ]
```

For a small gate it grows as `ln(1/w)`, the narrow-escape law. For a fully open
side it is the 1-D result `L^2 / (3 D)`. The formula is not new:
it is the result of Rupprecht and others (2015) for a rectangle, without their small
corrections for finite depth. It was rederived for this project before that paper was
found, and agrees with a separate grid solution to about 0.02%.

If particles can return, the left chamber fills as `(1 - exp(-t/T)) / 2` when the
gate is small, with the same `T`.

![Gate width](../results/gate_width.png)

**Step size matters.** The video's step of 0.1 is coarse next to its 0.4 gate:
it makes the escape time about 28% too long. The error shrinks roughly in
proportion to the step, to about 6% at 0.025, so use small steps or extrapolate
to zero when measuring rates.

Reading: Rupprecht and others; Holcman and Schuss; Schuss, Singer and Holcman, all on
escape through small openings.

---

[Home](../README.md) | Previous: [Free motion](free-motion.md) | Next: [Forces and potentials](forces.md)
