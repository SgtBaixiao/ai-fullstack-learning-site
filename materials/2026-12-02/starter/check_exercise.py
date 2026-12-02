from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from catalog import CATALOG
from planner import build_plan


class PlanChecks(unittest.TestCase):
    def run_app(self, *arguments):
        return subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("app.py")), *arguments],
                              capture_output=True, text=True, timeout=5)

    def test_omitting_cap_keeps_all_eligible_rows(self):
        self.assertEqual(build_plan(CATALOG, 12), {"ids": [11, 31, 41], "shown_count": 3,
                                                  "eligible_count": 3, "total_minutes": 24})

    def test_capping_after_filter_preserves_order_and_summary(self):
        self.assertEqual(build_plan(CATALOG, 12, 2), {"ids": [11, 31], "shown_count": 2,
                                                     "eligible_count": 3, "total_minutes": 20})

    def test_cap_larger_than_eligible_count_does_not_pad(self):
        self.assertEqual(build_plan(CATALOG, 12, 9), build_plan(CATALOG, 12))

    def test_no_matches_keeps_zero_summary(self):
        self.assertEqual(build_plan(CATALOG, 1, 2), {"ids": [], "shown_count": 0,
                                                    "eligible_count": 0, "total_minutes": 0})

    def test_new_input_and_cap_one(self):
        catalog = [{"id": 80, "minutes": 15, "is_read": False},
                   {"id": 70, "minutes": 8, "is_read": False},
                   {"id": 60, "minutes": 3, "is_read": False}]
        before = deepcopy(catalog)
        self.assertEqual(build_plan(catalog, 8, 1), {"ids": [70], "shown_count": 1,
                                                   "eligible_count": 2, "total_minutes": 8})
        self.assertEqual(catalog, before)

    def test_cli_sends_max_items_to_selection(self):
        process = self.run_app("--max-minutes", "12", "--max-items", "1")
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(json.loads(process.stdout), {"ids": [11], "shown_count": 1,
                                                     "eligible_count": 3, "total_minutes": 8})

    def test_cli_rejects_nonpositive_cap(self):
        process = self.run_app("--max-items", "0")
        self.assertEqual(process.returncode, 2)
        self.assertEqual(process.stdout, "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
