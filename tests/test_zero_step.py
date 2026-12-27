"""Check the continuation to step size 0 on made-up numbers, and on diffusing particles, for which theory is known."""

import numpy as np
import pytest

from analysis import escape_time, mean_and_error, zero_step
from cases.gate_width import HEIGHT, LENGTH, escape_times
from cases.zero_step import OVERSHOOT, SWIMMERS, swimming_times


def test_fit_of_a_straight_line():
    sizes = np.array((0.05, 0.035, 0.025, 0.0175))
    value, error, slope, misfit = zero_step(sizes, 7 + 3 * sizes, np.full(4, 0.1))
    assert (value, slope) == (pytest.approx(7), pytest.approx(3)) and misfit == pytest.approx(0, abs=1e-12)
    # The error and chi squared are right if the values scatter by their errors.
    rng = np.random.default_rng(1)
    errors = np.array((0.1, 0.1, 0.1, 0.15))
    fits = np.array([zero_step(sizes, 7 + 3 * sizes + rng.normal(scale=errors), errors) for _ in range(4000)])
    assert fits[:, 0].std() == pytest.approx(fits[0, 1], rel=0.05)
    assert fits[:, 0].mean() == pytest.approx(7, abs=4 * fits[0, 1] / np.sqrt(4000))
    assert fits[:, 3].mean() == pytest.approx(2, abs=0.13)  # four points, two parameters


def test_an_open_side_seems_further_away():
    # Exits are only seen at the ends of steps, which moves the open side outwards by 0.5826 sigma.
    sigma = 0.1
    mean, error = mean_and_error(escape_times(HEIGHT, sigma, 20000, 0.005, seed=2))
    plain = escape_time(HEIGHT, LENGTH, HEIGHT, 0.005)
    assert mean == pytest.approx(plain * (1 + 3 * OVERSHOOT * sigma / LENGTH), abs=4 * error)
    assert mean > plain + 3 * error


def test_diffusing_particles_reach_theory():
    sizes = (0.1, 0.07, 0.05)
    found = np.array([mean_and_error(escape_times(0.8, s, 4000, 0.005, seed=3 + i)) for i, s in enumerate(sizes)]).T
    value, error, slope, _ = zero_step(sizes, *found)
    assert value == pytest.approx(escape_time(0.8, LENGTH, HEIGHT, 0.005), abs=4 * error)
    assert slope > 0


@pytest.mark.parametrize("option, expected, its_error", [(4, 7.61, 0.22), (10, 8.74, 0.32)])
def test_swimmers_match_the_earlier_study(option, expected, its_error):
    # Guided swimmers in cases.guided_checks, with the exit in the middle and off centre
    mean, error = mean_and_error(swimming_times(*SWIMMERS[option], 0.05, 1000, 0.005, seed=6))
    assert mean == pytest.approx(expected, abs=4 * np.hypot(error, its_error))
