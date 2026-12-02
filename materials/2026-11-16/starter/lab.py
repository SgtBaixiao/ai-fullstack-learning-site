"""Optional experiments: memory lifetime, transaction rollback and a small JOIN."""

import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

from app import DEFAULT_DB
from repository import SqliteReadingRepository


def memory_demo():
    with closing(SqliteReadingRepository(":memory:")) as first:
        first.initialize()
        first.add("只在这个连接中存在")
        print("第一个内存连接的记录数：", len(first.list_all()))
    with closing(SqliteReadingRepository(":memory:")) as second:
        second.initialize()
        print("新内存连接的记录数：", len(second.list_all()))


def rollback_demo(repository):
    before = repository.list_all()
    try:
        with repository.connection:
            repository.connection.execute(
                "INSERT INTO readings (title) VALUES (?)", ("回滚实验的临时记录",)
            )
            print("事务内部记录数：", len(repository.list_all()))
            raise RuntimeError("模拟保存过程出错")
    except RuntimeError as error:
        print("已捕获模拟错误：", error)
    after = repository.list_all()
    print("事务前记录数：", len(before))
    print("回滚后记录数：", len(after))
    print("原有记录保持不变：", before == after)


def join_demo(repository, reading_id):
    # Foreign-key enforcement is enabled per connection, before a transaction.
    repository.connection.execute("PRAGMA foreign_keys = ON")
    with repository.connection:
        repository.connection.execute("""
            CREATE TABLE IF NOT EXISTS reading_notes (
                reading_id INTEGER PRIMARY KEY REFERENCES readings(id),
                note TEXT NOT NULL
            )
        """)
        repository.connection.execute(
            "INSERT OR IGNORE INTO reading_notes (reading_id, note) VALUES (?, ?)",
            (reading_id, "这是一条教学用的虚构笔记"),
        )
    rows = repository.connection.execute("""
        SELECT r.id, r.title, n.note
        FROM readings AS r
        LEFT JOIN reading_notes AS n ON n.reading_id = r.id
        ORDER BY r.id
    """).fetchall()
    for row in rows:
        print("{} | {} | {}".format(row["id"], row["title"], row["note"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=DEFAULT_DB)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("memory")
    commands.add_parser("rollback")
    join = commands.add_parser("join")
    join.add_argument("reading_id", type=int)
    args = parser.parse_args()
    if args.command == "memory":
        memory_demo()
        return 0
    print("数据库：", str(Path(args.db).resolve()))
    try:
        with closing(SqliteReadingRepository(args.db)) as repository:
            repository.initialize()
            if args.command == "rollback":
                rollback_demo(repository)
            else:
                if args.reading_id <= 0:
                    raise ValueError("编号需要是正整数")
                join_demo(repository, args.reading_id)
    except (ValueError, sqlite3.Error) as error:
        print("实验失败：", error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
