"""Compare drift, trap, Langevin and closed-box cases with theory, within 4 standard errors."""

import numpy as np
import pytest

from analysis import (
    bin_average,
    binned_density,
    box_density,
    falling_density,
    langevin_msd,
    mean_and_error,
    trap_variance,
)
from cases import closed_box, constant_drift, harmonic_trap, langevin
from simulation import START, WALL_X, X_MAX

D = 0.005


def assert_density_matches(positions, density, edges):
    """Chi-squared test, over the bins expected to hold at least 10 particles."""
    n = len(positions)
    measured, _ = binned_density(positions, edges)
    observed = measured * np.diff(edges) * n
    expected = bin_average(density, edges) * np.diff(edges) * n
    used = expected >= 10
    chi2 = ((observed - expected)[used] ** 2 / expected[used]).sum()
    assert used.sum() >= 8
    assert chi2 < used.sum() + 4 * np.sqrt(2 * used.sum())


@pytest.mark.parametrize("t", [50, 600, 5000])
def test_falling_density_formula(t):
    def density(z, t=t):
        return falling_density(z, t, 3.0, 0.005, D)

    z = np.linspace(0, 15, 30001)
    assert np.trapezoid(density(z), z) == pytest.approx(1, abs=1e-5)
    # It solves dp/dt = v dp/dz + D d2p/dz2 ...
    z, h, dt = np.linspace(0.5, 4, 8), 1e-2, 1e-2 * t
    rate = (density(z, t + dt) - density(z, t - dt)) / (2 * dt)
    up, mid, down = density(z + h), density(z), density(z - h)
    flow = 0.005 * (up - down) / (2 * h) + D * (up - 2 * mid + down) / h**2
    assert rate == pytest.approx(flow, abs=2e-5)
    # ... with no flow through the floor.
    p0, p1, p2 = density(np.array([0, 1e-3, 2e-3]))
    assert 0.005 * p0 + D * (4 * p1 - p2 - 3 * p0) / 2e-3 == pytest.approx(0, abs=1e-6)


def test_constant_drift():
    velocity, dt = 0.005, 1.0
    times = [200, 600, 4800]
    heights = constant_drift.run(10000, times, dt, 3.0, velocity, D, seed=1)
    for t, z in zip(times, heights):
        assert_density_matches(z, lambda x, t=t: falling_density(x, t, 3.0, velocity, D), np.linspace(0, 6, 25))
    mean, error = mean_and_error(heights[-1])
    # Finite steps raise the settled mean height by exactly v dt / 2.
    assert abs(mean - (D / velocity + velocity * dt / 2)) < 4 * error


def test_harmonic_trap():
    rate, dt = 0.01, 1.0
    t, x = harmonic_trap.run(20000, 500, dt, 2.0, rate, D, seed=2)
    mean, mean_error = mean_and_error(x, axis=1)
    variance, variance_error = harmonic_trap.variance_and_error(x)
    for i in (50, 150, 500):
        assert abs(mean[i] - 2 * np.exp(-rate * t[i])) < 4 * mean_error[i]
        # Finite steps raise the settled variance by the factor 1 / (1 - rate dt / 2).
        theory = trap_variance(t[i], rate, D) / (1 - rate * dt / 2)
        assert abs(variance[i] - theory) < 4 * variance_error[i]


def test_langevin():
    t, squared, correlation = langevin.run(10000, 1000, 0.05, 1.0, D, seed=3)
    msd, msd_error = mean_and_error(squared, axis=1)
    memory, memory_error = mean_and_error(correlation / (2 * D), axis=1)
    assert (abs(msd - langevin_msd(t, 1.0, D)) < 4 * msd_error).all()
    assert (abs(memory - np.exp(-t)) < 4 * memory_error).all()


def test_langevin_msd_limits():
    assert langevin_msd(1e-3, 1.0, D) == pytest.approx(2 * D * 1e-6, rel=1e-3)
    assert langevin_msd(1e5, 1.0, D) == pytest.approx(4 * D * 1e5, rel=1e-4)


def test_closed_box():
    t, x = closed_box.run(20000, 1000, 1.0, D, seed=4)
    assert x.min() >= WALL_X and x.max() <= X_MAX
    edges = np.linspace(WALL_X, X_MAX, 25)
    for i in (20, 100, 1000):
        assert_density_matches(x[i], lambda s, i=i: box_density(s, t[i], START[0], WALL_X, X_MAX, D), edges)
    mode, error = mean_and_error(closed_box.slowest_mode(x[180]))
    theory = closed_box.slowest_mode(START[0]) * np.exp(-(np.pi**2) * D * 180 / closed_box.LENGTH**2)
    assert abs(mode - theory) < 4 * error
