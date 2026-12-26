"""Check barrier crossing with inertia against theory in its limits, and the simulation against the numerical solution."""

import numpy as np
import pytest

from analysis import crossing_time, energy_loss, inertial_crossing_factor, mean_and_error, spatial_factor, turnover_factor
from cases.kramers_turnover import A, crossing_factor, start, transition_state_rate, well_frequency
from simulation import inertial_double_well_step

D = 0.005


def test_numerical_solution_without_inertia():
    # At high friction, the rate is one over the crossing time of the double-well study.
    friction, barrier = 30.0, 6.0
    frequency = well_frequency(barrier, D)
    rate = 1 / crossing_time(barrier, A, frequency * A**2 / (8 * barrier * friction))
    assert inertial_crossing_factor(barrier, friction) == pytest.approx(rate / transition_state_rate(barrier, frequency), rel=0.02)


def test_numerical_solution_does_not_depend_on_the_number_of_functions():
    for friction in (0.03, 1.0):
        coarse, fine = inertial_crossing_factor(5.0, friction, 60, 300), inertial_crossing_factor(5.0, friction, 90, 600, 0.27)
        assert coarse == pytest.approx(fine, rel=1e-3)


def test_formula_in_its_limits():
    assert turnover_factor(10.0, 20.0) == pytest.approx(spatial_factor(20.0), rel=1e-6)
    assert turnover_factor(10.0, 1e-6) == pytest.approx(energy_loss(10.0, 1e-6) / 2, rel=0.02)
    assert spatial_factor(100.0) == pytest.approx(np.sqrt(0.5) / 100, rel=1e-3)


def test_energy_loss_on_one_swing():
    # Friction takes the energy friction x (v / thermal speed)^2 per time, in kT. Follow a swing from just beside the top.
    barrier, dt = 5.0, 1e-3
    speed = 1 / np.sqrt(8 * barrier)
    rng = np.random.default_rng(1)
    x, v, loss = np.array([1e-4]), np.array([0.0]), 0.0
    for _ in range(40000):
        x, v = inertial_double_well_step(x, v, barrier, A, 0.0, speed, dt, rng)
        loss += (v[0] / speed) ** 2 * dt
        if x[0] < 2e-4 and v[0] < 0:
            break
    assert loss == pytest.approx(energy_loss(barrier, 1.0), rel=1e-3)


def test_steps_keep_equilibrium():
    rng = np.random.default_rng(2)
    x, v, speed = start(3.0, 20000, 1.0, rng)
    before = mean_and_error(x**2)
    for _ in range(300):
        x, v = inertial_double_well_step(x, v, 3.0, A, 0.3, speed, 0.1, rng)
    after = mean_and_error(x**2)
    assert after[0] == pytest.approx(before[0], abs=4 * np.hypot(before[1], after[1]))
    kinetic, error = mean_and_error((v / speed) ** 2)
    assert kinetic == pytest.approx(1, abs=4 * error + 0.01)


@pytest.mark.parametrize("friction", [0.1, 1.0, 10.0])
def test_simulation_matches_the_numerical_solution(friction):
    rate, error = crossing_factor(3.0, friction, 0.1, 5.0, 1000, D, seed=3)
    assert rate == pytest.approx(inertial_crossing_factor(3.0, friction), abs=4 * error)
