import sqlite3
import unittest
from reading import mark_read, seed, snapshot


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.connection = self.enter_database()
        seed(self.connection)

    def enter_database(self):
        database = sqlite3.connect(':memory:')
        self.addCleanup(database.close)
        return database

    def test_first_call_touches_only_target(self):
        self.assertEqual(mark_read(self.connection, 11), 1)
        self.assertEqual(snapshot(self.connection), [(11, 1), (21, 1), (31, 0)])

    def test_second_call_has_no_new_transition(self):
        mark_read(self.connection, 11)
        self.assertEqual(mark_read(self.connection, 11), 0)

    def test_initially_read_row_has_no_new_transition(self):
        self.assertEqual(mark_read(self.connection, 21), 0)

    def test_missing_id_leaves_data_unchanged(self):
        before = snapshot(self.connection)
        self.assertEqual(mark_read(self.connection, 99), 0)
        self.assertEqual(snapshot(self.connection), before)


if __name__ == '__main__':
    unittest.main()
