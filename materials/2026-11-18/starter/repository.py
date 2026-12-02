"""SQLite catalog; unread filtering is a learner change."""


class ReadingRepository:
    def __init__(self, connection):
        self.connection = connection
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                minutes INTEGER NOT NULL CHECK (minutes BETWEEN 0 AND 240),
                is_read INTEGER NOT NULL CHECK (is_read IN (0, 1))
            )
        """)

    def add(self, title, minutes, is_read=False):
        with self.connection:
            self.connection.execute(
                "INSERT INTO readings(title, minutes, is_read) VALUES (?, ?, ?)",
                (title, minutes, int(is_read)),
            )

    def list_readings(self, unread_only=False):
        # Exercise: implement unread filtering without changing the stored rows.
        rows = self.connection.execute(
            "SELECT id, title, minutes, is_read FROM readings ORDER BY id"
        ).fetchall()
        return [dict(id=row[0], title=row[1], minutes=row[2], is_read=bool(row[3]))
                for row in rows]
