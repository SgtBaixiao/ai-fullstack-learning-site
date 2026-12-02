"""Behavioral checks; the initial selection function has expected failures."""
from copy import deepcopy
import unittest

from data import create_candidates, create_data
from model import select_best


class SelectionChecks(unittest.TestCase):
    def test_best_training_candidate(self):
        train, _ = create_data()
        result = select_best(train, create_candidates())
        self.assertEqual((result["w"], result["b"]), (2.0, 2.0))
        self.assertAlmostEqual(result["train_mse"], 0.0)

    def test_single_candidate(self):
        train, _ = create_data()
        result = select_best(train, [(2.0, 0.0)])
        self.assertEqual((result["w"], result["b"]), (2.0, 0.0))
        self.assertAlmostEqual(result["train_mse"], 4.0)

    def test_first_tie_is_preserved(self):
        rows = [{"x": 1.0, "y": 3.0}]
        result = select_best(rows, [(1.0, 1.0), (1.0, 3.0)])
        self.assertEqual((result["w"], result["b"]), (1.0, 1.0))
        self.assertAlmostEqual(result["train_mse"], 1.0)

    def test_later_tie_preserves_first_winner(self):
        result = select_best([{"x": 1.0, "y": 3.0}], [(0.0, 0.0), (1.0, 1.0), (1.0, 3.0)])
        self.assertEqual((result["w"], result["b"]), (1.0, 1.0))
        self.assertAlmostEqual(result["train_mse"], 1.0)

    def test_new_numbers_and_negative_intercept(self):
        rows = [{"x": -2.0, "y": -5.0}, {"x": 1.0, "y": 1.0}]
        result = select_best(rows, [(0.0, 0.0), (2.0, -1.0), (2.0, 0.0)])
        self.assertEqual((result["w"], result["b"]), (2.0, -1.0))
        self.assertAlmostEqual(result["train_mse"], 0.0)

    def test_changed_training_label(self):
        train, _ = create_data()
        train[-1]["y"] = 11.0
        result = select_best(train, create_candidates())
        self.assertEqual((result["w"], result["b"]), (3.0, 0.0))
        self.assertAlmostEqual(result["train_mse"], 5.0 / 3.0)

    def test_inputs_remain_unchanged(self):
        train, _ = create_data()
        candidates = create_candidates()
        before = deepcopy((train, candidates))
        select_best(train, candidates)
        self.assertEqual((train, candidates), before)

    def test_empty_inputs_rejected(self):
        for rows, candidates in [([], [(2.0, 2.0)]), ([{"x": 1.0, "y": 1.0}], [])]:
            with self.assertRaises(ValueError):
                select_best(rows, candidates)


if __name__ == "__main__":
    unittest.main(verbosity=2)
