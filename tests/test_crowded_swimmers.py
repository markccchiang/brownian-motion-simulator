"""Check the collisions between swimmers, and crowds in limits where the answer is known."""

import numpy as np
import pytest

from analysis import full_exit_escape_time, mean_and_error
from cases.crowded_swimmers import AREA, BLOCKS, GUIDED, RADIUS, SPEED, crowded_escapes, crowded_time, push_apart
from cases.guided_checks import WIDTH, escape_times

D = 0.005


def all_pairs(number):
    return np.triu_indices(number, 1)


def smallest_distance(positions):
    i, j = all_pairs(len(positions))
    return np.hypot(*(positions[i] - positions[j]).T).min()


def test_two_overlapping_disks_move_half_the_overlap_each():
    apart = push_apart(np.array([[0.0, 0.0], [0.12, 0.0]]), all_pairs(2), 0.1)
    assert apart == pytest.approx(np.array([[-0.04, 0.0], [0.16, 0.0]]))


def test_disks_that_do_not_touch_stay():
    positions = np.array([[0.0, 0.0], [0.21, 0.0], [0.0, 0.3]])
    assert push_apart(positions, all_pairs(3), 0.1) == pytest.approx(positions)


def test_pushing_apart_removes_overlaps_and_keeps_the_centre_of_mass():
    positions = np.random.default_rng(1).uniform(0, 2, size=(40, 2))  # 31% covered
    apart = push_apart(positions, all_pairs(40), 0.1, sweeps=500)
    assert smallest_distance(positions) < 0.1
    assert smallest_distance(apart) >= 0.2 * 0.995
    assert apart.mean(axis=0) == pytest.approx(positions.mean(axis=0))


def test_a_crowd_of_one_escapes_like_swimmers_that_do_not_meet():
    # Replacing those that leave must give the same mean time as following each until it leaves.
    number, rate, _, _ = crowded_escapes(GUIDED, 0.0, RADIUS, 25.0, 60.0, 0.035, 300, D, seed=1)
    assert number == 1
    rate, error = mean_and_error([block.mean() for block in np.array_split(rate, BLOCKS)])
    mean, spread = mean_and_error(SPEED * escape_times(GUIDED, 25.0, SPEED, RADIUS, 0.0, False, 0.035, 1500, D, seed=2))
    assert SPEED / rate == pytest.approx(mean, abs=4 * np.hypot(spread, SPEED * error / rate**2))


def test_crowded_swimmers_keep_apart_and_stay_inside():
    number, _, _, positions = crowded_escapes(GUIDED, 0.35, RADIUS, 100.0, 10.0, 0.0175, 1, D, seed=3)
    assert number == round(0.35 * AREA / (np.pi * RADIUS**2)) == len(positions)
    # The walls act after the swimmers are pushed apart, so a few near the walls overlap until the next step.
    distance = np.hypot(*(positions[all_pairs(number)[0]] - positions[all_pairs(number)[1]]).T)
    assert np.count_nonzero(distance < 2 * RADIUS * 0.95) < 0.1 * number
    assert distance.min() > 2 * RADIUS * 0.6
    assert np.all((positions[:, 0] > 1) & (positions[:, 0] <= 3.9 + 1e-9) & (np.abs(positions[:, 1]) <= 1.9 + 1e-9))


def test_full_exit():
    # Packed disks of radius r have the density 1 / (2 sqrt(3) r^2) and pass the exit at the speed v.
    r, number = 0.1, 100
    flow = SPEED * WIDTH / (2 * np.sqrt(3) * r**2)
    assert SPEED * number / flow == pytest.approx(full_exit_escape_time(number * np.pi * r**2 / AREA, AREA, WIDTH))


def test_heading_straight_for_the_exit_beats_the_guided_rule_and_the_full_exit():
    aimed = crowded_time(GUIDED, 0.5, RADIUS, 100.0, 20.0, 0.175, 1, D, seed=6, aimed=True)
    guided = crowded_time(GUIDED, 0.5, RADIUS, 100.0, 20.0, 0.175, 1, D, seed=7)
    assert aimed[0] < 0.8 * guided[0]  # about 0.6 times
    assert aimed[0] < 0.8 * full_exit_escape_time(0.5, AREA, WIDTH)  # about half


def test_guided_rule_still_wins_in_a_crowd():
    guided = crowded_time(GUIDED, 0.35, RADIUS, 100.0, 20.0, 0.25, 1, D, seed=4)
    push = crowded_time("Push", 0.35, RADIUS, 4.0, 40.0, 0.25, 1, D, seed=5)
    assert push[0] > 2 * guided[0]  # about 4 times
