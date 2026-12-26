"""Check single-file diffusion against theory, and disks in channels against points on a line."""

import numpy as np
import pytest

from analysis import free_msd, mean_and_error, single_file_law, single_file_msd
from cases.crowded_swimmers import push_apart
from cases.single_file import DENSITY, FRAME, LAGS, channel_displacements, move_points, points_msd

D = 0.005


def test_exact_formula_in_its_limits():
    assert single_file_msd(1e-5, DENSITY, D) == pytest.approx(free_msd(1e-5, D, 1), rel=5e-3)
    assert single_file_msd(1e6, DENSITY, D) == pytest.approx(single_file_law(1e6, DENSITY, D), rel=2e-3)


def test_random_start_matches_the_exact_formula_and_even_start_the_law():
    times = [0.5, 10.0, 200.0]
    mean, error = points_msd(400, times, 400, False, D, seed=1)
    exact = np.array([single_file_msd(t, DENSITY, D) for t in times])
    assert (mean - exact) / error == pytest.approx(0, abs=4)
    mean, error = points_msd(400, [2000.0], 400, True, D, seed=2)
    assert mean[0] == pytest.approx(single_file_law(2000.0, DENSITY, D) / np.sqrt(2), abs=4 * error[0])


def test_points_keep_their_order_and_their_centre_of_mass_moves_freely():
    rng = np.random.default_rng(3)
    start = np.sort(rng.uniform(0, 2, size=(5000, 10)), axis=1)
    moved = move_points(start, 2.0, 300.0, D, rng)
    assert np.all(np.diff(moved, axis=1) >= 0)
    assert np.all(moved[:, -1] - moved[:, 0] <= 2)  # nobody has been lapped
    mean, error = mean_and_error((moved - start).mean(axis=1) ** 2)
    assert mean == pytest.approx(2 * D * 300 / 10, abs=4 * error)


def test_a_small_ring_moves_as_a_whole_in_the_end():
    mean, error = points_msd(10, [20000.0], 3000, False, D, seed=4)
    # The spread within the ring adds a constant, less than the square of its length, 2.
    assert -4 * error[0] < mean[0] - 2 * D * 20000 / 10 < 4 + 4 * error[0]


def test_disks_are_pushed_apart_across_the_end_of_a_ring():
    apart = push_apart(np.array([[0.02, 0.0], [3.9, 0.0]]), (np.array([0]), np.array([1])), 0.1, period=4.0)
    assert apart == pytest.approx(np.array([[0.06, 0.0], [3.86, 0.0]]))


def test_disks_in_single_file_move_like_points_and_those_that_pass_move_further():
    lag = np.searchsorted(LAGS * FRAME, 19)
    exact = single_file_msd(LAGS[lag] * FRAME, DENSITY, D)
    narrow, wide = (mean_and_error(channel_displacements(w, 0.0175, 4, 800.0, D, seed=5)[lag]) for w in (1.0, 2.2))
    # Finite steps make this about 4% too large.
    assert narrow[0] == pytest.approx(1.04 * exact, abs=4 * narrow[1] + 0.02 * exact)
    assert wide[0] > 1.5 * exact
