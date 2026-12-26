"""Check the mixed wall rules and the measurements of wall stays and arrivals."""

import numpy as np
import pytest

from cases.self_propelled import escape_times
from cases.wall_sliding import escapes, share_along_wall, turn_at_walls, wall_stays

D = 0.005


@pytest.mark.parametrize(
    "rule, expected",
    [
        ("push", (180, 0, 90)),
        ("bounce", (0, 180, -90)),
        ("push on dividing wall only", (180, 180, -90)),
        ("bounce on dividing wall only", (0, 0, 90)),
    ],
)
def test_which_walls_turn_swimmers(rule, expected):
    # Swimmers heading straight into the dividing, right and top walls.
    heading = np.radians([180.0, 0.0, 90.0])
    away = np.array([[1, 0], [-1, 0], [0, -1]])
    result = np.degrees(turn_at_walls(heading, away, rule))
    assert np.cos(np.radians(result - expected)) == pytest.approx(1)


@pytest.mark.parametrize("rule, bounce", [("push", False), ("bounce", True)])
def test_escape_times_match_the_earlier_study(rule, bounce):
    times, entries = escapes(rule, 0.16, 0.1, 0.05, 200, D, seed=1)
    assert np.array_equal(times, escape_times(0.16, 0.1, 0.05, 200, D, seed=1, bounce=bounce))
    assert len(entries) == len(times)
    # Everyone who entered the half circle did so inside it.
    assert np.nanmin(entries) >= 0 and np.nanmax(entries) < 0.6


def test_share_along_wall_leaves_out_unknown_arrivals():
    share, _ = share_along_wall(np.array([0.05, 0.05, 0.5, 0.5, np.nan]))
    assert share == 0.5


def test_pushing_swimmers_stay_longer_at_walls():
    push, push_error = wall_stays("push", 0.08, 0.05, 0.05, 100, D, seed=2)
    bounce, bounce_error = wall_stays("bounce", 0.08, 0.05, 0.05, 100, D, seed=3)
    assert push - bounce > 4 * np.hypot(push_error, bounce_error)
