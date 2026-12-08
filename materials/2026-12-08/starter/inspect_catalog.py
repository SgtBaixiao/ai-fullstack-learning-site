"""Read a local practice catalog and report how far startup got."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys


def event(message):
    print(message, file=sys.stderr)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, required=True)
    args = parser.parse_args()
    event('stage=args status=ok')
    try:
        data = json.loads(args.data.read_text(encoding='utf-8'))
    except (OSError, UnicodeError, json.JSONDecodeError):
        # Exercise: the same label currently covers distinct failures.
        event('stage=load status=error code=not_found')
        return 1
    if not isinstance(data, dict) or not isinstance(data.get('titles'), list) or not all(
        isinstance(title, str) for title in data['titles']
    ):
        event('stage=load status=error code=invalid_catalog')
        return 1
    event('stage=load status=ok')
    print(f'titles={len(data["titles"])}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
