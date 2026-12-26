"""Check walls that swimmers leave at a set angle."""

import numpy as np
import pytest

from analysis import aligned_disk_escape_time, mean_and_error
from cases.circular_chamber import bounce, disk_escapes
from cases.wall_angles import escape_times
from cases.wall_sliding import escapes
from simulation import leave_at

D = 0.005


def test_swimmers_leave_at_the_angle_and_keep_their_direction_along_the_wall():
    # Into the left wall going up, the top wall going left, and away from the left wall.
    heading = np.radians([170.0, 100.0, 30.0])
    away = np.array([[1, 0], [0, -1], [1, 0]])
    assert np.degrees(leave_at(heading, away, np.radians(20))) == pytest.approx([70, -160, 30])


def test_an_angle_of_zero_lines_swimmers_up():
    heading = np.radians([170.0, 190.0])
    assert np.degrees(leave_at(heading, np.array([[1, 0], [1, 0]]), 0.0)) == pytest.approx([90, -90])


def test_curved_walls_use_the_same_angle():
    # At the top of the circle, the wall runs left and right.
    heading, wall = np.radians([80.0, 100.0, -90.0]), np.radians([90.0, 90.0, 90.0])
    turned = bounce(heading, wall, 0.0, np.radians(20))
    assert np.degrees(turned) % 360 == pytest.approx([340, 200, 270])


@pytest.mark.parametrize(
    "exit_rule, other_rule, name",
    [("push", "push", "push"), ("bounce", "bounce", "bounce"), ("push", "bounce", "push on dividing wall only")],
)
def test_plain_rules_match_the_earlier_studies(exit_rule, other_rule, name):
    times = escape_times(exit_rule, other_rule, 0.16, 0.1, 0.05, 200, D, seed=1)
    assert np.array_equal(times, escapes(name, 0.16, 0.1, 0.05, 200, D, seed=1)[0])


def test_lined_up_swimmers_in_a_circle_match_the_published_limit():
    times = disk_escapes(0.0, 1.0, 1e-5, 0.05, 0.005, 1500, 1e-9, seed=2, angle=0.0)
    mean, error = mean_and_error(times)
    assert mean == pytest.approx(aligned_disk_escape_time(0.05, 1.0), abs=4 * error)
