"""SQLite persistence for a small reading list. One method is a learner exercise."""

import sqlite3


class SqliteReadingRepository:
    def __init__(self, database):
        # Use the Python 3.9-compatible implicit transaction interface.
        self.connection = sqlite3.connect(database, isolation_level="DEFERRED")
        self.connection.row_factory = sqlite3.Row

    def initialize(self):
        with self.connection:
            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS readings (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    is_read INTEGER NOT NULL DEFAULT 0 CHECK (is_read IN (0, 1))
                )
            """)

    def add(self, title):
        with self.connection:
            cursor = self.connection.execute(
                "INSERT INTO readings (title) VALUES (?)", (title,)
            )
            reading_id = cursor.lastrowid
        return reading_id

    def list_all(self):
        cursor = self.connection.execute(
            "SELECT id, title, is_read FROM readings ORDER BY id"
        )
        return [dict(row) for row in cursor.fetchall()]

    def mark_read(self, reading_id):
        """Persist one unread -> read transition.

        Return True only when an existing unread record changes to read.
        Return False for a missing ID or an already-read record.
        Leave all other records unchanged. Commit before returning.
        """
        raise NotImplementedError("请独立实现按编号标记已读，并验证重启后的状态")

    def close(self):
        self.connection.close()
