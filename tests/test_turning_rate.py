"""Check the wall rules and the search for the fastest turning rate."""

import numpy as np
import pytest

from cases.self_propelled import random_headings
from cases.turning_rate import fastest_turning
from simulation import (
    CLOSED,
    WALL_X,
    X_MAX,
    Y_MAX,
    Y_MIN,
    step_dt,
    step_with_contacts,
    swim,
    turn_away,
    uniform_right,
)

D = 0.005


class NoNoise:
    def normal(self, scale, size):
        return np.zeros(size)


@pytest.mark.parametrize(
    "start, push, away",
    [
        ((2.0, 0.0), (0.2, 0.0), (0, 0)),  # no wall
        ((1.1, 0.0), (-0.2, 0.0), (0, 0)),  # through the gate
        ((1.1, 1.0), (-0.2, 0.0), (1, 0)),  # dividing wall, from the right
        ((0.9, 1.0), (0.2, 0.0), (-1, 0)),  # dividing wall, from the left
        ((3.9, 1.9), (0.2, 0.2), (-1, -1)),  # corner
        ((-1.9, -1.9), (-0.2, -0.2), (1, 1)),
    ],
)
def test_contacts(start, push, away):
    _, result = step_with_contacts(np.array([start]), 0.1, NoNoise(), push=np.array([push]))
    assert tuple(result[0]) == away


def test_turn_away():
    heading = np.radians([30, 150, 30, -135])
    away = np.array([[0, 0], [1, 0], [1, 0], [1, 1]])
    # Unchanged; mirrored; already leaving; out of a corner.
    assert np.degrees(turn_away(heading, away)) == pytest.approx([30, 30, 30, 45])


def share_near_walls(bounce):
    """Return the share of long-run swimmers within 0.1 of a wall of a closed chamber."""
    rng = np.random.default_rng(1)
    positions, heading = uniform_right(4000, rng), random_headings(4000, rng)
    for _ in range(2000):
        move, heading = swim(heading, 0.08, 0.01, step_dt(D, 0.05), rng)
        positions, away = step_with_contacts(positions, 0.05, rng, CLOSED, move)
        if bounce:
            heading = turn_away(heading, away)
    x, y = positions.T
    return ((x < WALL_X + 0.1) | (x > X_MAX - 0.1) | (y < Y_MIN + 0.1) | (y > Y_MAX - 0.1)).mean()


def test_swimmers_gather_at_walls_only_if_not_turned():
    evenly_spread = 1 - (2.8 * 3.8) / 12
    assert share_near_walls(bounce=False) > 3 * evenly_spread
    assert share_near_walls(bounce=True) < 1.1 * evenly_spread


def test_fastest_turning_finds_a_known_minimum():
    turnings = np.geomspace(0.001, 1, 10)
    means = 500 * np.exp(0.1 * np.log(turnings / 0.03) ** 2)
    best, low, high = fastest_turning(turnings, means, 0.01 * means, np.random.default_rng(1))
    assert best == pytest.approx(0.03, rel=1e-6)
    assert low < best < high
    # A curve that keeps falling has no minimum inside the scan.
    assert fastest_turning(turnings, 1 / turnings, 0.01 / turnings, np.random.default_rng(1)) is None
    # Nor does a curve that is flat for slow turning.
    flat = 500 * (1 + turnings) + np.where(turnings < 0.002, 5, 0)
    assert fastest_turning(turnings, flat, 0.01 * flat, np.random.default_rng(1)) is None
