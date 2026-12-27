"""Check the average over sizes against known averages, and mixed sizes in the two simulations against each other."""

from math import erf, sqrt

import numpy as np
import pytest

from cases.sorting_chain import CORNER, sorted_by_exit
from cases.sorting_crowd import NONE, sorter, summary
from cases.sorting_sizes import average, mixture, predicted
from cases.sorting_swimmers import GUIDED

D = 0.005
RADII = np.geomspace(1e-3, 1e3, 121)


def test_average_over_sizes():
    assert average(RADII, np.full(121, 0.3), 2.0, 0.7) == pytest.approx(0.3)
    # The mean of radius^p is median^p exp(p^2 spread^2 / 2) for these radii.
    assert average(RADII, RADII**0.5, 2.0, 0.7) == pytest.approx(2**0.5 * np.exp(0.7**2 / 8), rel=2e-3)
    # The share of radii above 3.
    assert average(np.array((3 / 1.001, 3 * 1.001)), np.array((0.0, 1.0)), 2.0, 0.7) == pytest.approx((1 - erf(np.log(1.5) / 0.7 / sqrt(2))) / 2, abs=2e-3)


def test_mixtures_without_spread_have_the_purity_of_one_size():
    right, wrong = np.linspace(0.9, 0.5, 121), np.linspace(0.05, 0.4, 121)
    assert predicted(RADII, right, wrong, 1.0, 0.0) == pytest.approx((0.7, 0.225, 0.7 / 0.925))


def test_radii_of_a_mixture():
    circle, times, exits = mixture(2.0, 0.5, 1, 25.0, 0.05, 3000, D, seed=1)
    assert np.log(circle).mean() == pytest.approx(np.log(2), abs=4 * 0.5 / sqrt(3000))
    assert np.log(circle).std() == pytest.approx(0.5, abs=4 * 0.5 / sqrt(6000))
    assert np.all(np.isfinite(times)) and np.all(np.abs(exits) == 1)


def test_wide_circles_go_wrong_more_often():
    circle, _, exits = mixture(1.0, 1.0, 1, 25.0, 0.05, 3000, D, seed=2)
    wrong = exits[:, 0] == -1
    assert wrong[circle > 2].mean() > 1.7 * wrong[circle < 2].mean()  # about 2.7 times


def test_the_running_sorter_agrees_with_following_each_swimmer():
    found = summary(*sorter(GUIDED, CORNER, 1.0, 0.1, NONE, 2, 25.0, 200.0, 0.05, 1200, D, seed=3, radius=0.0, spread=0.7))
    _, times, exits = mixture(1.0, 0.7, 2, 25.0, 0.05, 4000, D, seed=4)
    kept, other = sorted_by_exit(times, exits)[:, :2].T
    for stage in (0, 1):
        for value, error, expected in ((*found[stage, :2], kept[stage]), (*found[stage, 2:4], other[stage])):
            assert value == pytest.approx(expected, abs=4 * np.hypot(error, np.sqrt(expected * (1 - expected) / 4000)))
