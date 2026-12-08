"""Run a conditional-update exercise on a temporary in-memory database."""
from argparse import ArgumentParser
from contextlib import closing
import sqlite3


def seed(connection):
    connection.execute('CREATE TABLE readings (id INTEGER PRIMARY KEY, '
                       'is_read INTEGER NOT NULL CHECK (is_read IN (0, 1)))')
    connection.executemany('INSERT INTO readings VALUES (?, ?)', [(11, 0), (21, 1), (31, 0)])
    connection.commit()


def snapshot(connection):
    return connection.execute('SELECT id, is_read FROM readings ORDER BY id').fetchall()


def mark_read(connection, article_id):
    # Exercise: represent a transition from unread to read.
    with connection:
        cursor = connection.execute('UPDATE readings SET is_read = 1 WHERE id = ?', (article_id,))
    return cursor.rowcount


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('ids', type=int, nargs='+')
    args = parser.parse_args()
    with closing(sqlite3.connect(':memory:')) as connection:
        seed(connection)
        print(f'before {snapshot(connection)}')
        for article_id in args.ids:
            count = mark_read(connection, article_id)
            print(f'id={article_id} changed={count} rows={snapshot(connection)}')


if __name__ == '__main__':
    main()
