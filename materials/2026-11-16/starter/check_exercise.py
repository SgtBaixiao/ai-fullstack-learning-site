"""Check real files and reopened connections without touching the user's database."""

from pathlib import Path
import tempfile
import unittest

from repository import SqliteReadingRepository
from service import ReadingService


class PersistenceChecks(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="reading-check-")
        self.path = Path(self.temporary.name) / "check.sqlite3"
        self.repository = SqliteReadingRepository(self.path)
        self.repository.initialize()
        self.service = ReadingService(self.repository)

    def tearDown(self):
        self.repository.close()
        self.temporary.cleanup()

    def reopen(self):
        self.repository.close()
        self.repository = SqliteReadingRepository(self.path)
        self.repository.initialize()
        self.service = ReadingService(self.repository)

    def test_add_is_saved_and_title_is_cleaned(self):
        reading_id = self.service.add("  模块阅读  ")
        self.reopen()
        self.assertEqual(self.service.list_all(), [
            {"id": reading_id, "title": "模块阅读", "is_read": 0}
        ])

    def test_quote_is_stored_as_text(self):
        title = "O'Reilly 阅读"
        self.service.add(title)
        self.reopen()
        self.assertEqual(self.service.list_all()[0]["title"], title)

    def test_invalid_title_does_not_add_a_record(self):
        for title in ["   ", "字" * 41]:
            with self.subTest(title=title):
                with self.assertRaises(ValueError):
                    self.service.add(title)
        self.reopen()
        self.assertEqual(self.service.list_all(), [])

    def test_mark_changes_only_the_target_and_survives_reopen(self):
        first = self.service.add("第一篇")
        second = self.service.add("第二篇")
        self.assertIs(self.service.mark_read(first), True)
        self.reopen()
        self.assertEqual([(r["id"], r["is_read"]) for r in self.service.list_all()],
                         [(first, 1), (second, 0)])

    def test_repeated_mark_returns_false(self):
        reading_id = self.service.add("再次阅读")
        self.assertIs(self.service.mark_read(reading_id), True)
        self.assertIs(self.service.mark_read(reading_id), False)
        self.reopen()
        self.assertEqual(self.service.list_all()[0]["is_read"], 1)
        self.assertEqual(len(self.service.list_all()), 1)

    def test_missing_id_returns_false_and_changes_nothing(self):
        self.service.add("保留未读")
        before = self.service.list_all()
        self.assertIs(self.service.mark_read(999), False)
        self.reopen()
        self.assertEqual(self.service.list_all(), before)

    def test_invalid_id_is_rejected_before_storage_call(self):
        self.service.add("保留记录")
        for reading_id in [0, -1, "1", True]:
            with self.subTest(reading_id=reading_id):
                with self.assertRaises(ValueError):
                    self.service.mark_read(reading_id)
        self.reopen()
        self.assertEqual(self.service.list_all()[0]["is_read"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
