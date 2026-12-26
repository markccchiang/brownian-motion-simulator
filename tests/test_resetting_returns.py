"""Check resetting with a real trip back against theory, and against the runs without resetting."""

import numpy as np
import pytest

from analysis import (
    mean_and_error, predicted_resetting_time, predicted_returning_time, resetting_passage_time, returning_passage_time,
)
from cases.resetting import DISTANCE, GUIDED, SPEED, box_times, line_times
from cases.resetting_returns import positions_with_returns, uninterrupted

D = 0.005


@pytest.mark.parametrize("rate, return_speed", [(0.003, 0.005), (0.0127, 0.005), (0.0127, 0.02)])
def test_mean_time_on_a_line_matches_theory(rate, return_speed):
    mean, error = mean_and_error(line_times(rate, 0.5, 4000, D, seed=1, return_speed=return_speed))
    assert mean == pytest.approx(returning_passage_time(rate, DISTANCE, D, return_speed), abs=4 * error)


def test_a_very_fast_way_back_takes_no_time():
    rates = np.array([0.003, 0.0127, 0.05])
    assert returning_passage_time(rates, DISTANCE, D, 1e9) == pytest.approx(resetting_passage_time(rates, DISTANCE, D))


def test_mean_distance_does_not_depend_on_the_return_speed():
    rate = 0.0127
    for speed in (0.02, 0.005):
        x, back = positions_with_returns(rate, speed, 0.5, 10000, D, seed=2)
        mean, error = mean_and_error(np.abs(x))
        assert mean == pytest.approx(np.sqrt(D / rate), abs=4 * error)
        # Each search lasts 1 / rate on average, and each way back the mean distance over the speed.
        share = mean / speed / (1 / rate + mean / speed)
        assert back.mean() == pytest.approx(share, abs=0.03)


def test_runs_without_resetting_are_recorded_correctly():
    rates = np.array([0.05, 0.5])
    in_time, distance, times, path = uninterrupted("Push", 25.0, 0.05, 200, D, seed=3, rates=rates)
    assert np.sort(times) == pytest.approx(np.sort(box_times("Push", 25.0, 0.0, 0.05, 200, D, seed=3)))
    assert in_time == pytest.approx(np.exp(-times[:, None] * rates))
    # No point of the chamber is farther than 2.5 from its middle.
    assert np.all(distance <= 2.5 * (1 - in_time) + 1e-9) and np.all(path <= 2.5 * times)
    # With an instant way back, the prediction is the one of the first resetting study.
    for i, rate in enumerate(rates):
        assert predicted_returning_time(in_time[:, i], distance[:, i], rate, np.inf) == pytest.approx(predicted_resetting_time(times, rate))


@pytest.mark.parametrize("rule, length, rate", [("Push", 100.0, 0.5), (GUIDED, 100.0, 0.25)])
def test_box_matches_the_prediction(rule, length, rate):
    in_time, distance, _, _ = uninterrupted(rule, length, 0.05, 1500, D, seed=4, rates=np.array([rate]))
    predicted, spread = predicted_returning_time(in_time[:, 0], distance[:, 0], rate, 1.0)
    mean, error = mean_and_error(box_times(rule, length, rate, 0.05, 1500, D, seed=5, return_speed=SPEED))
    assert mean == pytest.approx(predicted, abs=4 * np.hypot(error, spread))


def test_resetting_still_frees_trapped_swimmers_that_swim_back():
    plain, reset = (box_times("Push", 100.0, rate, 0.05, 500, D, seed=6, return_speed=SPEED).mean() for rate in (0.0, 0.4))
    assert reset < plain / 2
