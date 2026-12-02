"""Acceptance checks for the title-length exercise; the starter fails one check."""

import unittest

from repository import MemoryTaskRepository
from service import TaskService


class TitleRuleChecks(unittest.TestCase):
    def setUp(self):
        self.repository = MemoryTaskRepository()
        self.service = TaskService(self.repository)

    def test_normal_title_is_trimmed(self):
        task = self.service.create("  读懂模块  ")
        self.assertEqual(task, {"id": 1, "title": "读懂模块"})

    def test_empty_title_is_rejected_without_storing(self):
        with self.assertRaises(ValueError):
            self.service.create("   ")
        self.assertEqual(self.service.list_tasks(), [])
        self.assertEqual(self.service.create("有效标题")["id"], 1)

    def test_trimmed_length_of_40_is_allowed(self):
        task = self.service.create("  " + "a" * 40 + "  ")
        self.assertEqual(task["title"], "a" * 40)

    def test_length_of_41_is_rejected_without_storing(self):
        with self.assertRaises(ValueError):
            self.service.create("a" * 41)
        self.assertEqual(self.service.list_tasks(), [])
        self.assertEqual(self.service.create("有效标题")["id"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
