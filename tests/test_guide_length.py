"""Check the length of the guiding wall, and ridges on it."""

import numpy as np
import pytest

from cases.crowded_swimmers import GUIDED, RADIUS, crowded_escapes, stop_at_ridges
from cases.guide_length import RUN_LENGTH, WALL, guided_time

D = 0.005
SETTINGS = {"distance": 40.0, "sigma": 0.25, "swimmers": 100, "diffusion": D}


def test_a_guide_as_long_as_the_wall_is_the_guided_rule():
    runs = [crowded_escapes(GUIDED, 0.2, RADIUS, RUN_LENGTH, 5.0, 0.025, 1, D, seed=1, guide=guide) for guide in (WALL, np.inf)]
    assert np.array_equal(runs[0][3], runs[1][3])


def test_ridges_out_of_reach_change_nothing():
    runs = [crowded_escapes(GUIDED, 0.2, RADIUS, RUN_LENGTH, 5.0, 0.025, 1, D, seed=1, ridge=ridge) for ridge in (WALL, np.inf)]
    assert np.array_equal(runs[0][3], runs[1][3])


def test_ridges_work_one_way():
    # Up and away from the exit, down and away, back towards the exit, and away but too far from the wall.
    before = np.array([0.55, -0.55, 0.65, 0.55])
    positions = np.array([[1.1, 0.65], [1.1, -0.65], [1.1, 0.55], [1.3, 0.65]])
    heading = np.radians([135.0, 225.0, 225.0, 135.0])  # all point into the exit wall
    moved, turned = stop_at_ridges(before, positions, heading, 1.2, RADIUS, 45)
    assert moved == pytest.approx(np.array([[1.1, 0.55], [1.1, -0.55], [1.1, 0.55], [1.3, 0.65]]))
    # Those that are stopped slide back along the exit wall.
    expected = np.radians([225.0, 135.0, 225.0, 135.0])
    assert np.cos(turned - expected) == pytest.approx(np.ones(4))


def test_a_short_guide_is_slow_and_ridges_at_its_ends_repair_it():
    full, short, repaired = (guided_time(g, r, 0.0, seed=s, **SETTINGS) for s, (g, r) in enumerate(((WALL, np.inf), (2.0, np.inf), (2.0, 2.0))))
    assert short[0] > 2 * full[0]  # about 3 times
    assert repaired[0] < 0.7 * short[0]  # about half


def test_one_way_ridges_help_single_swimmers():
    plain, ridged = guided_time(WALL, np.inf, 0.0, seed=5, **SETTINGS), guided_time(WALL, 0.8, 0.0, seed=6, **SETTINGS)
    assert plain[0] - ridged[0] > 3 * np.hypot(plain[1], ridged[1])
    assert ridged[0] / plain[0] == pytest.approx(0.78, abs=0.12)
