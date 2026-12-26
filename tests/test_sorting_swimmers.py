"""Check that an exit off centre sorts swimmers by the direction they turn, as the geometry says."""

import numpy as np
import pytest

from analysis import mean_and_error
from cases.guided_checks import escape_times
from cases.sorting_swimmers import GUIDED, LEFT, RIGHT, corner_shares, leaving_times, purity

D = 0.005


def close(a, b):
    (m, dm), (n, dn) = mean_and_error(a), mean_and_error(b)
    assert m == pytest.approx(n, abs=4 * np.hypot(dm, dn))


@pytest.mark.parametrize("rule, circle", [("Push", 2.5), (GUIDED, 1.0)])
def test_mirrored_exit_swaps_the_two_kinds(rule, circle):
    close(leaving_times(rule, 1.0, circle, 25.0, 0.05, 800, D, seed=1), leaving_times(rule, -1.0, -circle, 25.0, 0.05, 800, D, seed=2))


def test_push_and_guided_rules_favour_opposite_kinds():
    for rule, circle, faster in (("Push", 2.5, LEFT), (GUIDED, 1.0, RIGHT)):
        fast, slow = (leaving_times(rule, 1.0, turn * circle, 25.0, 0.05, 600, D, seed=3).mean() for turn in (faster, -faster))
        assert fast < slow / 2


@pytest.mark.parametrize("circle, leave", [(2.4, True), (-2.4, False), (3.2, True), (-3.2, True)])
def test_without_noise_push_lets_out_those_whose_circle_reaches_the_exit(circle, leave):
    # Swimmers leave the exit wall at one circle radius from the corner they come from. The edge of the
    # exit is at 0.8 from the upper corner and 2.8 from the lower one.
    speed, noise = 0.08, 1e-7
    run = {"run_length": 1e6, "speed": speed, "radius": 0.0, "centre": 1.0, "tumble": False, "sigma": np.sqrt(2 * noise * 0.25)}
    lap = 2 * np.pi * abs(circle) / speed
    times = escape_times("Push", **run, particles=300, diffusion=noise, seed=4, circling=speed / circle, limit=5 * lap)
    late = np.mean(times > 2 * lap)  # some leave at once, from where they start
    assert np.mean(np.isfinite(times)) > 0.99 if leave else late > 0.4 and np.all(~np.isfinite(times[times > 2 * lap]))


def test_guided_rule_gathers_swimmers_in_the_corner_they_turn_away_from():
    upper, lower = corner_shares(GUIDED, 1.0, 25.0, 0.05, 500, D, seed=5)
    assert lower > 4 / 12 > 1 / 24 > upper  # evenly spread: 1 / 12 each


def test_purity_of_kinds_that_leave_alike_and_of_perfect_sorting():
    fast = np.arange(1.0, 1001.0)
    assert purity(fast, fast, 0.5) == pytest.approx((0.5, 0.5), abs=0.01)
    assert purity(fast, fast + 1000, 0.9) == pytest.approx((1, 1 / 1.1), abs=0.01)
