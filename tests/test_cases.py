"""Compare each case with its textbook formula, within 4 standard errors.

Seeds are fixed, so results don't change from run to run.
"""

import numpy as np
import pytest

import Brownian_motion
from analysis import escape_time, mean_and_error, survival, write_csv
from cases import first_passage, free_diffusion, gate_width
from simulation import GATE, WALL_X, X_MAX, X_MIN, Y_MAX, Y_MIN, step, step_dt, step_sigma, uniform_right

D = 0.005


class FixedMoves:
    """Stand-in random generator that returns chosen moves."""

    def __init__(self, moves):
        self.moves = np.array(moves, dtype=float)

    def normal(self, scale, size):
        return self.moves


def test_step_size_and_time_step_are_inverse():
    assert step_sigma(D, 1.0) == pytest.approx(0.1)
    assert step_dt(D, step_sigma(D, 0.3)) == pytest.approx(0.3)


@pytest.mark.parametrize(
    "start, move, end",
    [
        ((1.1, 0.0), (-0.2, 0.0), (0.9, 0.0)),  # through the gate, leftwards
        ((0.9, 0.0), (0.2, 0.0), (1.1, 0.0)),  # through the gate, rightwards
        ((1.1, 1.0), (-0.2, 0.0), (1.1, 1.0)),  # off the dividing wall
        ((0.9, -1.0), (0.2, 0.0), (0.9, -1.0)),
        ((1.1, 0.3), (-0.2, -0.3), (0.9, 0.0)),  # path meets the wall inside the gate
        ((3.9, 1.9), (0.2, 0.2), (3.9, 1.9)),  # off the outer corner
    ],
)
def test_walls_and_gate(start, move, end):
    result = step(np.array([start]), 0.1, FixedMoves([move]))
    assert result[0] == pytest.approx(end)


def test_particles_stay_in_box_and_closed_gate_holds():
    rng = np.random.default_rng(1)
    positions = uniform_right(2000, rng)
    for _ in range(500):
        positions = step(positions, 0.3, rng, gate=(9, 9))
        assert (positions[:, 0] >= WALL_X).all() and (positions[:, 0] <= X_MAX).all()
        assert (positions[:, 1] >= Y_MIN).all() and (positions[:, 1] <= Y_MAX).all()


def test_free_diffusion():
    t, squared, final = free_diffusion.run(4000, 100, 1.0, D, seed=1)
    fitted, error = free_diffusion.fit_diffusion(t, squared)
    assert error < 0.03 * D
    assert abs(fitted - D) < 4 * error
    # A Gaussian has fourth moment 3 variance^2.
    x = final.ravel() / np.sqrt(2 * D * t[-1])
    fourth, fourth_error = mean_and_error(x**4)
    assert abs(fourth - 3) < 4 * fourth_error


def test_first_passage():
    n = 40000
    t, simple, corrected = first_passage.run(n, 500, 1.0, 1.0, D, seed=2)
    theory = survival(t, 1.0, D)
    for i in (100, 200, 500):
        error = first_passage.binomial_error(theory[i], n)
        assert abs(corrected[i] - theory[i]) < 4 * error
        # Without the correction, missed touches leave too many survivors.
        assert simple[i] - theory[i] > 4 * error


def test_escape_time_limits():
    # A fully open side is 1-D diffusion to an absorber.
    assert escape_time(4, 3, 4, D) == pytest.approx(3**2 / (3 * D))
    # Halving a small gate adds A ln(2) / (pi D).
    added = escape_time(0.01, 3, 4, D) - escape_time(0.02, 3, 4, D)
    assert added == pytest.approx(12 * np.log(2) / (np.pi * D), rel=1e-3)


@pytest.mark.parametrize("width", [0.4, 4.0])
def test_simulated_escape_time_approaches_theory(width):
    # The error is roughly proportional to the step size, so extrapolate to zero.
    coarse, coarse_error = mean_and_error(gate_width.escape_times(width, 0.08, 2000, D, seed=3))
    fine, fine_error = mean_and_error(gate_width.escape_times(width, 0.04, 2000, D, seed=4))
    limit, error = 2 * fine - coarse, np.hypot(2 * fine_error, coarse_error)
    assert abs(limit - escape_time(width, 3, 4, D)) < 4 * error


def test_filling():
    width = GATE[1] - GATE[0]
    theory = escape_time(width, 3, 4, D)
    t, fractions = gate_width.filling(width, 0.05, 2000, 3 * theory, 30, D, seed=5)
    tau, error = gate_width.fit_tau_with_error(t, fractions, theory)
    assert error < 0.1 * theory
    assert abs(tau - theory) < 4 * error


def test_csv_records_parameters(tmp_path):
    path = tmp_path / "out.csv"
    write_csv(path, {"seed": 1}, {"t": [0, 1], "msd": [0, 0.02]})
    assert path.read_text() == "# seed: 1\nt,msd\n0,0\n1,0.02\n"


def test_video_script(tmp_path):
    output = tmp_path / "short.mp4"
    positions = Brownian_motion.simulate(output, particles=10, steps=3, sigma=0.1, fps=15, seed=1)
    assert output.stat().st_size > 0
    assert positions.shape == (10, 2)
    assert (positions[:, 0] >= X_MIN).all()
