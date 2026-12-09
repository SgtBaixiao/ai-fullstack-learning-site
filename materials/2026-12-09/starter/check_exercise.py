import json
from pathlib import Path
import unittest

from catalog import build_result


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(Path(__file__).with_name('sample.json').read_text(encoding='utf-8'))

    def test_display_limit_does_not_change_total(self):
        self.assertEqual(build_result(self.rows, 15, 1), {'match_count': 2, 'shown_ids': [41]})

    def test_input_order_is_preserved(self):
        self.assertEqual(build_result(self.rows, 15, 5), {'match_count': 2, 'shown_ids': [41, 31]})

    def test_no_match(self):
        self.assertEqual(build_result(self.rows, 5, 2), {'match_count': 0, 'shown_ids': []})

    def test_read_items_are_ignored_even_when_short(self):
        self.assertEqual(build_result([self.rows[1]], 15, 3), {'match_count': 0, 'shown_ids': []})


if __name__ == '__main__':
    unittest.main()
