"""Check the circular chamber against formulas for its limits."""

import numpy as np
import pytest

from analysis import bouncing_escape_time, disk_escape_time, mean_and_error, slow_disk_escape_time
from cases.circular_chamber import FULL, bounce, disk_escapes
from simulation import disk_step


def test_paths_leave_only_through_the_opening():
    rng = np.random.default_rng(1)
    start = np.array([[0.95, 0.0], [0.0, 0.95], [0.0, 0.0]])
    push = np.array([[0.1, 0.0], [0.0, 0.1], [0.1, 0.0]])
    positions, left, hit = disk_step(start, 0.0, rng, 0.2, push)
    assert left.tolist() == [True, False, False]
    assert hit.tolist() == [False, True, False]
    assert positions[1] == pytest.approx([0, 0.95])
    assert positions[2] == pytest.approx([0.1, 0])


def test_crossing_point_decides_not_the_end_point():
    # This path ends beyond the opening, but crosses the wall before reaching it.
    angle = 0.3
    start = 0.99 * np.array([[np.cos(angle), np.sin(angle)]])
    _, left, hit = disk_step(start, 0.0, np.random.default_rng(1), 0.4, np.array([[0.3, -0.3]]))
    assert not left[0] and hit[0]


def test_walls_bounce_only_outside_the_guiding_arc():
    heading, wall = np.radians([80.0, 80.0, 200.0]), np.radians([90.0, 30.0, 90.0])
    # The first leaves at the mirrored angle, the second is guided, the third already heads inwards.
    assert np.degrees(bounce(heading, wall, np.pi / 2)) == pytest.approx([280, 80, 200])


def test_diffusion_matches_the_formula():
    times = disk_escapes(FULL, 0.0, 1.0, 1.6, 1e-4, 800, 1.0, seed=2, spread=True)
    mean, error = mean_and_error(times)
    assert mean == pytest.approx(disk_escape_time(1.6, 1.0), abs=4 * error)


def test_an_open_disk_is_left_as_by_plain_diffusion():
    assert disk_escape_time(FULL, 2.0) == pytest.approx(1 / 16)
    assert disk_escape_time(FULL, 2.0, "centre") == pytest.approx(1 / 8)


def test_slow_pushing_swimmers_match_the_formula():
    mean, error = mean_and_error(disk_escapes(FULL, 1.0, 1 / 30, 0.05, 0.01, 800, 1e-4, seed=3))
    assert mean == pytest.approx(slow_disk_escape_time(0.05, 1.0, 1 / 30), abs=4 * error)


def test_bouncing_swimmers_match_the_estimate():
    mean, error = mean_and_error(disk_escapes(0.0, 1.0, 0.5, 0.2, 0.01, 800, 1e-4, seed=4))
    assert mean == pytest.approx(bouncing_escape_time(0.2, np.pi, 1.0), abs=4 * error)
