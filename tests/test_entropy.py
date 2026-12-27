"""Check entropies against exact values, and the fluctuation theorem and the cost of erasing a bit in simulations."""

from math import erfc

import numpy as np
import pytest

from analysis import (density_entropy, gaussian, mean_and_error, sampled_entropy, spread_entropy, transport_cost, washboard_density,
                      washboard_motion)
from cases.entropy import LENGTH, START, drift_entropy, erase, erasure_bounds, fluctuation_ratio, folded, protocol
from simulation import WALL_X, X_MAX


def test_entropy_of_a_normal_density():
    x = np.linspace(-20, 20, 4001)
    assert density_entropy(gaussian(x, 2.0), x[1] - x[0]) == pytest.approx(spread_entropy(2.0))
    # Spreading twice as far adds one bit.
    assert (spread_entropy(4.0) - spread_entropy(1.0)) / np.log(2) == pytest.approx(1)


def test_entropy_from_samples_has_no_bias():
    rng = np.random.default_rng(1)
    # Few samples for many bins, where the plain histogram is off by about 0.05.
    found = np.array([sampled_entropy(rng.random(500), np.linspace(0, 1, 51)) for _ in range(400)])
    assert found[:, 0].mean() == pytest.approx(0, abs=0.002)
    # Thin tails leave bins empty, so this needs more samples: with 2000 the result is still 0.003 too low.
    found = np.array([sampled_entropy(rng.normal(size=20000), np.linspace(-6, 6, 121)) for _ in range(400)])
    assert found[:, 0].mean() == pytest.approx(spread_entropy(1.0), abs=0.002)
    assert found[:, 1].mean() == pytest.approx(found[:, 0].std(), rel=0.2)


def test_a_closed_box_fills_up_to_the_logarithm_of_its_length():
    x = folded(START, 3 * LENGTH, 50000, np.random.default_rng(2))
    assert x.min() >= WALL_X and x.max() <= X_MAX
    assert sampled_entropy(x, np.linspace(WALL_X, X_MAX, 51))[0] == pytest.approx(np.log(LENGTH), abs=0.002)


def test_steady_density_on_the_washboard():
    flat = washboard_density(0.0, 2.0, 1.0)[1]
    assert flat == pytest.approx(np.ones(len(flat)))
    # The current D (-U' p - p') is the same everywhere, and the drift speed over the period.
    x, density = washboard_density(1.5, 3.0, 1.0)
    slope = (np.roll(density, -1) - np.roll(density, 1)) / (x[2] - x[0])
    current = (3.0 + 1.5 * 2 * np.pi * np.sin(2 * np.pi * x)) * density - slope
    assert current == pytest.approx(washboard_motion(1.5, 3.0, 1.0, 1.0)[0], rel=0.01)


def test_fluctuation_theorem():
    time = 0.1  # after longer times, rare paths decide the mean of exp(-s)
    made = drift_entropy(1.5, 3.0, time, 100000, 0.001, np.random.default_rng(3))
    mean, error = mean_and_error(made)
    assert mean == pytest.approx(3.0 * washboard_motion(1.5, 3.0, 1.0, 1.0)[0] * time, abs=4 * error)
    mean, error = mean_and_error(np.exp(-made))
    assert mean == pytest.approx(1, abs=4 * error)
    entropy, ratio, error = fluctuation_ratio(made, np.linspace(0, 2, 6))
    assert len(entropy) == 5 and np.all(np.abs(ratio - entropy) < 4 * error)


def test_share_of_paths_that_lose_entropy():
    # A steady drift without bumps, for which one step is exact
    made = drift_entropy(0.0, 3.0, 1 / 9, 50000, 1.0, np.random.default_rng(5))
    share, error = mean_and_error(made < 0)
    assert share == pytest.approx(erfc(0.5) / 2, abs=4 * error)


def test_transport_cost():
    x = np.linspace(-15, 15, 6001)
    # Moving a normal density by 2 and widening it from 1 to 1.5
    assert transport_cost(gaussian(x, 1.0), gaussian(x - 2, 1.5**2), x) == pytest.approx(2**2 + 0.5**2, rel=1e-3)
    settle, least = erasure_bounds()
    assert least < settle / 3 and least == pytest.approx(0.5, rel=0.05)


def test_erasing_a_bit():
    assert np.array(protocol(np.array((0, 0.25, 0.5, 0.75, 1)))).tolist() == [[1, 0, 0, 1, 1], [0, 0, 1, 1, 0]]
    work, right = erase(5.0, 0.001, 10000, seed=4)
    mean, error = mean_and_error(work)
    assert right.mean() > 0.98
    # More than the least possible work, but not much more.
    assert np.log(2) + erasure_bounds()[0] / 5 < mean < 2
    # Jarzynski's equality for the paths that end on the right: the mean of exp(-W) is 1/2 at any speed.
    half, error = mean_and_error(np.exp(-work) * right)
    assert half == pytest.approx(0.5, abs=4 * error) and error < 0.03
