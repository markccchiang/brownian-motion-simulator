"""Compare the double-well case with theory, within 4 standard errors."""

import numpy as np
import pytest

from analysis import bin_average, crossing_time, double_well_potential, kramers_time, mean_and_error
from cases import double_well
from simulation import double_well_step

D = 0.005


def test_crossing_time_formulas():
    # At a fixed barrier the time scales as a^2 / D.
    assert crossing_time(2, 2.0, D) == pytest.approx(4 * crossing_time(2, 1.0, D))
    assert crossing_time(2, 1.0, 2 * D) == pytest.approx(crossing_time(2, 1.0, D) / 2)
    # Kramers' formula is the limit for a high barrier.
    ratios = [crossing_time(b, 1.0, D) / kramers_time(b, 1.0, D) for b in (10, 20, 40)]
    assert ratios[2] == pytest.approx(1, abs=0.02)
    # The correction to Kramers' formula shrinks as 1 / barrier.
    assert (ratios[1] - 1) / (ratios[2] - 1) == pytest.approx(2, rel=0.1)


@pytest.mark.parametrize("barrier", [2, 4])
def test_simulated_crossing_time(barrier):
    mean, error = mean_and_error(double_well.crossing_times(barrier, 1.0, 1000, D, 0.02, seed=1))
    exact = crossing_time(barrier, 1.0, D)
    # Allow 2% on top for the finite time step.
    assert abs(mean - exact) < 4 * error + 0.02 * exact


def test_settles_to_boltzmann_density():
    barrier, n = 2, 20000
    rng = np.random.default_rng(2)
    dt = double_well.time_step(barrier, 1.0, D, 0.02)
    x = rng.choice([-1.0, 1.0], size=n)
    for _ in range(3000):
        x = double_well_step(x, barrier, 1.0, D, dt, rng)
    edges = np.linspace(-1.8, 1.8, 19)
    counts, _ = np.histogram(x, edges)
    grid = np.linspace(-4, 4, 8001)
    norm = np.trapezoid(np.exp(-double_well_potential(grid, barrier, 1.0)), grid)
    expected = n * np.diff(edges) * bin_average(lambda s: np.exp(-double_well_potential(s, barrier, 1.0)) / norm, edges)
    chi2 = ((counts - expected) ** 2 / expected).sum()
    assert chi2 < 18 + 4 * np.sqrt(2 * 18)
