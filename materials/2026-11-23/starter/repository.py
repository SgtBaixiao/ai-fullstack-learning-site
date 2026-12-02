"""SQLite reading catalog; the unread condition is a learner exercise."""

SEED = (
    (1, "模块阅读", 8, 0),
    (2, "SQL入门", 15, 1),
    (3, "工具调用", 12, 0),
    (4, "界面草图", 8, 1),
    (5, "事务练习", 20, 0),
)


def initialize(connection):
    with connection:
        connection.execute("""
            CREATE TABLE readings (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                minutes INTEGER NOT NULL CHECK(minutes > 0),
                is_read INTEGER NOT NULL CHECK(is_read IN (0, 1))
            )
        """)
        connection.executemany("INSERT INTO readings VALUES (?, ?, ?, ?)", SEED)


def select_readings(connection, max_minutes, unread_only):
    # Exercise: add the unread condition only when unread_only is True.
    # Keep <=, deterministic ordering, parameters, and the original records.
    sql = """
        SELECT id, title, minutes, is_read
        FROM readings
        WHERE minutes <= ?
        ORDER BY minutes ASC, id ASC
    """
    rows = connection.execute(sql, (max_minutes,)).fetchall()
    return [dict(row) for row in rows]
