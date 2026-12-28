"""Check the closed device with plain holes against swimmers that don't meet, and its collisions against simple cases."""

import numpy as np
import pytest

from cases.crowded_swimmers import RADIUS
from cases.sorting_chain import CORNER, DEPTH
from cases.sorting_crowd import ALL, NONE
from cases.sorting_holes import APART, device, meeting_pairs, mirror_apart, own_boxes, purity, result
from cases.sorting_leaks import leaky_rows, own_side
from cases.sorting_swimmers import GUIDED
from simulation import Y_MAX

D = 0.005
WIDTH = 0.4


def test_pairs_are_those_in_the_same_box_or_seen_through_a_hole():
    rng = np.random.default_rng(1)
    number, centre = 1200, 1.0
    box = rng.integers(-1, 2, size=number)
    unit = rng.integers(2, size=number)
    positions = rng.uniform((0, -Y_MAX), (0.5, Y_MAX), size=(number, 2)) * np.column_stack((np.where(box, -1, 1), np.ones(number)))
    i, j = np.triu_indices(number, 1)
    near = (np.hypot(*(positions[i] - positions[j]).T) < 2 * RADIUS) & (unit[i] == unit[j])
    # Height at which the line between two swimmers crosses the wall
    with np.errstate(divide="ignore", invalid="ignore"):
        height = positions[i, 1] - positions[i, 0] * (positions[j, 1] - positions[i, 1]) / (positions[j, 0] - positions[i, 0])
    hole = np.where(box[i] == 0, box[j], box[i]) * centre
    across = (box[i] != box[j]) & ((box[i] == 0) | (box[j] == 0)) & (np.abs(height - hole) < WIDTH / 2)
    for width, wanted in ((WIDTH, near & ((box[i] == box[j]) | across)), (0.0, near & (box[i] == box[j]))):
        found = [tuple(sorted(pair)) for pair in zip(*meeting_pairs(positions, box, unit, RADIUS, centre, width))]
        assert len(found) == len(set(found))
        assert {(a, b) for a, b in found if np.hypot(*(positions[a] - positions[b])) < 2 * RADIUS} == set(zip(i[wanted], j[wanted]))
    assert (near & across).sum() > 5


def test_overlapping_disks_end_as_far_apart_as_they_overlapped():
    positions = np.array([(0.0, 0.0), (1.5 * RADIUS, 0.0), (9 * RADIUS, 0.0)])
    moved = mirror_apart(positions, (np.array([0, 1]), np.array([1, 2])), RADIUS)
    assert moved[1, 0] - moved[0, 0] == pytest.approx(2.5 * RADIUS)
    assert moved[:2].mean(axis=0) == pytest.approx(positions[:2].mean(axis=0))
    assert moved[2] == pytest.approx(positions[2])


@pytest.mark.parametrize("rule, centre, circle", [("Push", 1.0, 2.5), (GUIDED, CORNER, 1.0)])
def test_swimmers_that_do_not_meet_agree_with_the_leaky_doors_study(rule, centre, circle):
    # There all swimmers start in the middle and here they are spread over the boxes, so wait until that is forgotten.
    # The guided rule takes too long for that, so there only the share in the middle is compared.
    boxes, turn, _ = device(rule, centre, circle, 0.1, NONE, WIDTH, 0, 25.0, 200.0, 0.05, 2000, D, seed=2, radius=0.0)
    ours = [part[-1] for part in purity(own_boxes(rule, boxes, turn))]
    ends = leaky_rows(rule, centre, circle, 1.0, 2, 25.0, 0.05, 2000, D, seed=3, closed=200.0)[-1]
    theirs = np.mean(ends == own_side(rule)), np.mean(ends == -own_side(rule))
    pairs = [(1 - ours[0] - ours[1], 1 - sum(theirs))]
    if rule == "Push":
        pairs += list(zip(ours, theirs))
    for a, b in pairs:
        mean = (a + b) / 2
        assert a == pytest.approx(b, abs=4 * np.sqrt(2 * mean * (1 - mean) / 2000))


@pytest.mark.parametrize("meet", [ALL, APART])
def test_a_crowd_stays_inside_and_hardly_overlaps(meet):
    boxes, turn, positions = device("Push", 1.0, 2.5, 0.4, meet, WIDTH, 0, 25.0, 25.0, 0.0175, 400, D, seed=4)
    box = boxes[-1]
    # Those that are stopped at the edge of a hole can be exactly in the opening, at x = 0.
    assert np.all(np.where(box, -1, 1) * positions[:, 0] >= 0)
    assert np.abs(positions[:, 0]).max() < DEPTH and np.abs(positions[:, 1]).max() < Y_MAX
    i, j = meeting_pairs(positions, box, np.zeros(len(box), dtype=int), RADIUS, 1.0, 0.0)
    overlap = 1 - np.hypot(*(positions[i] - positions[j]).T) / (2 * RADIUS)
    assert np.mean(overlap > 0.05) < 0.05
    assert turn.sum() == 0


def test_sorted_and_mixed_starts():
    runs = [device("Push", 1.0, 2.5, 0.1, NONE, WIDTH, start, 25.0, 25.0, 0.05, 1200, D, seed=5) for start in (0, -own_side("Push"))]
    mixed, ordered = (purity(own_boxes("Push", boxes, turn))[2][0] for boxes, turn, _ in runs)
    assert ordered > 0.95 > 0.9 > mixed


def test_a_crowd_still_sorts_but_less_well():
    alone, crowd = (purity(own_boxes("Push", *device("Push", 1.0, 2.5, 0.4, meet, WIDTH, 0, 25.0, 125.0, 0.035, 460, D, seed=6)[:2]))[2][-2:].mean() for meet in (NONE, ALL))
    assert alone > 0.96  # about 0.99
    assert 0.6 < crowd < 0.93  # about 0.8


def test_result_averages_the_ends_of_both_runs():
    own = np.array([[1, -1, -1, 0]] * 3 + [[1, 1, -1, 0]] * 2)
    right, wrong, pure, error, first, second = result([own, own[:, [0, 0, 0, 3]]])
    assert (right, wrong) == pytest.approx((0.625, 0.125))
    assert (first, second) == pytest.approx((2 / 3, 1))
    assert (pure, error) == pytest.approx((5 / 6, np.sqrt(5 / 36 / 6)))
