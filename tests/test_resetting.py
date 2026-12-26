"""Check stochastic resetting against theory, and against the times without resetting."""

import numpy as np
import pytest

from analysis import binned_density, mean_and_error, predicted_resetting_time, resetting_density, resetting_passage_time
from cases.resetting import BEST, DISTANCE, GUIDED, box_times, free_positions, line_times

D = 0.005


@pytest.mark.parametrize("rate", [0.003, 0.0127, 0.05])
def test_mean_time_on_a_line_matches_theory(rate):
    mean, error = mean_and_error(line_times(rate, 0.5, 4000, D, seed=1))
    assert mean == pytest.approx(resetting_passage_time(rate, DISTANCE, D), abs=4 * error)


def test_best_rate():
    rates = np.linspace(0.5, 2, 1501) * BEST * D / DISTANCE**2
    assert rates[resetting_passage_time(rates, DISTANCE, D).argmin()] == pytest.approx(BEST * D / DISTANCE**2, rel=2e-3)


def test_steady_density():
    rate = 0.0127
    edges = np.linspace(-2.5, 2.5, 21)
    density, error = binned_density(free_positions(rate, 0.5, 20000, D, seed=2), edges)
    exact = [np.trapezoid(resetting_density(x := np.linspace(a, b, 201), rate, D), x) / (b - a) for a, b in zip(edges, edges[1:])]
    assert np.abs(density - exact) / error == pytest.approx(0, abs=4)
    x = np.linspace(-20, 20, 40001)
    assert np.trapezoid(resetting_density(x, rate, D), x) == pytest.approx(1, abs=1e-5)


def test_prediction_for_times_with_a_known_distribution():
    rng = np.random.default_rng(3)
    # Exponential times have no memory, so resetting changes nothing.
    mean, error = predicted_resetting_time(rng.exponential(5, 100000), 0.3)
    assert mean == pytest.approx(5, abs=4 * error)
    # A fixed time t is reached only without a reset during it: (exp(r t) - 1) / r.
    assert predicted_resetting_time(np.full(10, 2.0), 0.3)[0] == pytest.approx(np.expm1(0.6) / 0.3)


@pytest.mark.parametrize("rule, length, rate", [("Push", 25.0, 0.5), (GUIDED, 100.0, 0.25)])
def test_box_with_resetting_matches_the_prediction(rule, length, rate):
    predicted, spread = predicted_resetting_time(box_times(rule, length, 0.0, 0.05, 3000, D, seed=4), rate)
    mean, error = mean_and_error(box_times(rule, length, rate, 0.05, 1500, D, seed=5))
    assert mean == pytest.approx(predicted, abs=4 * np.hypot(error, spread))


def test_resetting_helps_trapped_swimmers_and_slows_guided_ones():
    push = [box_times("Push", 25.0, rate, 0.05, 800, D, seed=6).mean() for rate in (0.0, 0.5)]
    guided = [box_times(GUIDED, 100.0, rate, 0.05, 800, D, seed=7).mean() for rate in (0.0, 0.5)]
    assert push[1] < push[0] / 2 and guided[1] > 2 * guided[0]
