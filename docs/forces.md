[Home](../README.md) | Previous: [Walls and gates](walls-and-gates.md) | Next: [Active motion](active-motion.md)

# Forces and potentials

Particles that feel a steady force or sit in a potential, with inertia ignored.

## Constant drift

```sh
uv run python -m cases.constant_drift
```

Particles drift down at speed `v` onto a floor, as in sedimentation. The density
settles to the exponential `(v / D) exp(-v z / D)`. With `v = m g / gamma` and
`D = kT / gamma`, this is the barometric formula `exp(-m g z / kT)`. The plot also
compares the density during the fall with the exact time-dependent solution.

Finite steps raise the settled mean height by `v dt / 2`, or 0.25% by default.

![Constant drift](../results/constant_drift.png)

Reading: Reif; Risken.

## Harmonic trap

```sh
uv run python -m cases.harmonic_trap
```

A spring force `-k x` pulls particles back at a rate `k / gamma` (the Ornstein-Uhlenbeck
process). From a start at `x0`, the mean position is `x0 exp(-k t / gamma)`, and the
variance is `(kT / k) (1 - exp(-2 k t / gamma))`.

Finite steps raise the settled variance by a factor `1 / (1 - k dt / (2 gamma))`, or
0.5% by default.

![Harmonic trap](../results/harmonic_trap.png)

Reading: Risken; Gardiner, *Stochastic Methods*.

## Double well

```sh
uv run python -m cases.double_well
```

Particles sit in one of two wells, at `x = -a` and `x = a`, separated by a barrier of
height `B` (in units of `kT`):

```
U(x) / kT = B [(x / a)^2 - 1]^2
```

Random kicks sometimes carry a particle over the barrier. The study measures the mean
time to first reach one well from the other, and compares it with two results:

- The exact time, valid for any barrier. The first integral runs over `y` from `-a` to
  `a`, and the second over `z` from minus infinity to `y`:

  ```
  T = (1/D) ∫ dy exp(U(y) / kT) ∫ dz exp(-U(z) / kT)
  ```

- Kramers' formula, valid for high barriers:

  ```
  T = pi a^2 exp(B) / (2 sqrt(2) B D)
  ```

Kramers' formula shows the main effect, that the time grows as `exp(B)`. For lower
barriers it is too short: by about 20% at 2 kT and 8% at 6 kT.

![Double well](../results/double_well.png)

The time step is set for each barrier as a fraction, `--resolution`, of the relaxation
time in a well. In a check with 10,000 particles, the default of 0.02 made the crossing
time about 3% too long at 1 kT. No error was detected at 2, 4 and 5 kT, with statistical
errors of 1%. Lower the value for more accuracy.

Reading: Risken; Hänggi, Talkner and Borkovec on reaction-rate theory.

---

[Home](../README.md) | Previous: [Walls and gates](walls-and-gates.md) | Next: [Active motion](active-motion.md)
