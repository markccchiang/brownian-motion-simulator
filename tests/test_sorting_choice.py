"""Check that saved results are read back and picked correctly."""

from pathlib import Path

import numpy as np

from analysis import write_csv
from cases.sorting_choice import load, pick


def test_saved_results_come_back(tmp_path):
    write_csv(tmp_path / "x.csv", {"seed": 1}, {"rule": np.array([0, 3, 3]), "purity": np.array([0.9, 0.5, 0.75])})
    table = load(tmp_path / "x.csv")
    assert list(table) == ["rule", "purity"]
    assert list(pick(table, rule=3)["purity"]) == [0.5, 0.75]
    assert list(pick(table, rule=3, purity=0.5)["purity"]) == [0.5]


def test_corner_holes_beat_the_old_place_for_all_circles():
    saved = load(Path(__file__).parents[1] / "results" / "sorting_why.csv")
    old, corner = (pick(saved, middle_rule=0, collecting_rule=0, hole_height=h) for h in (1.0, 1.8))
    assert np.array_equal(old["circle_radius"], corner["circle_radius"])
    assert np.all(corner["purity"] > old["purity"])
