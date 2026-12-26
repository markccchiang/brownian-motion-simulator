"""Check swimmers that turn steadily against theory, and against straight swimmers when they hardly turn."""

import numpy as np
import pytest

from analysis import (
    active_diffusion, active_msd, circling_diffusion, circling_disk_escape_time, circling_msd, mean_and_error,
)
from cases.circling_swimmers import DISK_NOISE, DISK_OPENING, SPEED, box_time, disk_time
from cases.guided_checks import disk_step, escape_times
from simulation import CLOSED, WALL_X, X_MAX, Y_MAX, Y_MIN, swim

D = 0.005


def test_free_motion_matches_theory():
    speed, turning, circling, dt, steps = 0.1, 0.05, 0.2, 0.25, 400
    rng = np.random.default_rng(1)
    positions, heading = np.zeros((4000, 2)), rng.uniform(0, 2 * np.pi, 4000)
    for i in range(1, steps + 1):
        move, heading = swim(heading, speed, turning, dt, rng, circling)
        positions += move + rng.normal(scale=np.sqrt(2 * D * dt), size=positions.shape)
        if i % 100 == 0:
            mean, error = mean_and_error((positions**2).sum(axis=1))
            assert mean == pytest.approx(circling_msd(i * dt, speed, turning, circling, D), abs=4 * error)


def test_formulas_without_circling_match_those_of_straight_swimmers():
    t = np.linspace(0, 100, 11)
    assert circling_msd(t, 0.1, 0.05, 0.0, D) == pytest.approx(active_msd(t, 0.1, 0.05, D))
    assert circling_diffusion(0.1, 0.05, 0.0, D) == pytest.approx(active_diffusion(0.1, 0.05, D))


def test_long_time_slope_is_the_diffusion_constant():
    slope = circling_msd(1001.0, 0.1, 0.05, 0.2, D) - circling_msd(1000.0, 0.1, 0.05, 0.2, D)
    assert slope == pytest.approx(4 * circling_diffusion(0.1, 0.05, 0.2, D))


def test_swimmers_without_noise_swim_in_a_circle():
    rng = np.random.default_rng(1)
    position, heading, distances = np.zeros(2), np.zeros(1), []
    for _ in range(1000):
        move, heading = swim(heading, 1.0, 0.0, 2 * np.pi / 1000, rng, circling=1.0)
        position = position + move[0]
        distances.append(np.hypot(*(position - (0, 1))))  # counterclockwise around (0, 1)
    assert distances == pytest.approx(np.ones(1000), abs=1e-3)
    assert position == pytest.approx([0, 0], abs=1e-3)


@pytest.mark.parametrize("circling", [0.4, 0.6, 0.8])
def test_escape_from_a_disk_without_noise(circling):
    mean, error = disk_time(circling, *DISK_NOISE["Almost no noise"], 0.005, 1500, seed=2)
    assert mean == pytest.approx(circling_disk_escape_time(DISK_OPENING, circling), abs=4 * error)


def test_best_circling_in_a_disk_is_below_one():
    # Upadhyaya and Akella (2024) found the fastest escape at about 0.8.
    slow, best, fast = (disk_time(w, *DISK_NOISE["Published noise"], 0.009, 1500, seed=3) for w in (0.2, 0.8, 1.5))
    assert best[0] + 4 * best[1] < min(slow[0] - 4 * slow[1], fast[0] - 4 * fast[1])


def test_direction_of_circling_does_not_matter_for_a_central_exit():
    left, right = (box_time("Push", a, 100.0, 0.05, 800, D, seed=4) for a in (3.0, -3.0))
    assert left[0] == pytest.approx(right[0], abs=4 * np.hypot(left[1], right[1]))


def test_very_large_circles_match_straight_swimmers():
    rule = "Guided (leave others at 45 degrees)"
    straight = mean_and_error(SPEED * escape_times(rule, 25.0, SPEED, 0.0, 0.0, False, 0.05, 800, D, seed=5))
    circling = box_time(rule, 1000.0, 25.0, 0.05, 800, D, seed=6)
    assert circling[0] == pytest.approx(straight[0], abs=4 * np.hypot(circling[1], straight[1]))


@pytest.mark.parametrize("radius, walls", [(1.4, 0), (1.7, 2), (2.2, 4)])
def test_orbit_without_noise_goes_around_the_box_if_the_circle_is_large_enough(radius, walls):
    # A circling swimmer leaves a wall at one circle radius from the corner. The box is 3 x 4,
    # so it reaches the next wall if the radius is above 1.5 on the short walls and 2 on the long ones.
    rng = np.random.default_rng(1)
    positions, heading = rng.uniform((WALL_X, Y_MIN), (X_MAX, Y_MAX), size=(200, 2)), rng.uniform(0, 2 * np.pi, 200)
    dt = 2 * np.pi * radius / 1000
    touched = np.zeros((200, 4), dtype=bool)
    for i in range(6000):
        move, heading = swim(heading, 1.0, 0.0, dt, rng, 1 / radius)
        positions, exit_wall, others = disk_step(positions, move, 0.0, CLOSED)
        if i >= 5000:  # the sixth turn
            touched |= np.column_stack((exit_wall[:, 0] > 0, others[:, 0] < 0, others[:, 1] > 0, others[:, 1] < 0))
    assert np.mean(touched.sum(axis=1) == walls) > 0.95
