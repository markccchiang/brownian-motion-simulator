"""Check boxes in a row and boxes with two exits against the single box, and against symmetry."""

import numpy as np
import pytest

from analysis import mean_and_error
from cases.sorting_chain import CORNER, chain, one_exit, sorted_by_exit, sorted_by_time, spread_again, two_exits
from cases.sorting_swimmers import GUIDED, leaving_times

D = 0.005
SETTINGS = (25.0, 0.05)  # run length and step


def test_first_box_agrees_with_the_single_box():
    times, exits = chain(GUIDED, 1.0, np.full(1500, -1.0), 1, False, *SETTINGS, D, seed=1)
    (m, dm), (n, dn) = mean_and_error(times[:, 0]), mean_and_error(leaving_times(GUIDED, 1.0, -1.0, *SETTINGS, 1500, D, seed=2))
    assert m == pytest.approx(n, abs=4 * np.hypot(dm, dn))
    assert np.all(exits == 1)


def test_boxes_are_left_one_after_another():
    times, _ = chain(GUIDED, 1.0, np.full(300, -1.0), 3, False, *SETTINGS, D, seed=3)
    # Each box after the first has to be crossed. Swimming alone would take 3. Diffusion can shorten this, but not to nearly nothing.
    assert np.all(np.isfinite(times)) and np.diff(times, axis=1).min() > 0.5


def test_mirrored_swimmers_take_the_mirrored_exits():
    up = [np.mean(chain(GUIDED, CORNER, np.full(2000, radius), 1, True, *SETTINGS, D, seed=seed)[1] == side)
          for radius, side, seed in ((-1.0, 1, 4), (1.0, -1, 5))]
    assert up[0] == pytest.approx(up[1], abs=4 * np.sqrt(2 * 0.1 * 0.9 / 2000))


def test_swimmers_that_do_not_circle_take_both_exits_alike():
    _, exits = chain(GUIDED, CORNER, np.full(2000, 1e9), 1, True, *SETTINGS, D, seed=6)
    assert np.mean(exits == 1) == pytest.approx(0.5, abs=4 * 0.5 / np.sqrt(2000))


def test_purity_of_known_times():
    fast, slow = np.arange(1.0, 1001.0), np.arange(1.0, 1001.0) * 5
    time, out, pure, error = sorted_by_time(fast, slow, 0.5)
    assert (time, out, pure) == pytest.approx((500, 0.1, 5 / 6), abs=2)
    assert out == pytest.approx(0.1, abs=0.002) and 0 < error < 0.02
    # Spreading them out again multiplies the ratio of the two kinds, here by 5 for each box.
    assert spread_again(fast, slow, 0.5, 1) == pytest.approx(5 / 6, abs=0.002)
    assert spread_again(fast, slow, 0.5, 2) == pytest.approx(25 / 26, abs=0.002)


def test_shares_behind_the_exits():
    exits = np.array([[1, 1]] * 6 + [[1, -1]] * 2 + [[-1, -1]] + [[-1, 1]])
    rows = sorted_by_exit(np.ones((10, 2)) * (1, 2), exits)
    assert rows[:, :3] == pytest.approx(np.array([(0.8, 0.2, 0.8), (0.6, 0.1, 6 / 7)]))
    assert rows[:, 4] == pytest.approx((1, 2))


def test_a_second_box_sorts_better():
    fast, slow = one_exit(GUIDED, 1.0, 1.0, 2, *SETTINGS, 1500, D, seed=7)
    one, two = (sorted_by_time(fast[:, k], slow[:, k], 0.5)[2] for k in (0, 1))
    assert one < 0.83 and two > 0.93
    rows = sorted_by_exit(*two_exits(GUIDED, CORNER, 1.0, 2, *SETTINGS, 1500, D, seed=8))
    assert 0.8 < rows[0, 2] < 0.95 and rows[1, 2] > 0.97 and rows[1, 0] > 0.8
