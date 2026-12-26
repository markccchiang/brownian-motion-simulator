"""Check how the escape time in a crowd is split into parts."""

import numpy as np
import pytest

from cases.crowd_delays import AIMED, PARTS, RUN_LENGTH, Watch, split_time
from cases.crowded_swimmers import GUIDED, RADIUS, SPEED, crowded_escapes
from simulation import step_dt

D = 0.005
SETTINGS = {"distance": 40.0, "sigma": 0.25, "swimmers": 100, "diffusion": D}


def test_the_parts_add_up_and_blocked_time_is_found_by_place():
    found = split_time("Guided", 0.35, seed=1, **SETTINGS | {"distance": 20.0})
    parts, places = found[1 : 1 + len(PARTS)], found[1 + len(PARTS) :]
    assert parts.sum() == pytest.approx(found[0])
    assert places.sum() == pytest.approx(parts[1])


def test_watching_changes_nothing():
    dt = step_dt(D, 0.025)
    runs = [crowded_escapes(GUIDED, 0.2, RADIUS, RUN_LENGTH, 5.0, 0.025, 1, D, seed=2, watch=watch) for watch in (None, Watch(0, dt))]
    assert np.array_equal(runs[0][3], runs[1][3])


def test_single_swimmers_that_know_the_way():
    # They start at 0.1 to 2.9 from the wall and swim straight to 0.2, which is 2.7^2 / (2 x 2.8) on average.
    _, moving, blocked, *_ = split_time("Knows the way to the wall", 0.0, seed=3, **SETTINGS)
    assert moving + blocked == pytest.approx(2.7**2 / 5.6, rel=0.08)
    assert blocked == pytest.approx(0, abs=0.15)


def test_a_crowd_blocks_swimmers_on_their_way_to_the_wall():
    alone, crowd = (split_time("Guided", c, seed=4, **SETTINGS) for c in (0.0, 0.35))
    assert crowd[2] > alone[2] + 2  # about 4 to 5 more
    assert crowd[4] + crowd[5] < alone[4] + alone[5]  # less time at the wall and the exit


def test_skills_help_single_swimmers():
    times = {skill: split_time(skill, 0.0, seed=5, **SETTINGS)[0] for skill in ("Guided", "Slides the right way", AIMED)}
    assert times["Slides the right way"] < 0.85 * times["Guided"]  # about 0.7
    assert times[AIMED] < 0.4 * times["Guided"]  # about 0.25
