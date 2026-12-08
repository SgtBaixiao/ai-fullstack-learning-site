"""Read a fixture and reconstruct the events for one run."""
from argparse import ArgumentParser
import json
from pathlib import Path


def events_for_run(events, run_id):
    # Exercise: the stream contains events from several runs.
    return list(events)


def summarize(events, run_id):
    rows = sorted(events_for_run(events, run_id), key=lambda row: row['seq'])
    finishes = [row for row in rows if row['kind'] == 'run_finished']
    return {
        'run_id': run_id,
        'seqs': [row['seq'] for row in rows],
        'attempts': sum(row['kind'] == 'tool_started' for row in rows),
        'terminal': finishes[0]['status'] if len(finishes) == 1 else 'unknown',
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('run_id')
    parser.add_argument('--events', type=Path, default=Path('events.json'))
    args = parser.parse_args()
    print(json.dumps(summarize(json.loads(args.events.read_text(encoding='utf-8')), args.run_id)))


if __name__ == '__main__':
    main()
