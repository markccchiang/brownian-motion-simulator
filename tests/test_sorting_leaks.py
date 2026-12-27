"""Check doors that leak against one-way doors, and plain holes against an even spread, which is exact for walls that bounce and no diffusion."""

import numpy as np
import pytest

from cases.sorting_chain import CORNER, sorted_by_exit, two_exits
from cases.sorting_leaks import leaky_rows, shares, switching
from cases.sorting_swimmers import GUIDED

D = 0.005
SETTINGS = (25.0, 0.05)  # run length and step


def close(share, expected, number):
    return share == pytest.approx(expected, abs=4 * np.sqrt(expected * (1 - expected) / number))


def test_doors_without_a_leak_agree_with_the_better_sorting_study():
    first, end, times = leaky_rows(GUIDED, CORNER, 1.0, 0.0, 2, *SETTINGS, 4000, D, seed=1)
    kept, other = sorted_by_exit(*two_exits(GUIDED, CORNER, 1.0, 2, *SETTINGS, 4000, D, seed=2))[:, :2].T
    assert close(np.mean(first == 1), kept[0], 2000)
    assert close(np.mean(end == 1), kept[1], 2000)
    assert close(np.mean(end == -1), max(other[1], 0.004), 2000)
    assert np.all((end == 0) | (end == first)) and np.all(times > 0)


def test_walls_that_bounce_cannot_sort_through_plain_holes():
    # An even spread with all headings alike stays as it is, so each of the three boxes ends up with a third of the swimmers.
    # This needs almost no diffusion: walls do not turn swimmers that diffusion knocks against them while they head away.
    diffusion = D / 500
    ends = leaky_rows("Bounce", 1.0, 2.5, 1.0, 2, 25.0, 0.05 / np.sqrt(500), 2500, diffusion, seed=3, closed=300.0)[-1]
    assert close(np.mean(ends == 1), 1 / 3, 2500)
    assert close(np.mean(ends == -1), 1 / 3, 2500)


def test_nobody_leaves_a_collecting_box_without_a_leak():
    ends = leaky_rows(GUIDED, 1.0, 1.0, 0.0, 2, *SETTINGS, 300, D, seed=4, closed=60.0)
    inside = ends != 0
    assert np.all(inside[1:] >= inside[:-1]) and np.all(ends[1:][inside[:-1]] == ends[:-1][inside[:-1]])
    assert inside[-1].mean() > 0.9


def test_push_corrects_its_mistakes_through_plain_holes():
    one_way, holes = (shares(leaky_rows("Push", 1.0, 2.5, leak, 2, *SETTINGS, 1000, D, seed=5, closed=150.0)[-1], -1)[2] for leak in (0.0, 1.0))
    assert one_way < 0.9 and holes > 0.95  # about 0.83 and 0.99


def test_shares_and_switching():
    ends = np.array([1] * 6 + [-1] * 2 + [0] * 2)
    assert shares(ends, 1)[:3] == pytest.approx((0.6, 0.2, 0.75))
    assert shares(ends, -1)[:3] == pytest.approx((0.2, 0.6, 0.25))
    # The first swimmer goes from 1 to -1 through the first box, and the second goes back and forth.
    collected = np.array([[1, 1], [0, -1], [0, 1], [-1, 1]])
    assert switching(collected, 1, 10.0) == pytest.approx((2 / 5 / 10, 1 / 10))
