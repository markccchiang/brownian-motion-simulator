[Home](../README.md) | Previous: [References](references.md)

# Development

How the code is organised and tested.

## Code layout

| Path | Contents |
| --- | --- |
| [`Brownian_motion.py`](../Brownian_motion.py) | Makes the [video](video.md) |
| [`simulation.py`](../simulation.py) | Particle motion, walls, gate, forces and swimming |
| [`analysis.py`](../analysis.py) | Error bars, textbook formulas and CSV output |
| [`cases/`](../cases) | One script per [study](studies.md) |
| [`tests/`](../tests) | Checks of each study against its formula |
| [`results/`](../results) | Plots and CSV files from the studies |

## Tests

```sh
uv run pytest
```

The tests use fixed seeds. Most compare a study with theory, within 4 standard errors.

To save time, run four files at once:

```sh
ls -S tests/test_*.py | xargs -n1 -P4 uv run pytest -q
```

GitHub does this on every push and pull request, with Python 3.12 and 3.13. The
settings are in [`tests.yml`](../.github/workflows/tests.yml).

## Mathematics pages

The pages in [`docs/sphinx/`](sphinx) give the model, derivation and equations of each study. They are
best read as a website. Build it with [Sphinx](https://www.sphinx-doc.org), then open
`docs/sphinx/_build/html/index.html` in a browser:

```sh
uv run --group docs sphinx-build -W -b html docs/sphinx docs/sphinx/_build/html
```

The equations are drawn by MathJax, which needs an internet connection.

GitHub rebuilds and publishes the [website](https://markccchiang.github.io/brownian-motion-simulator/) after every push to `master`. The settings are in
[`pages.yml`](../.github/workflows/pages.yml).

## Adding a study

1. Add the motion to `simulation.py` and the formula to `analysis.py`.
2. Add a script to `cases/`, using `make_parser` and `save_figure` from
   [`cases/common.py`](../cases/common.py).
3. Add a test that compares the simulation with the formula.
4. Describe the study in these docs, link it from [Studies](studies.md), and add its finding to the [summary](summary.md).
5. Add a page with its equations to `docs/sphinx/`, and list it in `index.md` there.

---

[Home](../README.md) | Previous: [References](references.md)
