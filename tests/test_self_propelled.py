"""Compare self-propelled particles with theory, within 4 standard errors."""

import numpy as np
import pytest

from analysis import active_diffusion, active_msd, mean_and_error
from cases import gate_width, self_propelled
from simulation import step_dt, step_sigma

D = 0.005


def test_free_swimmers():
    t, squared = self_propelled.run_free(5000, 4000, 0.25, 0.1, 0.02, D, seed=1)
    msd, error = mean_and_error(squared, axis=1)
    assert (abs(msd - active_msd(t, 0.1, 0.02, D)) < 4 * error).all()


def test_active_msd_limits():
    # Ballistic at short times, once thermal motion is removed; diffusive at long times.
    assert active_msd(0.01, 0.1, 0.02, 0) == pytest.approx((0.1 * 0.01) ** 2, rel=1e-3)
    assert active_msd(1e6, 0.1, 0.02, D) == pytest.approx(4 * active_diffusion(0.1, 0.02, D) * 1e6, rel=1e-3)


def assert_same_mean(a, b):
    (mean_a, error_a), (mean_b, error_b) = mean_and_error(a), mean_and_error(b)
    assert abs(mean_a - mean_b) < 4 * np.hypot(error_a, error_b)


def test_escape_without_swimming_is_passive():
    active = self_propelled.escape_times(0.0, 0.1, 0.05, 2000, D, seed=2)
    assert_same_mean(active, gate_width.escape_times(0.4, 0.05, 2000, D, seed=3))


def test_fast_turning_acts_like_extra_diffusion():
    # Runs of length speed / turning = 0.05 are short compared with the gate.
    speed, turning, sigma = 0.1, 2.0, 0.025
    active = self_propelled.escape_times(speed, turning, sigma, 1000, D, seed=4)
    effective = active_diffusion(speed, turning, D)
    passive_sigma = step_sigma(effective, step_dt(D, sigma))
    assert_same_mean(active, gate_width.escape_times(0.4, passive_sigma, 1000, effective, seed=5))
