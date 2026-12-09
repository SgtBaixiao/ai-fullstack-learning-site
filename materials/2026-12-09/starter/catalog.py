import argparse
import json
from pathlib import Path


def select_readings(rows, max_minutes):
    return [row for row in rows if not row['is_read'] and row['minutes'] < max_minutes]


def build_result(rows, max_minutes, limit):
    matches = select_readings(rows, max_minutes)
    shown = matches[:limit]
    return {'match_count': len(matches), 'shown_ids': [row['id'] for row in shown]}


def positive_int(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError('expected a positive integer')
    return number


def main():
    parser = argparse.ArgumentParser(description='List unread readings under a time limit.')
    parser.add_argument('--data', type=Path, default=Path('sample.json'))
    parser.add_argument('--max-minutes', type=positive_int, default=15)
    parser.add_argument('--limit', type=positive_int, default=1)
    args = parser.parse_args()
    rows = json.loads(args.data.read_text(encoding='utf-8'))
    print(json.dumps(build_result(rows, args.max_minutes, args.limit)))


if __name__ == '__main__':
    main()
