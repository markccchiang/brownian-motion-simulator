"""Check disks against the walls and the edges of the exit."""

import numpy as np
import pytest

from analysis import mean_and_error
from cases.gate_width import escape_times as diffusion_escape_times
from cases.guided_checks import disk_step, escape_times, turn_from
from cases.wall_angles import escape_times as point_escape_times

D = 0.005
GATE = (-0.2, 0.2)


def step(start, move, radius):
    positions, exit_wall, others = disk_step(np.array([start]), np.array([move]), radius, GATE)
    return positions[0], exit_wall[0], others[0]


def test_disks_stop_a_radius_from_flat_walls():
    position, exit_wall, others = step((1.15, 1.0), (-0.1, 0.0), 0.1)
    assert position == pytest.approx([1.15, 1.0]) and exit_wall.tolist() == [1, 0]
    position, _, others = step((2.0, 1.85), (0.0, 0.1), 0.1)
    assert position == pytest.approx([2.0, 1.85]) and others.tolist() == [0, -1]


def test_disks_roll_off_the_edge_of_the_exit():
    # The disk overlaps the upper edge at (1, 0.2) from inside the opening.
    position, exit_wall, _ = step((1.12, 0.15), (-0.05, 0.0), 0.1)
    assert np.hypot(position[0] - 1, position[1] - 0.2) > 0.1
    assert np.hypot(*exit_wall) == pytest.approx(1)
    assert exit_wall[0] > 0 and exit_wall[1] < 0


def test_disks_leave_only_with_room_on_both_sides():
    assert step((1.01, 0.0), (-0.02, 0.0), 0.1)[0][0] < 1
    assert step((1.01, 0.14), (-0.02, 0.0), 0.1)[0][0] >= 1


@pytest.mark.parametrize("rule, expected", [("push", 200), ("bounce", 250), (30, 255)])
def test_walls_turn_headings_about_any_direction(rule, expected):
    # A wall facing down and to the right, met at 25 degrees from its surface.
    normal = np.array([[np.cos(np.radians(-45)), np.sin(np.radians(-45))]])
    turned = turn_from(np.radians([200.0]), normal, rule)
    assert np.degrees(turned) % 360 == pytest.approx([expected])


@pytest.mark.parametrize("rule, exit_rule, other_rule", [("Lines up", 0, 0), ("Guided (bounce elsewhere)", "push", "bounce")])
def test_points_match_the_earlier_code(rule, exit_rule, other_rule):
    ours = mean_and_error(escape_times(rule, 1.6, 0.16, 0.0, 0.0, False, 0.05, 1000, D, seed=1))
    theirs = mean_and_error(point_escape_times(exit_rule, other_rule, 0.16, 0.1, 0.05, 1000, D, seed=2))
    assert ours[0] == pytest.approx(theirs[0], abs=4 * np.hypot(ours[1], theirs[1]))


def test_tumbling_swimmers_match_the_bounce_estimate():
    # Swimming dominates here, so tumbling should make no difference to bouncing swimmers.
    mean, error = mean_and_error(escape_times("Bounce", 5.0, 0.4, 0.0, 0.0, True, 0.002, 1000, 1e-5, seed=3))
    assert mean == pytest.approx(np.pi * 12 / (0.4 * 0.4), abs=4 * error)


def test_resting_points_match_the_gate_width_study():
    ours = mean_and_error(escape_times("Push", 1.0, 1e-9, 0.0, 0.0, False, 0.05, 400, D, seed=4))
    theirs = mean_and_error(diffusion_escape_times(0.4, 0.05, 400, D, seed=5))
    assert ours[0] == pytest.approx(theirs[0], abs=4 * np.hypot(ours[1], theirs[1]))
