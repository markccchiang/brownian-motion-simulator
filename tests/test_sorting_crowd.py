"""Check the crowded sorter against swimmers that don't meet, and its search for pairs against a search of all pairs."""

import numpy as np
import pytest

from cases.crowded_swimmers import AREA, RADIUS
from cases.sorting_chain import CORNER, sorted_by_exit, two_exits
from cases.sorting_crowd import ALL, BLOCKS, NONE, close_pairs, share, sorter, summary
from cases.sorting_swimmers import GUIDED
from simulation import WALL_X, X_MAX, Y_MAX, Y_MIN

D = 0.005


def test_close_pairs_finds_each_pair_in_the_same_room_once():
    rng = np.random.default_rng(1)
    # Steps can put swimmers a little outside the box before the walls act.
    positions = rng.uniform((WALL_X - 0.1, Y_MIN - 0.1), (X_MAX + 0.1, Y_MAX + 0.1), size=(600, 2))
    room = rng.integers(5, size=600)
    found = [tuple(sorted(pair)) for pair in zip(*close_pairs(positions, room, 0.26))]
    i, j = np.triu_indices(600, 1)
    near = (np.hypot(*(positions[i] - positions[j]).T) < 0.26) & (room[i] == room[j])
    assert len(found) == len(set(found)) and near.sum() > 100
    assert set(zip(i[near], j[near])) <= set(found)
    assert all(room[a] == room[b] for a, b in found)


def test_swimmers_that_do_not_meet_agree_with_the_better_sorting_study():
    # That study follows each swimmer until it leaves. Here those that leave are replaced.
    found = summary(*sorter(GUIDED, CORNER, 1.0, 0.1, NONE, 2, 25.0, 200.0, 0.05, 1200, D, seed=2, radius=0.0))
    kept, other = sorted_by_exit(*two_exits(GUIDED, CORNER, 1.0, 2, 25.0, 0.05, 4000, D, seed=3))[:, :2].T
    for stage in (0, 1):
        for value, error, expected in ((*found[stage, :2], kept[stage]), (*found[stage, 2:4], other[stage])):
            assert value == pytest.approx(expected, abs=4 * np.hypot(error, np.sqrt(expected * (1 - expected) / 4000)))


def test_the_crowd_stays_constant_and_no_swimmer_is_lost():
    counts, inside, _ = sorter(GUIDED, CORNER, 1.0, 0.35, ALL, 2, 25.0, 60.0, 0.035, 130, D, seed=4)
    number = 2 * round(0.35 * AREA / (np.pi * RADIUS**2) / 2)
    assert inside[0] == pytest.approx(number)
    # All that leave the first box have entered the second. The few more or fewer that left it are the change in those inside.
    entered, left = counts[:, 0].sum(), counts[:, 1].sum()
    assert entered > 200 and abs(entered - left) < number


def test_share_and_its_error():
    whole = np.full(BLOCKS, 100)
    part = np.random.default_rng(5).binomial(100, 0.3, size=(1000, BLOCKS))
    found = np.array([share(row, whole) for row in part])
    assert found[:, 0].mean() == pytest.approx(0.3, abs=0.002)
    assert found[:, 1].mean() == pytest.approx(np.sqrt(0.3 * 0.7 / 100 / BLOCKS), rel=0.05)


def test_a_crowd_spoils_the_first_box_but_the_second_still_cleans_up():
    found = summary(*sorter(GUIDED, CORNER, 1.0, 0.5, ALL, 2, 25.0, 100.0, 0.025, 190, D, seed=6))
    assert found[0, 4] < 0.87  # about 0.77, and 0.94 without collisions
    assert found[1, 4] > 0.95  # about 0.99
    assert found[1, 6] < 0.5 * found[0, 6]  # the second box is much emptier
