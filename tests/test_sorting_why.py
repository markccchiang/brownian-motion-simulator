"""Check the slide along a wall against its formula, and the rates of leaving each box against switches counted directly."""

import numpy as np
import pytest

from analysis import wall_slide
from cases.sorting_chain import CORNER
from cases.sorting_crowd import NONE
from cases.sorting_leaks import switching
from cases.sorting_swimmers import GUIDED
from cases.sorting_why import Tracker, distances, follow, rates
from simulation import swim

D = 0.005
SPEED = 0.08


@pytest.mark.parametrize("circle, run_length, landing", [(1.0, 25.0, 0.0), (2.5, 25.0, 0.0), (2.5, 25.0, -0.7), (4.0, 10.0, 0.5)])
def test_slide_along_a_wall(circle, run_length, landing):
    rng = np.random.default_rng(1)
    dt = 0.002 * circle / SPEED
    # The wall is below. A counterclockwise swimmer then slides to the right, until it heads along the wall.
    heading, slid = np.full(4000, landing - np.pi / 2), np.zeros(4000)
    slides = heading < 0
    while slides.any():
        move, heading = swim(heading, SPEED, SPEED / run_length, dt, rng, SPEED / circle)
        slid += move[:, 0] * slides
        slides &= heading < 0
    error = slid.std(ddof=1) / np.sqrt(len(slid))
    # In finite steps, swimmers notice up to this much too late that they head away.
    assert slid.mean() == pytest.approx(wall_slide(circle, run_length, landing), abs=4 * error + 0.03 * circle)


def test_slide_without_random_turning_is_the_radius():
    assert wall_slide(2.5) == pytest.approx(2.5)
    assert wall_slide(2.5, landing=np.pi / 2) == pytest.approx(0, abs=1e-12)
    assert distances(1.0) == pytest.approx((0.8, 2.8))


def test_tracker_ignores_swimmers_that_only_wander_in_the_hole():
    track = Tracker(1.0, 1, 0)
    turn = np.array([1])
    # It starts in its own box, wanders through the hole and back, then leaves, and ends up in the other box.
    for x, y, box in ((-2, 1, 1), (0.1, 1, 0), (-0.1, 1, 1), (0.1, 1, 0), (1, 1, 0), (0.2, -1, 0), (-0.1, -1, -1), (-1, -1, -1)):
        track(np.array([(x, y)], dtype=float), np.array([box]), turn)
    assert track.leaves.tolist() == [1, 0]
    assert track.changes.tolist() == [1, 0] and track.returns.tolist() == [0, 0]
    assert track.time.tolist() == [5, 0]  # a step counts for the box before it


def test_rates_and_the_purity_that_follows():
    leave, _, change, _, pure, error = rates(np.array([(1000.0, 500.0), (100.0, 200.0), (90.0, 40.0), (10.0, 160.0)]), 0.5)
    assert leave == pytest.approx((0.2, 0.8))
    assert change == pytest.approx((0.1, 0.8))
    assert pure == pytest.approx(0.64 / 0.66)
    assert 0 < error < 0.02


def settings(particles, seed):
    return 0.1, NONE, 0, 25.0, 300.0, 0.05, particles, D, seed


def test_purity_from_the_rates_agrees_with_the_swimmers_in_the_boxes():
    own, counts = follow("Push", "Push", 1.0, 1.0, *settings(1500, 3))
    pure, error = rates(counts, SPEED * 0.25)[4:]
    last = own[-4:]
    right, wrong = np.sum(last == 1), np.sum(last == -1)
    found = right / (right + wrong)
    # The looks are 25 apart, which is about as long as the purity is remembered, so the four of them hardly add anything.
    assert found == pytest.approx(pure, abs=4 * np.hypot(error, np.sqrt(pure * (1 - pure) / 1000)))
    away, back = switching(own, 1, 25.0)
    assert back / (away + back) == pytest.approx(pure, abs=0.04)


def test_swimmers_leave_the_wrong_box_sooner_if_they_slide_as_far_as_the_hole():
    near, far = (rates(follow("Push", "Push", 1.0, circle, *settings(1200, 4))[1], SPEED * 0.25)[0] for circle in (2.5, 0.25))
    assert near[1] > 3 * near[0]  # about 6
    assert 0.6 < far[1] / far[0] < 1.7  # about 1


def test_collecting_boxes_that_turn_swimmers_away_help_the_guided_rule():
    guided, turned = (rates(follow(GUIDED, outer, CORNER, 1.0, *settings(1200, 5))[1], SPEED * 0.25) for outer in (GUIDED, "Bounce"))
    assert guided[0][0] > 2 * guided[0][1]  # they leave their own box about 5 times sooner
    assert turned[0][0] == pytest.approx(turned[0][1], rel=0.4)
    assert turned[4] > 0.85  # about 0.93
