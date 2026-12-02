"""Each run creates a fresh in-memory teaching database."""
import argparse
from contextlib import closing
import json
import sqlite3

from repository import initialize
from service import find_readings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-minutes", type=int, default=15)
    parser.add_argument("--unread-only", action="store_true")
    parser.add_argument("--trace-sql", action="store_true")
    args = parser.parse_args()
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.row_factory = sqlite3.Row
        initialize(connection)
        if args.trace_sql:
            connection.set_trace_callback(lambda sql: print("SQL:", sql.strip()))
        try:
            items = find_readings(connection, args.max_minutes, args.unread_only)
        except ValueError as error:
            parser.error(str(error))
        print(json.dumps({"max_minutes": args.max_minutes, "unread_only": args.unread_only,
                          "items": items, "count": len(items)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
