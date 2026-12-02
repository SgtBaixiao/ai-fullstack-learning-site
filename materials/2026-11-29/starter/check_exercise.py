import unittest

from readings import CATALOG, select_readings


class ReadingChecks(unittest.TestCase):
    def test_default_includes_read_items(self):
        self.assertEqual(select_readings(CATALOG, 15), [11, 21, 31])

    def test_unread_only_preserves_order(self):
        self.assertEqual(select_readings(CATALOG, 15, True), [11, 31])

    def test_exact_limit_is_included(self):
        self.assertEqual(select_readings(CATALOG, 12, True), [11, 31])

    def test_custom_catalog_can_return_empty(self):
        catalog = ({"id": 51, "title": "草图", "minutes": 4, "is_read": True},)
        self.assertEqual(select_readings(catalog, 4, True), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
