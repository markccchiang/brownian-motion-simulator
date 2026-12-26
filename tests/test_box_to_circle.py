"""Check the chambers between a square and a circle against formulas for their limits."""

import numpy as np
import pytest

from analysis import aligned_disk_escape_time, bouncing_escape_time, mean_and_error, touch_chance
from cases.box_to_circle import AREA, EXIT, MAKERS, SHAPES, Shape, cut_circle, escape_times, exit_wall, guides, polygon, slide_past_time
from cases.guided_checks import escape_times as box_escape_times


@pytest.mark.parametrize("family, value", SHAPES)
def test_chambers_have_the_same_area_and_hold_the_exit(family, value):
    shape = MAKERS[family](value)
    x, y = shape.edge.T
    assert abs((x[:-1] * y[1:] - x[1:] * y[:-1]).sum()) == pytest.approx(AREA, rel=1e-5)
    # The exit just fits, and starts on the wall.
    assert shape.contact(np.array([[shape.exit_x, 0.49 * EXIT]]))[0][0] < 1e-6
    assert exit_wall(family, value) >= EXIT


def test_guiding_share_of_a_square_is_one_side():
    assert guides("polygon", 4)[0] == pytest.approx(0.25, abs=1e-3)
    assert guides("bowed square", 0.01)[0] == pytest.approx(0.25, abs=1e-2)
    assert polygon(4).guide_angle(0.25) == pytest.approx(np.pi / 4, abs=1e-3)


@pytest.mark.parametrize("family, value", [("polygon", 6), ("rounded square", 0.9), ("bowed square", 0.1)])
def test_bouncing_swimmers_match_the_estimate(family, value):
    mean, error = mean_and_error(escape_times(MAKERS[family](value), 0, "bounce", "bounce", 10.0, 1e-4, 0.01, 500, seed=1))
    assert mean == pytest.approx(bouncing_escape_time(EXIT, AREA, 1.0), abs=4 * error)


def test_lined_up_swimmers_in_a_circle_match_the_formula():
    mean, error = mean_and_error(escape_times(cut_circle(EXIT), 1, 0, 0, 1000.0, 1e-4, 0.005, 1000, seed=2))
    assert mean == pytest.approx(aligned_disk_escape_time(2 * np.arcsin(EXIT / 2), 1.0), abs=4 * error)


@pytest.mark.parametrize("rule, near, far", [("Lines up", 0, 0), ("Guided (leave others at 45 degrees)", "push", 45)])
def test_a_rectangle_matches_the_box_code(rule, near, far):
    # The box of the earlier studies is 3 by 4 with an exit 0.4 wide: here at half size, with speed 1.
    box = Shape([(1, 0), (-1, 0), (0, 1), (0, -1)], [0.75, 0.75, 1, 1])
    ours = mean_and_error(escape_times(box, 2 / 7, near, far, 5.0, 0.005 / 0.16, 0.01, 1000, seed=3))
    theirs = 0.04 * np.array(mean_and_error(box_escape_times(rule, 10.0, 0.08, 0.0, 0.0, False, 0.05, 1000, 0.005, seed=4)))
    assert ours[0] == pytest.approx(theirs[0], abs=4 * np.hypot(ours[1], theirs[1]))


def test_touch_chance_is_the_arcsine_law_for_diffusion():
    start = (1.0 - 0.2) / (1.0 + 0.2)
    assert touch_chance(1.0, 0.2, 0.5) == pytest.approx(2 / np.pi * np.arccos(np.sqrt(start)), rel=1e-4)
    assert touch_chance(0.2, 0.2, 0.25) == pytest.approx(1)
    # Beta distribution, by drawing from it.
    last = np.random.default_rng(6).beta(0.25, 0.75, 400000)
    assert touch_chance(1.0, 0.2, 0.25) == pytest.approx((last > start).mean(), abs=0.003)


def test_swimmers_slide_past_an_exit_in_a_flat_wall():
    mean, error = mean_and_error(escape_times(cut_circle(1.0), 1, 0, 0, 1e8, 1e-4, 0.002, 600, seed=5))
    assert mean == pytest.approx(slide_past_time(1.0, 0.5), abs=4 * error)


def test_randomly_accelerated_swimmers_stay_off_the_wall_with_exponent_one_quarter():
    rng = np.random.default_rng(7)
    start = 100000
    y, speed = np.zeros((2, start))
    left = {}
    for i in range(1, 1025):
        kick = rng.normal(size=len(y))
        y, speed = y + speed + kick / 2, speed + kick
        y, speed = y[y > 0], speed[y > 0]
        left[i] = len(y)
    assert np.log(left[64] / left[1024]) / np.log(16) == pytest.approx(0.25, abs=0.01)
