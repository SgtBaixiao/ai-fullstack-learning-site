"""Exercise checks; initial state: four passes and four expected errors."""
import unittest
from metrics import mean_absolute_error, mean_squared_error


class MetricChecks(unittest.TestCase):
    def test_absolute_error_reference(self):
        self.assertAlmostEqual(mean_absolute_error([5, 8, 13], [4, 9, 11]), 4 / 3)

    def test_squared_error_known_values(self):
        self.assertAlmostEqual(mean_squared_error([5, 8, 13], [4, 9, 11]), 2.0)
        self.assertAlmostEqual(mean_squared_error([5, 8, 13], [5, 8, 21]), 64 / 3)

    def test_perfect_prediction(self):
        self.assertEqual(mean_squared_error((4, 6), (4, 6)), 0.0)

    def test_opposite_errors_do_not_cancel(self):
        self.assertEqual(mean_squared_error([5, 5], [3, 7]), 4.0)

    def test_input_lists_are_preserved(self):
        truth, predicted = [3.5, -1], [2.5, 1]
        old_truth, old_predicted = truth[:], predicted[:]
        self.assertAlmostEqual(mean_squared_error(truth, predicted), 2.5)
        self.assertEqual(truth, old_truth)
        self.assertEqual(predicted, old_predicted)

    def test_empty_inputs_rejected(self):
        for fn in (mean_absolute_error, mean_squared_error):
            with self.subTest(function=fn.__name__):
                with self.assertRaises(ValueError):
                    fn([], [])

    def test_different_lengths_rejected(self):
        for fn in (mean_absolute_error, mean_squared_error):
            with self.subTest(function=fn.__name__):
                with self.assertRaises(ValueError):
                    fn([5, 8], [5])

    def test_invalid_numbers_rejected(self):
        for fn in (mean_absolute_error, mean_squared_error):
            for value in (float("nan"), float("inf"), True, "8"):
                with self.subTest(function=fn.__name__, value=repr(value)):
                    with self.assertRaises(ValueError):
                        fn([5], [value])


if __name__ == "__main__":
    unittest.main(verbosity=2)
