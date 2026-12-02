"""Real SQL queries against independent in-memory databases."""
from contextlib import closing
import sqlite3
import unittest

from repository import initialize
from service import find_readings


class SQLChecks(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.connection.row_factory = sqlite3.Row
        self.addCleanup(self.connection.close)
        initialize(self.connection)

    def ids(self, maximum=15, unread=False):
        return [row["id"] for row in find_readings(self.connection, maximum, unread)]

    def test_all_order(self):
        self.assertEqual(self.ids(), [1, 4, 3, 2])

    def test_inclusive_boundary(self):
        self.assertEqual(self.ids(12), [1, 4, 3])

    def test_empty_result(self):
        self.assertEqual(self.ids(1), [])

    def test_invalid_inputs(self):
        for maximum, unread in [(0, False), (61, False), (True, False), (12, "true")]:
            with self.subTest(maximum=maximum, unread=unread):
                with self.assertRaises(ValueError):
                    find_readings(self.connection, maximum, unread)

    def test_query_preserves_database(self):
        before = [tuple(row) for row in self.connection.execute("SELECT * FROM readings ORDER BY id")]
        find_readings(self.connection, 12, True)
        after = [tuple(row) for row in self.connection.execute("SELECT * FROM readings ORDER BY id")]
        self.assertEqual(before, after)

    def test_returned_copy_does_not_write_database(self):
        rows = find_readings(self.connection)
        rows[0]["title"] = "修改结果对象"
        self.assertEqual(find_readings(self.connection)[0]["title"], "模块阅读")

    def test_new_ids_and_tie_order(self):
        with self.connection:
            self.connection.execute("INSERT INTO readings VALUES (?, ?, ?, ?)", (30, "引号'练习", 8, 0))
        self.assertEqual(self.ids(8), [1, 4, 30])

    def test_unread_condition(self):
        self.assertEqual(self.ids(15, True), [1, 3])

    def test_all_read_then_empty(self):
        with self.connection:
            self.connection.execute("UPDATE readings SET is_read = 1")
        self.assertEqual(self.ids(60, True), [])

    def test_condition_uses_current_state(self):
        with self.connection:
            self.connection.execute("UPDATE readings SET is_read = 1 WHERE id = ?", (1,))
        self.assertEqual(self.ids(15, True), [3])


if __name__ == "__main__":
    unittest.main(verbosity=2)
