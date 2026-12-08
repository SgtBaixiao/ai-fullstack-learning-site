import json
from pathlib import Path
import unittest
from reconstruct import summarize

EVENTS = json.loads(Path(__file__).with_name('events.json').read_text(encoding='utf-8'))


class TraceTests(unittest.TestCase):
    def test_isolates_run_a_and_reorders_input(self):
        self.assertEqual(summarize(list(reversed(EVENTS)), 'run-a'), {
            'run_id': 'run-a', 'seqs': [1, 3, 4, 6, 7, 8], 'attempts': 2, 'terminal': 'success'})

    def test_tool_success_does_not_fill_missing_terminal(self):
        self.assertEqual(summarize(EVENTS, 'run-b'), {
            'run_id': 'run-b', 'seqs': [2, 5], 'attempts': 1, 'terminal': 'unknown'})

    def test_no_matching_rows(self):
        self.assertEqual(summarize(EVENTS, 'run-c'), {
            'run_id': 'run-c', 'seqs': [], 'attempts': 0, 'terminal': 'unknown'})

    def test_only_tool_events_cannot_claim_completion(self):
        events = [row for row in EVENTS if row['kind'] != 'run_finished']
        self.assertEqual(summarize(events, 'run-a')['terminal'], 'unknown')


if __name__ == '__main__':
    unittest.main()
