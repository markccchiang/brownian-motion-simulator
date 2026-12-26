# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Simulates Brownian and self-propelled particles in a box of two chambers joined by a gate, as a video and a set of studies. Most of the textbook studies are checked against a formula; the later self-propelled ones mostly explore questions that have none.

## Commands

```sh
uv sync                                     # set up .venv
uv run Brownian_motion.py                   # make the video (brownian-2d-1.mp4, ignored by git)
uv run python -m cases.double_well          # run one study; --help lists its options

uv run pytest                               # all tests, about 100 s one after another
ls tests/test_*.py | xargs -n1 -P4 uv run pytest -q     # the same, four files at a time
uv run pytest tests/test_imperfect_walls.py::test_perfect_walls_match_the_guided_rule

uv run --group docs sphinx-build -W -b html docs/sphinx docs/sphinx/_build/html
```

- Run studies as modules from the project root (`python -m cases.x`), or their imports fail.
- A study overwrites its tracked files in `results/`. For trial runs, pass `--output-dir` with a folder outside the project (and a smaller `--particles` for speed).
- Most active-motion studies use several CPU cores and take from about a minute up to five; `docs/studies.md` lists which.
- No linter is configured. CI runs the tests on Python 3.12 and 3.13. Every push to `master` also builds the Sphinx site with `-W` (warnings are errors) and publishes it.

## Architecture

- `simulation.py`: one-step motion functions (NumPy, vectorised over particles) and the box geometry.
- `analysis.py`: error bars, theoretical formulas and `write_csv`.
- `cases/`: one script per study. Each `main()` runs the simulation, prints a table, and writes CSV and PNG files. `cases/common.py` has the shared options, colours and plot style. Longer studies spread their runs over a `ProcessPoolExecutor`, with a separate seed for each run.
- `tests/`: mostly compare a study with a formula, or with an earlier study in a limit where both should agree, within 4 standard errors and with fixed seeds.

Studies build on each other, so a change in one can alter others. In particular, `cases/guided_checks.py` and `cases/wall_sliding.py` hold escape simulations and wall rules that later studies import. Search for importers before changing a function in `cases/`.

### Conventions that are easy to miss

- **Step size is set by `sigma`, not `dt`.** `sigma = sqrt(2 D dt)` is the standard deviation of a step along one axis, and `step_dt` / `step_sigma` convert between them. A step reflects at most once per wall, hence `MAX_SIGMA`. Finite steps bias escape times, so check new results with half the step size and state the remaining error in the docs.
- **Escape studies** start swimmers in the right chamber (`x > WALL_X`) and time their exit through the gate in the dividing wall, on the left of that chamber.
- **Wall rules:** under "push", swimmers keep their heading and slide along a wall; under "bounce", they are turned away. The "guided" rule is push on the dividing (exit) wall and turning away at the others. Its name varies by file: `"push on dividing wall only"` in `wall_sliding.py`, `"Guided (...)"` in `guided_checks.py`.
- **Two functions are called `disk_step`:** in `simulation.py` the *chamber* is a disk; in `cases/guided_checks.py` the *swimmer* is one.

## Documentation

Each study is described in two places that must agree, along with the numbers in `results/`:

- `docs/*.md`: results, tables and commands, read on GitHub. `docs/studies.md` indexes the studies.
- `docs/sphinx/*.md`: the model, derivation and equations, published at https://markccchiang.github.io/brownian-motion-simulator/ (MyST Markdown). New pages go in the toctree in `docs/sphinx/index.md`.

The steps for adding a study are in `docs/development.md`. Also update the study counts in `README.md` and the introduction and run times in `docs/studies.md`. Both sets of docs have a references page; credit published formulas there.
