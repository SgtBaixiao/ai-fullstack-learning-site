"""Acceptance checks for the learner's independent metric implementation."""

import unittest

from exercise import mean_absolute_error


class MAEChecks(unittest.TestCase):
    def test_signed_errors_do_not_cancel(self):
        self.assertAlmostEqual(mean_absolute_error([5, 6], [3, 7]), 1.5)

    def test_perfect_prediction(self):
        self.assertEqual(mean_absolute_error([1, 4, 9], [1, 4, 9]), 0)

    def test_fractional_values_and_units(self):
        self.assertAlmostEqual(mean_absolute_error([1.5, 2.5], [1.0, 3.0]), 0.5)

    def test_empty_data_is_rejected(self):
        with self.assertRaises(ValueError):
            mean_absolute_error([], [])

    def test_length_mismatch_is_not_silently_truncated(self):
        for truth, predicted in [([1, 2], [1]), ([1], [1, 2]), ([1], [])]:
            with self.subTest(truth=truth, predicted=predicted):
                with self.assertRaises(ValueError):
                    mean_absolute_error(truth, predicted)

    def test_input_lists_are_unchanged(self):
        truth, predicted = [4, 1], [3, 2]
        mean_absolute_error(truth, predicted)
        self.assertEqual(truth, [4, 1])
        self.assertEqual(predicted, [3, 2])


if __name__ == "__main__":
    unittest.main(verbosity=2)
