[Home](../README.md) | Next: [Studies](studies.md)

# Two-chamber video

`Brownian_motion.py` simulates particles in a box split in two by a wall with a small
gate, and saves a video.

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

The box, wall and gate positions are constants at the top of [`simulation.py`](../simulation.py).

The default step is coarse next to the gate, which slows the escape from a chamber.
Before using the video settings to measure rates, see
[Gate width](walls-and-gates.md#gate-width).

---

[Home](../README.md) | Next: [Studies](studies.md)
