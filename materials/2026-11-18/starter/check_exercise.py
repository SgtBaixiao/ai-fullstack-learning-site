"""Exercise the real service and SQLite path with disposable in-memory data."""
import sqlite3
import unittest
from app import seed
from repository import ReadingRepository
from service import ReadingService


class ReviewChecks(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:", isolation_level="DEFERRED")
        self.repository = ReadingRepository(self.connection)
        seed(self.repository)
        self.service = ReadingService(self.repository)

    def tearDown(self):
        self.connection.close()

    def ids(self, rows):
        return [row["id"] for row in rows]

    def test_equal_budget_is_included(self):
        self.assertEqual(self.ids(self.service.select(30)), [1, 2, 3])

    def test_above_budget_is_excluded(self):
        self.assertNotIn(4, self.ids(self.service.select(30)))

    def test_smaller_budget_selection(self):
        self.assertEqual(self.ids(self.service.select(10)), [2])

    def test_zero_and_larger_budget(self):
        self.assertEqual(self.service.select(0), [])
        self.assertEqual(self.ids(self.service.select(60)), [1, 2, 3, 4])

    def test_invalid_budget_is_rejected(self):
        for value in (-1, 61, True, 30.0, "30", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.service.select(value)

    def test_unread_only_changes_selection(self):
        # A larger budget isolates this requirement from the equality defect.
        self.assertEqual(self.ids(self.service.select(60, True)), [1, 3, 4])

    def test_repository_filters_unread(self):
        self.assertEqual(self.ids(self.repository.list_readings(True)), [1, 3, 4])
        self.assertEqual(self.ids(self.repository.list_readings(False)), [1, 2, 3, 4])

    def test_invalid_unread_flag_is_rejected(self):
        for value in (0, 1, "false", None, []):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.service.select(60, value)

    def test_reads_keep_rows_and_order(self):
        before = self.repository.list_readings()
        self.service.select(60, True)
        self.assertEqual(self.repository.list_readings(), before)
        self.assertEqual(self.ids(self.repository.list_readings()), [1, 2, 3, 4])

    def test_empty_catalog(self):
        self.connection.execute("DELETE FROM readings")
        self.assertEqual(self.service.select(60), [])
        self.assertEqual(self.service.select(60, True), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
