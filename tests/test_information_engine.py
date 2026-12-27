"""Check the work gained from a measurement against theory, and Jarzynski's equality with information."""

import numpy as np
import pytest

from analysis import (best_cycle, best_final_width, bit_information, feedback_gain, mean_and_error, measured_information,
                      measured_width)
from cases.information_engine import bit_engine, engine


def test_information_limits():
    # An error as large as the spread leaves half the variance, which is half a bit.
    assert measured_width(1.0) ** 2 == pytest.approx(0.5)
    assert measured_information(1.0) == pytest.approx(np.log(2) / 2)
    # A sure answer is one bit, and a guess is nothing.
    assert bit_information(0.0) == pytest.approx(np.log(2))
    assert bit_information(0.5) == pytest.approx(0)
    assert bit_information(0.2) == pytest.approx(bit_information(0.8))


@pytest.mark.parametrize("error", (0.2, 0.5, 2.0))
def test_theory_of_the_gain(error):
    # Only moving the trap gains 1 / 2 (1 + error^2), and slow feedback all of the information.
    assert feedback_gain(error, 0) == pytest.approx(1 / (2 * (1 + error**2)))
    assert feedback_gain(error, 1e6) == pytest.approx(measured_information(error), rel=1e-4)
    for duration in (0.3, 3.0):
        best = best_final_width(error, duration)
        assert feedback_gain(error, 0) < feedback_gain(error, duration) < measured_information(error)
        assert all(feedback_gain(error, duration, best + change) < feedback_gain(error, duration) for change in (-0.02, 0.02))


@pytest.mark.parametrize("error", (0.1, 0.5, 2.0))
def test_most_powerful_cycle(error):
    duration, power = best_cycle(error)
    assert feedback_gain(error, duration, 1.0) == pytest.approx(measured_information(error) / 2)
    assert power == pytest.approx(feedback_gain(error, duration, 1.0) / duration)
    assert all(feedback_gain(error, duration * f, 1.0) / (duration * f) < power for f in (0.9, 1.1))
    assert feedback_gain(error, duration / 2, 1.0) == pytest.approx(0, abs=1e-12)


@pytest.mark.parametrize("error, duration", ((0.5, 10.0), (1.0, 1.0), (3.0, 0.0)))
def test_trap_engine(error, duration):
    work, information = engine(error, duration, 300, 40000, seed=1)
    gained, spread = mean_and_error(-work)
    assert gained == pytest.approx(feedback_gain(error, duration), abs=4 * spread)
    known, spread = mean_and_error(information)
    assert known == pytest.approx(measured_information(error), abs=4 * spread)
    # The equality of Sagawa and Ueda. Without the information it fails.
    mean, spread = mean_and_error(np.exp(-work - information))
    assert mean == pytest.approx(1, abs=4 * spread) and spread < 0.01
    assert np.exp(-work).mean() > 1.1


def test_only_moving_the_trap():
    work, _ = engine(3.0, 0.0, 1, 100000, seed=2)
    mean, spread = mean_and_error(np.exp(-work))
    assert mean == pytest.approx(1 + 1 / 3.0**2, abs=4 * spread)


def test_repeated_cycles_gain_the_same_each_time():
    # Every cycle ends in equilibrium around the new centre, so what happened before does not matter.
    duration, power = best_cycle(0.5)
    work, _ = engine(0.5, duration, 300, 10000, seed=3, whole=True, cycles=6)
    gained, spread = mean_and_error(-work)
    assert gained / duration == pytest.approx(power, abs=4 * spread / duration)


def test_one_bit_engine():
    work, information = bit_engine(0.1, 10.0, 0.002, 10000, seed=4)
    known, spread = mean_and_error(information)
    assert known == pytest.approx(bit_information(0.1), abs=4 * spread)
    assert (-work).mean() < bit_information(0.1)
    mean, spread = mean_and_error(np.exp(-work - information))
    assert mean == pytest.approx(1, abs=4 * spread) and spread < 0.03
