"""Check the bits learned by sorting, and the work of swimmers against an exact relation for walls that they push."""

import numpy as np
import pytest

from analysis import mean_and_error, sorted_bits, swimming_work, turning_work
from cases.guided_checks import disk_step
from cases.self_propelled import random_headings
from cases.sorting_cost import OPTIONS, costs
from cases.sorting_leaks import leaky_rows
from cases.sorting_swimmers import SPEED
from simulation import CLOSED, WALL_X, X_MAX, Y_MAX, Y_MIN, step_dt, swim

D = 0.005


def test_bits():
    assert sorted_bits(1.0, 0.0) == pytest.approx(1)  # sorted without a mistake
    assert sorted_bits(0.5, 0.5) == pytest.approx(0)  # not sorted
    assert sorted_bits(0.0, 0.0) == 0  # nobody came out
    assert sorted_bits(0.99, 0.01) == pytest.approx(1 - 0.0808, abs=1e-4)
    assert sorted_bits(0.4, 0.1) == pytest.approx(sorted_bits(0.8, 0.2) / 2)  # half is taken out and stays mixed


def test_a_torque_that_turns_a_swimmer():
    # The torque over kT is the turning rate over the rotational diffusion constant, and its work the torque times the angle.
    run_length, circle, distance = 25.0, 2.0, 30.0
    rng = np.random.default_rng(1)
    heading = np.zeros(20000)
    dt = distance / SPEED / 100
    for _ in range(100):
        _, heading = swim(heading, SPEED, SPEED / run_length, dt, rng, SPEED / circle)
    mean, error = mean_and_error(heading * run_length / circle)
    assert mean == pytest.approx(turning_work(distance, run_length, circle), abs=4 * error)


def test_work_of_swimmers_that_push():
    # Pushing leaves the heading e alone, so the mean of e.r changes at the rate <e.v> - Dr <e.r> + w <e'.r>, with e' at a right angle to e.
    rng = np.random.default_rng(2)
    particles, turning, circling, sigma = 1000, SPEED / 5, SPEED / 2.5, 0.025
    dt = step_dt(D, sigma)
    positions = rng.uniform((WALL_X, Y_MIN), (X_MAX, Y_MAX), size=(particles, 2))
    heading = random_headings(particles, rng)

    def along(heading, positions):
        return (np.column_stack((np.cos(heading), np.sin(heading))) * positions).sum(axis=1)

    start, work, expected = along(heading, positions), 0, 0
    steps = round(60 / (SPEED * dt))
    for _ in range(steps):
        expected = expected + (turning * along(heading, positions) - circling * along(heading + np.pi / 2, positions)) * dt
        swum, heading = swim(heading, SPEED, turning, dt, rng, circling)
        before = positions
        positions, _, _ = disk_step(positions, swum + rng.normal(scale=sigma, size=positions.shape), 0.0, CLOSED)
        work = work + swimming_work(positions - before, swum, dt, D)
    expected = (expected + along(heading, positions) - start) * SPEED / D
    mean, error = mean_and_error(work - expected)
    assert mean == pytest.approx(0, abs=4 * error + 0.02 * expected.mean())
    assert work.mean() < 0.9 * 60 * SPEED / D  # walls that are pushed save work


def test_work_in_the_sorter():
    # Without diffusion, walls that bounce never hold a swimmer up, so it spends what a free one does. Through leaks, too.
    diffusion = D / 500
    _, end, times, work = leaky_rows("Bounce", 1.0, 2.5, 1.0, 2, 25.0, 0.05 / np.sqrt(500), 500, diffusion, seed=3, cost=True)
    assert work.mean() == pytest.approx(times.mean() * SPEED / diffusion, rel=0.02)
    kept, other, bits, time, swimming, turning, each, error = costs(end, times, work, 25.0, 2.5)
    assert time == pytest.approx(times.mean()) and each == pytest.approx((swimming + turning) / bits)


def test_sorting_costs_far_more_than_it_must():
    _, end, times, work = leaky_rows(*OPTIONS[0], 0.0, 2, 25.0, 0.05, 1000, D, seed=4, cost=True)
    *_, each, error = costs(end, times, work, 25.0, 1.0)
    assert 1000 < each < 2200 and error < 100
