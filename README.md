# Brownian motion simulator

[![Tests](https://github.com/markccchiang/brownian-motion-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/markccchiang/brownian-motion-simulator/actions/workflows/tests.yml)

Simulates Brownian motion and checks it against textbook results. It has two parts:

- A **video** of particles spreading through a box split into two chambers by a wall
  with a small gate.
- Thirty-seven **studies**, from free diffusion to self-propelled particles. Nineteen
  of them are compared with theory.

![Double well](results/double_well.png)

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run
this in the project folder:

```sh
uv sync
```

This creates `.venv` with the right Python version and dependencies. You don't
need to install ffmpeg: the system copy is used if there is one, otherwise the
one bundled with `imageio-ffmpeg`.

## Quick start

```sh
uv run Brownian_motion.py               # save the video as brownian-2d-1.mp4
uv run python -m cases.double_well      # run one study and save it in results/
```

## Documentation

| Page | Contents |
| --- | --- |
| [Two-chamber video](docs/video.md) | Options and how the simulation works |
| [Studies](docs/studies.md) | List of all studies, how to run them, units and time steps |
| [Free motion](docs/free-motion.md) | Free diffusion, Langevin motion with inertia, single-file diffusion |
| [Walls and gates](docs/walls-and-gates.md) | First passage, closed box, gate width |
| [Forces and potentials](docs/forces.md) | Constant drift, harmonic trap, double well, barrier crossing with inertia, Jarzynski equality, tilted washboard, entropy and information |
| [Active motion](docs/active-motion.md) | Self-propelled particles, best turning rate for escape, wall sliding, guided escape, chamber size, circular chamber, other wall rules, checks, circling swimmers, sorting, better sorting, crowds, why crowds help, length of the guiding wall, delays in a crowd, sorting in a crowd, sorting circles of mixed sizes, sorting with leaky doors, what sorting costs, resetting, with and without a trip back |
| [Guided escape: summary](docs/guided-escape-summary.md) | Two-page research summary of the main result |
| [References](docs/references.md) | Books and papers |
| [Mathematics of each study](https://markccchiang.github.io/brownian-motion-simulator/) | Website with the models, derivations and equations, and a page on [where this is used](https://markccchiang.github.io/brownian-motion-simulator/applications.html) |
| [Development](docs/development.md) | Code layout, tests, adding a study |

## License

[MIT](LICENSE)
