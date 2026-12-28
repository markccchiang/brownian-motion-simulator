"""Check the Brownian gyrator against exact results, and its formulas against equations solved directly."""

import numpy as np
import pytest

from analysis import filmed_area, gyrator_covariance, gyrator_motion, mean_and_error, trap_matrix
from cases.gyrator import balance, swept
from simulation import coupled_trap_step

D = 0.005
TURN = np.array([[0.0, 1.0], [-1.0, 0.0]])


def solve(pull, right):
    """Solve pull S + S pull^T = right for S."""
    one = np.eye(2)
    return np.linalg.solve(np.kron(pull, one) + np.kron(one, pull), right.ravel()).reshape(2, 2)


@pytest.mark.parametrize("soft, stiff, angle, ratio", [(4, 16, 45, 4), (4, 16, 20, 0.3), (1, 30, -70, 9), (5, 5, 30, 4)])
def test_formulas_against_matrix_equations(soft, stiff, angle, ratio):
    stiffness, temperatures = trap_matrix(soft, stiff, np.radians(angle)), (1.0, ratio)
    pull, noise = D * stiffness, D * np.diag(temperatures)
    covariance = solve(pull, 2 * noise)
    assert gyrator_covariance(stiffness, temperatures) == pytest.approx(covariance)
    mean, growth, entropy = gyrator_motion(stiffness, temperatures, D)
    # The area grows at the rate r.M.r on average, given the position r.
    rate = -TURN @ pull / 2
    rate = (rate + rate.T) / 2
    assert mean == pytest.approx(np.trace(rate @ covariance), abs=1e-15)
    # For the variance after a long time, take out what the area still has to gain from where the particle is now.
    kick = TURN.T / 2 + 2 * solve(pull.T, rate)
    assert growth == pytest.approx(np.trace(2 * noise @ kick @ covariance @ kick.T))
    # Entropy: mean square of the velocity of the steady flow, weighted with friction / temperature
    flow = noise @ np.linalg.inv(covariance) - pull
    assert entropy == pytest.approx(np.trace(np.linalg.inv(noise) @ flow @ covariance @ flow.T), abs=1e-15)


def test_published_torque():
    # Filliger and Reimann: torque k (T1 - T2) (u1 - u2) sin(2 angle) / (u1 + u2). It is twice the area over the mobility.
    angle = 0.4
    mean = gyrator_motion(trap_matrix(4.0, 16.0, angle), (1.0, 3.0), D)[0]
    assert 2 * mean / D == pytest.approx((1 - 3) * (4 - 16) * np.sin(2 * angle) / -20)


def test_precision_costs_at_least_two_units_of_entropy():
    for ratio in (1.01, 2.0, 50.0):
        stiffness = trap_matrix(4.0, 16.0, np.pi / 4)
        mean, growth, entropy = gyrator_motion(stiffness, (1.0, ratio), D)
        cost = entropy * growth / (2 * mean**2)
        assert cost == pytest.approx(1 + entropy / (D * np.trace(stiffness)))
        assert cost >= 1


def follow(ratio, particles, time, dt, seed):
    """Return the area swept out by each particle and the last positions."""
    rng = np.random.default_rng(seed)
    stiffness, temperatures = trap_matrix(4.0, 16.0, np.pi / 4), (1.0, ratio)
    positions = rng.multivariate_normal((0, 0), gyrator_covariance(stiffness, temperatures), size=particles)
    area = np.zeros(particles)
    for _ in range(round(time / dt)):
        new = coupled_trap_step(positions, stiffness, temperatures, D, dt, rng)
        area += swept(positions, new)
        positions = new
    return area, positions


def test_large_steps_keep_the_steady_spread():
    # Steps of 0.8 of the shortest relaxation time
    positions = follow(4.0, 40000, 500.0, 10.0, seed=1)[1]
    expected = gyrator_covariance(trap_matrix(4.0, 16.0, np.pi / 4), (1.0, 4.0))
    error = np.sqrt((np.outer(np.diag(expected), np.diag(expected)) + expected**2) / 40000)
    assert np.all(np.abs(np.cov(positions.T) - expected) < 4 * error)


def test_circling_and_its_spread():
    area = follow(4.0, 4000, 1000.0, 0.125, seed=2)[0]
    stiffness = trap_matrix(4.0, 16.0, np.pi / 4)
    mean, growth, _ = gyrator_motion(stiffness, (1.0, 4.0), D)
    rate, error = mean_and_error(area)
    assert rate / 1000 == pytest.approx(mean, abs=4 * error / 1000 + 0.01 * abs(mean))
    # The start adds a constant to the variance, worth a few relaxation times out of 1000.
    assert area.var() / 1000 == pytest.approx(growth, rel=4 * np.sqrt(2 / 4000) + 0.03)


def test_no_circling_at_one_temperature():
    area = follow(1.0, 4000, 300.0, 0.25, seed=3)[0]
    rate, error = mean_and_error(area)
    assert abs(rate) < 4 * error


def test_slow_films_miss_the_circling():
    stiffness, temperatures = trap_matrix(4.0, 16.0, np.pi / 4), (1.0, 4.0)
    mean = gyrator_motion(stiffness, temperatures, D)[0]
    assert filmed_area(stiffness, temperatures, D, 1e-4) == pytest.approx(mean, rel=1e-4)
    assert abs(filmed_area(stiffness, temperatures, D, 300.0)) < 0.01 * abs(mean)
    rng = np.random.default_rng(4)
    first = rng.multivariate_normal((0, 0), gyrator_covariance(stiffness, temperatures), size=40000)
    last = first
    for _ in range(100):
        last = coupled_trap_step(last, stiffness, temperatures, D, 0.1, rng)
    seen, error = mean_and_error(swept(first, last) / 10)
    assert seen == pytest.approx(filmed_area(stiffness, temperatures, D, 10.0), abs=4 * error)


def test_balance_of_opposite_values():
    # For a Gaussian whose variance is twice its mean, a value is exp(value) times likelier than its opposite.
    values = np.random.default_rng(5).normal(1.0, np.sqrt(2), size=200000)
    centres, logs, errors = balance(values, 0.25)
    assert len(centres) > 8
    assert np.all(np.abs(logs - centres) < 4 * errors + 0.01)
