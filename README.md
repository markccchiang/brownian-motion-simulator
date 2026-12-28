# Brownian motion simulator

[![Tests](https://github.com/markccchiang/brownian-motion-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/markccchiang/brownian-motion-simulator/actions/workflows/tests.yml)

Simulates Brownian motion and self-propelled particles. Simple cases are checked against textbook formulas, and others explore
questions that have none. It has two parts:

- A **video** of particles spreading through a box split into two chambers by a wall
  with a small gate.
- Forty-four **studies**, from free diffusion to self-propelled particles. Twenty-five
  of them are compared with theory. The [summary](docs/summary.md) gives the main finding of each.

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
| [Summary](docs/summary.md) | The main finding of each study in one place, and how far to trust it |
| [Free motion](docs/free-motion.md) | Free diffusion, Langevin motion with inertia, single-file diffusion |
| [Walls and gates](docs/walls-and-gates.md) | First passage, closed box, gate width |
| [Forces and potentials](docs/forces.md) | Constant drift, harmonic trap, double well, barrier crossing with inertia, Jarzynski equality, tilted washboard, entropy and information, information engine, the price of precision, seeing irreversibility |
| [Active motion](docs/active-motion.md) | Swimmers leaving a chamber: wall rules, best turning rate, guided escape, chamber size and shape, imperfect walls, circling swimmers, comparison with published work |
| [Crowds](docs/crowds.md) | Swimmers that block each other, why crowds help, length of the guiding wall, delays |
| [Sorting](docs/sorting.md) | Sorting swimmers by turning direction: several boxes, crowds, mixed sizes, leaky doors with and without a crowd, and the cost |
| [Which sorter when](docs/which-sorter.md) | The sorting designs side by side: which one suits which case |
| [Resetting](docs/resetting.md) | Searches that start over, with and without a trip back, and what they cost |
| [Guided escape: summary](docs/guided-escape-summary.md) | Two-page research summary of the main result |
| [References](docs/references.md) | Books and papers |
| [Mathematics of each study](https://markccchiang.github.io/brownian-motion-simulator/) | Website with the models, derivations and equations, and a page on [where this is used](https://markccchiang.github.io/brownian-motion-simulator/applications.html) |
| [Development](docs/development.md) | Code layout, tests, adding a study |

## License

[MIT](LICENSE)
