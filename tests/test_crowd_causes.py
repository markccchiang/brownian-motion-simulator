"""Check the simulation that finds out why crowds let swimmers out faster."""

import numpy as np
import pytest

from analysis import hard_disk_pressure, mean_and_error
from cases.crowd_causes import KNOCKS, PASSIVE, RUN_LENGTH, combine, crowd, held_at_wall
from cases.crowded_swimmers import RADIUS, SPEED, crowded_time
from cases.guided_checks import escape_times

D = 0.005


def test_held_at_wall():
    positions = np.array([[1.1, 1.0], [1.1, 1.0], [1.1, 0.0], [2.5, 0.0], [3.9, 0.0], [2.5, -1.88]])
    heading = np.array([np.pi, 0.0, np.pi, np.pi, 0.0, -1.0])
    # Into the exit wall, away from it, into the exit, in the middle, into the back wall, into the bottom wall
    assert held_at_wall(positions, heading).tolist() == [True, False, False, False, True, True]


@pytest.mark.parametrize("kind, speed, seed", [("Push", SPEED, 1), (PASSIVE, 0.0, 2)])
def test_alone_matches_the_escape_times(kind, speed, seed):
    mean, error, _ = crowd(kind, 0.0, (), 100.0, 0.035, 100, D, seed)
    exact, spread = mean_and_error(SPEED * escape_times("Push", RUN_LENGTH, speed, RADIUS, 0.0, False, 0.035, 600, D, seed + 10))
    assert mean == pytest.approx(exact, abs=4 * np.hypot(error, spread))


def test_putting_swimmers_back_anywhere_or_at_a_free_place_gives_the_same_time():
    anywhere = crowd("Push", 0.35, (), 100.0, 0.025, 1, D, seed=3)
    free = crowded_time("Push", 0.35, RADIUS, RUN_LENGTH, 100.0, 0.25, 1, D, seed=4)
    assert anywhere[0] == pytest.approx(free[0], abs=4 * np.hypot(anywhere[1], free[1]))


def test_pressure_at_low_density():
    # The second virial coefficient of hard disks is twice their area.
    assert hard_disk_pressure(0.0) == 1
    assert (hard_disk_pressure(1e-5) - 1) / 1e-5 == pytest.approx(2, rel=1e-3)


def test_crowds_help_even_without_swimming_and_knocks_do_not_matter():
    passive = [crowd(PASSIVE, c, (), 60.0, 0.025, 150, D, seed=5)[0] for c in (0.0, 0.5)]
    assert passive[1] < passive[0] / 2  # about a third
    push = crowd("Push", 0.5, (), 60.0, 0.025, 1, D, seed=6)
    held = crowd("Push", 0.5, (KNOCKS,), 60.0, 0.025, 1, D, seed=7)
    assert push[0] == pytest.approx(held[0], abs=4 * np.hypot(push[1], held[1]))


def test_combine():
    assert combine([(10.0, 3.0, 0.2), (12.0, 4.0, 0.4)]) == pytest.approx((11.0, 2.5, 0.3))
