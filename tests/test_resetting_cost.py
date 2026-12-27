"""Check the work of resetting against theory, on a line and in a trap, and that counting it in the box changes nothing else."""

import numpy as np
import pytest

from analysis import (density_entropy, fastest_resetting, least_reset_work, mean_and_error, resetting_density, returning_distance,
                      returning_passage_time, timed_reset_work)
from cases.guided_checks import escape_times
from cases.resetting import BEST, GUIDED, line_times
from cases.resetting_cost import START, SPEED, box_costs, sudden_resets, timed_resets


def test_shortest_time_for_a_given_work():
    # With this work and any rate, the speed of the way back follows, and no rate gives a shorter time.
    time, best = fastest_resetting(10.0)
    times = [returning_passage_time(z, 1.0, 1.0, 10.0 / returning_distance(z, 1.0, 1.0)) for z in (best, 0.8 * best, 1.25 * best)]
    assert times[0] == pytest.approx(time) and times[0] < min(times[1:])
    # If work does not matter, the way back takes no time.
    time, best = fastest_resetting(1e7)
    assert best == pytest.approx(BEST, rel=0.01) and time == pytest.approx(1.5441, rel=1e-3)


def test_entropy_bound_of_the_second_law():
    # The bound of Fuchs, Goldt and Seifert: for a free particle it is kT per reset, at any rate.
    x = np.linspace(-40, 40, 80001)
    density = resetting_density(x, 2.0, 1.0)
    bound = np.sum(density * np.log(density.max() / density)) * (x[1] - x[0])
    assert bound == pytest.approx(1, rel=1e-3)


def test_least_work_of_one_reset():
    for spread in (0.05, 0.3):
        least, known = least_reset_work(spread), least_reset_work(spread, known=True)
        assert 0 < known < least < 1 / spread**2
        assert timed_reset_work(spread, 1e6) == pytest.approx(known, rel=1e-4)
    # For a small spread the particles start from the exponential density, with the entropy 1 + ln 2.
    assert least_reset_work(0.01) == pytest.approx(1 + np.log(2) - np.log(2 * np.pi * np.e * 0.01**2) / 2, abs=2e-3)
    x = np.linspace(-30, 30, 60001)
    assert density_entropy(resetting_density(x, 1.0, 1.0), x[1] - x[0]) == pytest.approx(1 + np.log(2), abs=1e-3)


def test_dragging_back_on_a_line():
    # Units of time: distance^2 / D = 200
    times, dragged = line_times(BEST / 200, 0.5, 8000, 0.005, 1, 4 / 200, cost=True)
    mean, error = mean_and_error(times / 200)
    assert mean == pytest.approx(returning_passage_time(BEST, 1.0, 1.0, 4.0), abs=4 * error)
    mean, error = mean_and_error(dragged)
    assert mean == pytest.approx(returning_distance(BEST, 1.0, 1.0), abs=4 * error)


def test_sudden_trap():
    # The work is stiffness x D / rate, however long the trap is on.
    mean, error = mean_and_error(sudden_resets(0.2, 20000, seed=2))
    assert mean == pytest.approx(25, abs=4 * error)


def test_best_trap_for_a_known_time():
    work, x = timed_resets(0.2, 1.0, 400, 20000, seed=3)
    mean, error = mean_and_error(work)
    assert mean == pytest.approx(timed_reset_work(0.2, 1.0), abs=4 * error)
    assert x.std() == pytest.approx(0.2, rel=4 / np.sqrt(2 * len(x)))


def test_work_in_the_box():
    settings = (100.0, SPEED, 0.0, 0.0, False, 0.05, 300, 0.005, 4)
    options = dict(start=START, resetting=0.1 * SPEED, return_speed=SPEED)
    # Counting the work does not change the paths.
    times, work, way = escape_times("Push", *settings, **options, cost=True)
    assert np.array_equal(times, escape_times("Push", *settings, **options))
    search = SPEED * times - way
    assert np.all(search > 0) and np.all(way >= 0) and way.mean() > 0
    # Swimmers held by a wall do less work than those at full power, and guided ones hardly less.
    full = SPEED / 0.005
    assert work.mean() < 0.6 * full * search.mean()
    search, work, way = box_costs(GUIDED, 100.0, 0.0, 0.05, 300, 0.005, 5)
    assert 0.6 * full * search.mean() < work.mean() < full * search.mean() and not way.any()
