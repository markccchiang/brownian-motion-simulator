"""Check the price of precision against theory, without and with inertia."""

import numpy as np
import pytest

from analysis import coasting_cost, hopping_cost, langevin_msd, washboard_motion
from cases.precision import PERIOD, TIMES, cost, critical_tilt, travel

D = 0.005


def exact_cost(height, tilt):
    speed, diffusion = washboard_motion(height, tilt, PERIOD, D)
    return diffusion * tilt / speed


def test_no_washboard_beats_the_limit():
    costs = np.array([[exact_cost(h, f) for f in (0.1, 1.0, 5.0, 20.0, 100.0)] for h in (0.0, 0.5, 2.0, 8.0)])
    assert costs[0] == pytest.approx(1)
    assert costs.min() > 1 - 1e-6 and costs[2:, 2:4].min() > 1.5


def test_rare_hops():
    # High bumps leave only hops at random times, forwards and backwards.
    assert exact_cost(10.0, 4.0) == pytest.approx(hopping_cost(4.0), rel=2e-3)
    assert hopping_cost(1e-3) == pytest.approx(1)
    rng = np.random.default_rng(1)
    hops = rng.poisson(30, 200000) - rng.poisson(30 * np.exp(-3), 200000)
    value, error = cost(hops, 3.0)
    assert value == pytest.approx(hopping_cost(3.0), abs=4 * error)


def test_coasting_formula():
    # The spread of a free particle with inertia, over that of one without
    t = np.array((0.01, 1.0, 30.0))
    assert coasting_cost(t, 2.0) == pytest.approx(langevin_msd(t, 2.0, D, 1) / (2 * D * t))
    assert coasting_cost(1e-4, 2.0) == pytest.approx(1e-4, rel=1e-3)


def test_washboard_at_short_and_long_times():
    tilt = critical_tilt(2.0)
    found = travel(2.0, tilt, np.inf, 0.1, 10000, D, seed=2)
    value, error = cost(found[0], tilt)
    speed = washboard_motion(2.0, tilt, PERIOD, D)[0]
    assert value == pytest.approx(D * tilt / speed, abs=4 * error + 0.05)  # steps so short that only kicks count
    value, error = cost(found[-1], tilt)
    assert value == pytest.approx(exact_cost(2.0, tilt), abs=4 * error)


def test_inertia_makes_short_trips_cheap():
    found = np.array([cost(x, 5.0) for x in travel(0.0, 5.0, 10.0, 0.1, 10000, D, seed=3)])
    assert np.all(np.abs(found[:, 0] - coasting_cost(TIMES, 10.0)) < 4 * found[:, 1])
    assert found[0, 0] < 0.1


def test_strong_friction_removes_inertia():
    tilt = critical_tilt(1.0)
    value, error = cost(travel(1.0, tilt, 1000.0, 0.2, 4000, D, seed=4)[-1], tilt)
    assert value == pytest.approx(exact_cost(1.0, tilt), abs=4 * error + 0.03)
