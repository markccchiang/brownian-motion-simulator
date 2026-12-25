# Brownian motion simulator

Simulates 2-D Brownian motion in a box split into two chambers by a wall with a
small gate, and saves the result as a video. All particles start at the same
point in the right chamber and reach the left one only through the gate.

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run
this in the project folder:

```sh
uv sync
```

This creates `.venv` with the right Python version and dependencies. You don't
need to install ffmpeg: the system copy is used if there is one, otherwise the
one bundled with `imageio-ffmpeg`.

## Usage

```sh
uv run Brownian_motion.py
```

This writes `brownian-2d-1.mp4` to the current folder, replacing any existing
file of that name. To change the settings:

```sh
uv run Brownian_motion.py --particles 1000 --steps 600 --seed 1 --output long-run.mp4
```

| Option | Default | Meaning |
| --- | --- | --- |
| `-o`, `--output` | `brownian-2d-1.mp4` | Output video |
| `-n`, `--particles` | `500` | Number of particles |
| `-s`, `--steps` | `100` | Number of time steps |
| `--sigma` | `0.1` | Standard deviation of a step in x and y (at most 0.3) |
| `--fps` | `15` | Frames per second |
| `--seed` | random | Random seed, for repeatable runs |

## How it works

At each time step, every particle moves by a normally distributed random amount
in x and y. Particles that would pass through a wall are reflected back. For the
dividing wall, the script finds where the particle's path meets the wall and
lets it through only if that point is inside the gate.

The box, wall and gate positions are constants at the top of `simulation.py`.

## Studies

Each study compares the simulation with a textbook formula. Run them from the
project folder:

```sh
uv run python -m cases.free_diffusion
uv run python -m cases.first_passage
uv run python -m cases.gate_width      # uses most CPU cores for under a minute
uv run python -m cases.constant_drift
uv run python -m cases.harmonic_trap
uv run python -m cases.langevin
uv run python -m cases.closed_box
```

Each one saves a plot and CSV files in `results/`, replacing those of the last
run. The CSV files start with the parameters and seed used, and list standard
errors. All studies accept `--particles`, `--diffusion`, `--seed` and
`--output-dir`; add `--help` to see the rest.

A particle with diffusion constant `D` moves by a normally distributed amount
with standard deviation `sigma = sqrt(2 D dt)` along each axis in a time step
`dt`. The default `D = 0.005` with `dt = 1` gives the video's `sigma = 0.1`.

### Free diffusion

With no walls, the mean squared displacement in 2-D is `4 D t`, and the final
positions are Gaussian with variance `2 D t` along each axis. The script also
fits `D` from the simulated paths.

![Free diffusion](results/free_diffusion.png)

Reading: Reif, *Fundamentals of Statistical and Thermal Physics*; Berg, *Random
Walks in Biology*.

### First passage

Particles start at `x0` and are removed when they first reach `x = 0`. The
fraction left at time `t` is `erf(x0 / sqrt(4 D t))`.

Checking only where each step ends leaves too many survivors, because it misses
particles that touch the boundary and return within a step. For a step from `a`
to `b`, that happens with probability `exp(-a b / (D dt))`. Including it removes
the error.

![First passage](results/first_passage.png)

Reading: Redner, *A Guide to First-Passage Processes*; Risken, *The Fokker-Planck
Equation*.

### Gate width

This study uses the two-chamber box, with particles spread evenly over the right
chamber at the start. For a chamber of length `L = 3` and height `H = 4` and a
gate of width `w`, the mean time to first reach the gate is

```
T = (L H / D) * [ L / (3 H) + (1/pi) ln(1 / sin(pi w / (2 H))) ]
```

For a small gate it grows as `ln(1/w)`, the narrow-escape law. For a fully open
side it is the 1-D result `L^2 / (3 D)`. The formula was derived for this
project and agrees with a separate grid solution to about 0.02%.

If particles can return, the left chamber fills as `(1 - exp(-t/T)) / 2` when the
gate is small, with the same `T`.

![Gate width](results/gate_width.png)

**Step size matters.** The video's step of 0.1 is coarse next to its 0.4 gate:
it makes the escape time about 28% too long. The error shrinks roughly in
proportion to the step, to about 6% at 0.025, so use small steps or extrapolate
to zero when measuring rates.

Reading: Holcman and Schuss on the narrow escape problem.

### Constant drift

Particles drift down at speed `v` onto a floor, as in sedimentation. The density
settles to the exponential `(v / D) exp(-v z / D)`. With `v = m g / gamma` and
`D = kT / gamma`, this is the barometric formula `exp(-m g z / kT)`. The plot also
compares the density during the fall with the exact time-dependent solution.

Finite steps raise the settled mean height by `v dt / 2`, or 0.25% by default.

![Constant drift](results/constant_drift.png)

Reading: Reif; Risken.

### Harmonic trap

A spring force `-k x` pulls particles back at a rate `k / gamma` (the Ornstein-Uhlenbeck
process). From a start at `x0`, the mean position is `x0 exp(-k t / gamma)`, and the
variance is `(kT / k) (1 - exp(-2 k t / gamma))`.

Finite steps raise the settled variance by a factor `1 / (1 - k dt / (2 gamma))`, or
0.5% by default.

![Harmonic trap](results/harmonic_trap.png)

Reading: Risken; Gardiner, *Stochastic Methods*.

### Langevin motion with inertia

The other studies ignore inertia. Here particles have a velocity, which friction
damps at a rate `b = gamma / m` and random kicks restore. In 2-D the mean squared
displacement is `4 D [t - (1 - exp(-b t)) / b]`, with `D = kT / (m b)`. For
`t << 1 / b` this is ballistic, `2 (kT / m) t^2`; for `t >> 1 / b` it is diffusive,
`4 D t`. The velocity correlation decays as `exp(-b t)`.

![Langevin motion](results/langevin.png)

Reading: Reif.

### Closed box

Particles start at one point in the right chamber with the gate closed. The density
along `x` is a sum of cosine waves, each decaying at its own rate, and ends up
uniform. The slowest wave decays with time constant `L^2 / (pi^2 D)`, about 182 for
the chamber length `L = 3`.

![Closed box](results/closed_box.png)

Reading: Berg; Gardiner.

## Code layout

| Path | Contents |
| --- | --- |
| `Brownian_motion.py` | Makes the video |
| `simulation.py` | Particle motion, walls and gate |
| `analysis.py` | Error bars, textbook formulas and CSV output |
| `cases/` | One script per study |
| `tests/` | Checks of each study against its formula: `uv run pytest` |
