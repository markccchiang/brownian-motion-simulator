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

GitHub also runs them on every push and pull request, with Python 3.12 and 3.13. The
settings are in [`tests.yml`](../.github/workflows/tests.yml).

## Adding a study

1. Add the motion to `simulation.py` and the formula to `analysis.py`.
2. Add a script to `cases/`, using `make_parser` and `save_figure` from
   [`cases/common.py`](../cases/common.py).
3. Add a test that compares the simulation with the formula.
4. Describe the study in these docs and link it from [Studies](studies.md).

---

[Home](../README.md) | Previous: [References](references.md)
