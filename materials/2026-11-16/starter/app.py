"""Read, add and mark reading records through separate command-line processes."""

import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import sys

from repository import SqliteReadingRepository
from service import ReadingService

DEFAULT_DB = str(Path(__file__).resolve().with_name("learning.sqlite3"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=DEFAULT_DB,
                        help="database file; relative paths use the working directory")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="add one unread article")
    add.add_argument("title")
    commands.add_parser("list", help="list saved articles in ID order")
    mark = commands.add_parser("mark-read", help="independent exercise")
    mark.add_argument("reading_id", type=int)
    args = parser.parse_args()
    location = args.db if args.db == ":memory:" else str(Path(args.db).resolve())
    print("数据库：", location)
    try:
        with closing(SqliteReadingRepository(args.db)) as repository:
            repository.initialize()
            service = ReadingService(repository)
            if args.command == "add":
                reading_id = service.add(args.title)
                print("已保存记录，编号：", reading_id)
            elif args.command == "list":
                rows = service.list_all()
                if not rows:
                    print("还没有阅读记录")
                for row in rows:
                    state = "已读" if row["is_read"] else "未读"
                    print("{} | {} | {}".format(row["id"], state, row["title"]))
            else:
                changed = service.mark_read(args.reading_id)
                print("已标记为已读" if changed else "没有未读记录被修改")
    except (ValueError, sqlite3.Error) as error:
        print("操作失败：", error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
