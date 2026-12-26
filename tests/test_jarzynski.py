"""Check the work of pulls on a trapped particle against theory."""

import numpy as np
import pytest

from analysis import dragging_work, free_energy_estimate, mean_and_error, stiffening_work, trap_variance
from cases.jarzynski import DISTANCE, RATE, RATIO, group_estimates, log_ratio, loosen, pull
from simulation import exact_trap_step

D = 0.005
STIFFENING = np.log(RATIO) / 2  # exact free-energy difference


def rng(seed):
    return np.random.default_rng(seed)


def test_exact_step_matches_the_trap_formulas_for_any_step():
    x = exact_trap_step(np.full(100000, 2.0), 0.5, RATE, 80.0, D, rng(1))
    mean, error = mean_and_error(x)
    assert mean == pytest.approx(0.5 + 1.5 * np.exp(-0.8), abs=4 * error)
    variance, error = mean_and_error((x - x.mean()) ** 2)
    assert variance == pytest.approx(trap_variance(80.0, RATE, D), abs=4 * error)


@pytest.mark.parametrize("duration", [0.3, 3.0, 30.0])
def test_dragging_work_is_normal_with_the_known_mean_and_variance(duration):
    work = pull(DISTANCE, 1.0, duration / RATE, 300, 50000, D, rng(2))
    theory = dragging_work(DISTANCE, duration / RATE, RATE, D)
    mean, error = mean_and_error(work)
    assert mean == pytest.approx(theory, abs=4 * error)
    assert work.var() == pytest.approx(2 * theory, rel=4 * np.sqrt(2 / len(work)))
    third, error = mean_and_error(((work - mean) / work.std()) ** 3)
    assert third == pytest.approx(0, abs=4 * error)


def test_sudden_and_slow_limits_of_the_mean_work():
    assert dragging_work(DISTANCE, 1e-3, RATE, D) == pytest.approx(RATE * DISTANCE**2 / (2 * D), rel=1e-4)
    assert dragging_work(DISTANCE, 1e7, RATE, D) == pytest.approx(DISTANCE**2 / (D * 1e7), rel=1e-4)  # friction only
    assert stiffening_work(RATIO, 0.0, RATE) == pytest.approx((RATIO - 1) / 2)
    assert stiffening_work(RATIO, 1e6, RATE) == pytest.approx(STIFFENING, abs=1e-3)


@pytest.mark.parametrize("duration", [0.1, 1.0, 10.0])
def test_stiffening_work_and_jarzynski(duration):
    work = pull(0.0, RATIO, duration / RATE, 300, 50000, D, rng(3))
    mean, error = mean_and_error(work)
    assert mean == pytest.approx(stiffening_work(RATIO, duration / RATE, RATE), abs=4 * error)
    estimate, error = free_energy_estimate(work)
    assert estimate == pytest.approx(STIFFENING, abs=4 * error)


def test_jarzynski_holds_even_for_two_jumps():
    # Dragging and stiffening at once. The free-energy difference depends only on the stiffness.
    estimate, error = free_energy_estimate(pull(1.0, RATIO, 0.5 / RATE, 2, 200000, D, rng(4)))
    assert estimate == pytest.approx(STIFFENING, abs=4 * error)


def test_crooks():
    options = (0.3 / RATE, 100, 200000, D)
    work, ratio, error = log_ratio(pull(0.0, RATIO, *options, rng(5)), loosen(RATIO, *options, rng(6)), np.linspace(0, 3, 16))
    assert len(work) == 15
    assert (ratio - work + STIFFENING) / error == pytest.approx(0, abs=4)


def test_too_few_pulls_overestimate():
    work = pull(DISTANCE, 1.0, 3 / RATE, 100, 100000, D, rng(7))
    few, many = group_estimates(work, 10), group_estimates(work, 1000)
    assert few[0] > many[0] + 1 and many[0] > 0
    # Groups of one pull give the mean work.
    assert group_estimates(work, 1)[0] == pytest.approx(work.mean())
