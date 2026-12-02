"""Independent review fixture: a fresh in-memory database for every run."""
import argparse
from contextlib import closing
import json
import sqlite3
from repository import ReadingRepository
from service import ReadingService

SEED = (("模块阅读", 12, False), ("SQL 复习", 8, True),
        ("调试练习", 30, False), ("长文阅读", 31, False))


def seed(repository):
    for title, minutes, is_read in SEED:
        repository.add(title, minutes, is_read)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=int, default=30,
                        help="每篇耗时上限，不是总学习时长")
    parser.add_argument("--unread-only", action="store_true")
    args = parser.parse_args()
    with closing(sqlite3.connect(":memory:", isolation_level="DEFERRED")) as connection:
        repository = ReadingRepository(connection)
        seed(repository)
        service = ReadingService(repository)
        try:
            selected = service.select(args.budget, args.unread_only)
        except ValueError as error:
            parser.error(str(error))
        print(json.dumps({"per_item_budget": args.budget, "unread_only": args.unread_only,
                          "items": selected}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
