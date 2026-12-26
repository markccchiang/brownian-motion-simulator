"""Check imperfect walls against the earlier studies in their limits."""

import numpy as np
import pytest

from analysis import mean_and_error
from cases.guided_checks import RULES, escape_times
from cases.imperfect_walls import AWAY, NORMALS, SPEED, imperfect_times, turn_to, wall
from cases.wall_angles import escape_times as angle_escape_times

D = 0.005


def times(run_length=10.0, sigma=0.05, particles=800, seed=1, **changes):
    return mean_and_error(imperfect_times(**dict(wall(**changes)), run_length=run_length, sigma=sigma, particles=particles, diffusion=D, seed=seed))


def close(a, b, errors=4):
    assert a[0] == pytest.approx(b[0], abs=errors * np.hypot(a[1], b[1]))


def test_turning_keeps_the_direction_along_the_wall():
    # Into the bottom wall, to the right and to the left, and into the exit wall, upwards.
    assert np.degrees(turn_to(np.radians([-30.0, -150.0]), NORMALS[2], np.array([20.0, 20.0]))) == pytest.approx([20, 160])
    assert np.degrees(turn_to(np.radians([135.0]), NORMALS[0], np.array([-10.0]))) == pytest.approx([100])


def test_perfect_walls_match_the_guided_rule():
    rule = "Guided (leave others at 45 degrees)"
    assert RULES[rule] == ("push", AWAY)
    close(times(), mean_and_error(escape_times(rule, 10.0, SPEED, 0.0, 0.0, False, 0.05, 800, D, seed=2)))


def test_other_walls_that_always_trap_match_push():
    close(times(run_length=1.6, leak=1.0), mean_and_error(escape_times("Push", 1.6, SPEED, 0.0, 0.0, False, 0.05, 800, D, seed=3)))


@pytest.mark.parametrize("angle", [0.0, 40.0])
def test_a_fixed_leaving_angle_matches_the_earlier_study(angle):
    close(times(angle=angle), mean_and_error(angle_escape_times(int(angle), int(AWAY), SPEED, SPEED / 10, 0.05, 800, D, seed=4)))


def test_an_exit_wall_that_lets_go_at_once_holds_nobody():
    close(times(hold=1e-3), times(missed=1.0, seed=5))


def test_results_do_not_depend_on_what_counts_as_a_visit():
    settings = dict(wall(missed=0.6))
    near, far = (mean_and_error(imperfect_times(**settings, run_length=100.0, sigma=0.05, particles=1500, diffusion=D, seed=6, visit=v)) for v in (0.1, 0.4))
    close(near, far)


def test_letting_go_does_not_depend_on_the_step():
    close(times(hold=1.0, sigma=0.035), times(hold=1.0, sigma=0.025, seed=7))
