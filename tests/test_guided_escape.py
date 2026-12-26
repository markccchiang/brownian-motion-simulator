"""Check the escape estimates and the effect of gate width on guided swimmers."""

import numpy as np
import pytest

from analysis import bouncing_escape_time, escape_time, mean_and_error
from cases.example_paths import START, path
from cases.guided_escape import GUIDED, bounce_estimate, faster, mean_escape, ratio, step_size
from cases.wall_sliding import escapes

D = 0.005


def test_bouncing_swimmers_match_the_formula_without_diffusion():
    # Diffusion is weak enough here to make almost no difference.
    mean, error = mean_escape("bounce", 0.4, 0.02, 0.4, 0.002, 2000, 1e-5, seed=1)
    assert mean == pytest.approx(bouncing_escape_time(0.4, 12, 0.4), abs=4 * error)


def test_bounce_estimate_without_swimming_is_the_diffusion_formula():
    assert bounce_estimate(0.4, 1e-9, D) == pytest.approx(escape_time(0.4, 3, 4, D), rel=1e-4)


def test_default_gate_is_the_video_gate():
    times, _ = escapes("push", 0.16, 0.1, 0.05, 200, D, seed=1)
    assert mean_escape("push", 0.16, 0.1, 0.4, 0.05, 200, D, seed=1) == mean_and_error(times)


def test_narrow_gates_get_smaller_steps():
    assert step_size(0.2, 0.05) == 0.025
    assert step_size(0.4, 0.05) == 0.05


def test_ratio_and_faster():
    a, b = np.array([[6.0, 0.3], [2.0, 0.1]]), np.array([[3.0, 0.2], [4.0, 0.4]])
    assert np.array_equal(faster(a, b), [[3.0, 0.2], [2.0, 0.1]])
    value, error = ratio(a, b)
    assert value == pytest.approx([2, 0.5])
    assert error[0] == pytest.approx(2 * np.hypot(0.05, 0.2 / 3))


def test_guiding_helps_more_at_a_narrower_gate():
    def speed_up(width, seed):
        bounce = np.array(mean_escape("bounce", 0.08, 0.005, width, 0.05, 300, D, seed))
        guided = np.array(mean_escape(GUIDED, 0.08, 0.005, width, 0.05, 300, D, seed + 1))
        return ratio(bounce, guided)

    (narrow, narrow_error), (wide, wide_error) = speed_up(0.4, 3), speed_up(1.6, 5)
    assert narrow - wide > 4 * np.hypot(narrow_error, wide_error)


def test_example_path_leaves_through_the_gate():
    points, time = path(GUIDED, D, seed=1)
    assert tuple(points[0]) == START
    assert np.all(points[:-1, 0] >= 1) and points[-1, 0] < 1
    # The last step crosses the wall within the gate.
    (x0, y0), (x1, y1) = points[-2:]
    assert abs(y0 + (1 - x0) * (y1 - y0) / (x1 - x0)) <= 0.2
    assert time == pytest.approx((len(points) - 1) * 0.25)
