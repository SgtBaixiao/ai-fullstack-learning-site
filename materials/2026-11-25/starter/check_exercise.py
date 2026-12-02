from copy import deepcopy
import unittest

from catalog import create_catalog
from planner import select_plan


class PlanChecks(unittest.TestCase):
    def ids(self, result):
        return [row["id"] for row in result["items"]]

    def test_empty_catalog(self):
        self.assertEqual(select_plan([], 20), {"items": [], "total_minutes": 0})

    def test_invalid_budget(self):
        for value in (0, 61, True, 20.0, "20"):
            with self.assertRaises(ValueError):
                select_plan(create_catalog(), value)

    def test_invalid_count(self):
        for value in (0, 6, True, 2.0, "2"):
            with self.assertRaises(ValueError):
                select_plan(create_catalog(), 20, value)

    def test_input_and_result_separate(self):
        catalog = create_catalog()
        snapshot = deepcopy(catalog)
        result = select_plan(catalog, 60, 5)
        self.assertEqual(catalog, snapshot)
        result["items"][0]["title"] = "结果中的修改"
        self.assertEqual(catalog, snapshot)

    def test_unread_and_tie_order(self):
        result = select_plan(create_catalog(), 60, 5)
        self.assertEqual(self.ids(result), [11, 31, 41])
        self.assertEqual(result["total_minutes"], 32)

    def test_budget_below_two_articles(self):
        result = select_plan(create_catalog(), 19)
        self.assertEqual(self.ids(result), [11])
        self.assertEqual(result["total_minutes"], 8)

    def test_exact_total_boundary(self):
        result = select_plan(create_catalog(), 20)
        self.assertEqual(self.ids(result), [11, 31])
        self.assertEqual(result["total_minutes"], 20)

    def test_count_cap(self):
        result = select_plan(create_catalog(), 60, 1)
        self.assertEqual(self.ids(result), [11])
        self.assertEqual(result["total_minutes"], 8)

    def test_new_ids_and_shuffled_order(self):
        catalog = [{"id": 90, "title": "乙", "minutes": 6, "is_read": False},
                   {"id": 70, "title": "甲", "minutes": 4, "is_read": False},
                   {"id": 80, "title": "丙", "minutes": 6, "is_read": False}]
        result = select_plan(catalog, 10, 5)
        self.assertEqual(self.ids(result), [70, 80])
        self.assertEqual(result["total_minutes"], 10)

    def test_small_budget_and_changed_state(self):
        catalog = create_catalog()
        self.assertEqual(select_plan(catalog, 1)["items"], [])
        next(row for row in catalog if row["id"] == 11)["is_read"] = True
        result = select_plan(catalog, 20)
        self.assertEqual(self.ids(result), [31])
        self.assertEqual(result["total_minutes"], 12)


if __name__ == "__main__":
    unittest.main(verbosity=2)
