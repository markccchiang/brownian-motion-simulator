"""Check chambers of other sizes, and the step sizes of the run-length study."""

import numpy as np
import pytest

from analysis import mean_and_error
from cases.chamber_size import DEPTH, HEIGHT, bounce_estimate, chamber, chamber_escape, growth
from cases.guided_escape import RULES
from cases.guided_escape import bounce_estimate as estimate_by_width
from cases.run_length import step_size
from cases.wall_sliding import escapes
from simulation import BOX, GATE, step_dt, step_with_contacts, uniform_right

D = 0.005


def test_default_chamber_is_the_video_chamber():
    assert chamber(DEPTH, HEIGHT) == BOX
    times, _ = escapes("push", 0.16, 0.1, 0.05, 200, D, seed=1)
    assert chamber_escape("push", 0.16, 0.1, DEPTH, HEIGHT, 0.05, 200, D, seed=1)[:2] == mean_and_error(times)


@pytest.mark.parametrize("rule", RULES)
def test_doubling_every_length_is_the_same_as_doubling_the_speed(rule):
    # With lengths doubled and times multiplied by 4, D is unchanged, the speed
    # halves and the turning rate falls to a quarter.
    small, _ = escapes(rule, 0.16, 0.1, 0.05, 200, D, seed=2)
    gate = (2 * GATE[0], 2 * GATE[1])
    large, _ = escapes(rule, 0.08, 0.025, 0.1, 200, D, 2, gate, chamber(2 * DEPTH, 2 * HEIGHT))
    assert large == pytest.approx(4 * small)


def test_particles_fill_and_stay_in_another_chamber():
    rng = np.random.default_rng(3)
    box = chamber(6, 10)
    positions = uniform_right(2000, rng, box)
    for _ in range(50):
        positions, _ = step_with_contacts(positions, 0.2, rng, (np.inf, np.inf), box=box)
    assert np.all(positions >= (1, -5)) and np.all(positions <= (7, 5))
    assert np.all(np.ptp(positions, axis=0) > (5.8, 9.8))


def test_estimate_agrees_with_the_gate_width_study():
    assert bounce_estimate(DEPTH, HEIGHT, 0.08, D) == pytest.approx(estimate_by_width(0.4, 0.08, D))


def test_growth_recovers_a_power_law():
    sizes = np.array([1.0, 2.0, 4.0])
    power, error = growth(sizes, np.column_stack((3 * sizes**1.5, 0.03 * sizes**1.5)))
    assert power == pytest.approx(1.5)
    assert error == pytest.approx(np.hypot(0.01, 0.01) / np.log(4))


def test_fast_swimmers_get_smaller_steps():
    assert step_size(0.02, 0.05, 0.04, D) == 0.05
    assert 1.28 * step_dt(D, step_size(1.28, 0.05, 0.04, D)) == pytest.approx(0.04)
