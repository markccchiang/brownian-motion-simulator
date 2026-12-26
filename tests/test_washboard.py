"""Check motion on a tilted washboard against theory."""

import numpy as np
import pytest

from analysis import washboard_motion
from cases.washboard import PERIOD, critical_tilt, slide

D = 0.005


def test_formula_without_bumps_and_for_steep_slopes():
    assert washboard_motion(0.0, 3.0, PERIOD, D) == pytest.approx((3 * D, D))
    speed, diffusion = washboard_motion(2.0, 100 * critical_tilt(2.0), PERIOD, D)
    assert (speed, diffusion) == pytest.approx((100 * critical_tilt(2.0) * D, D), rel=1e-3)


def test_formula_for_a_small_tilt():
    # Without tilt, the diffusion constant is D over the means of exp(U) and exp(-U) (Lifson and Jackson),
    # and Einstein's relation gives the drift.
    u = 3 * np.cos(2 * np.pi * np.arange(1000) / 1000)
    exact = D / (np.exp(u).mean() * np.exp(-u).mean())
    speed, diffusion = washboard_motion(3.0, 1e-4, PERIOD, D)
    assert diffusion == pytest.approx(exact, rel=1e-3)
    assert speed / 1e-4 == pytest.approx(exact, rel=1e-3)


def test_formula_for_rare_hops():
    # Hops at random times make the diffusion constant half the period times the speed.
    speed, diffusion = washboard_motion(20.0, 0.5 * critical_tilt(20.0), PERIOD, D)
    assert diffusion == pytest.approx(PERIOD * speed / 2, rel=1e-3)


def test_spreading_at_the_critical_tilt_grows_with_the_height():
    low, high = (washboard_motion(h, critical_tilt(h), PERIOD, D)[1] for h in (50.0, 100.0))
    assert high / low == pytest.approx(2 ** (2 / 3), rel=0.01)


@pytest.mark.parametrize("height, ratio", [(2.0, 0.5), (5.0, 0.8), (20.0, 1.0), (5.0, 2.0)])
def test_simulation_matches_the_formula(height, ratio):
    speed, speed_error, diffusion, error = slide(height, ratio, 0.1, 2000, D, seed=1)[0]
    exact = washboard_motion(height, ratio * critical_tilt(height), PERIOD, D)
    assert speed == pytest.approx(exact[0], abs=4 * speed_error)
    assert diffusion == pytest.approx(exact[1], abs=4 * error)
