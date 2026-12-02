import unittest

from app import scripted_lookup
from retry import run_lookup


class RetryChecks(unittest.TestCase):
    def test_success_stops_and_leaves_tail(self):
        lookup = scripted_lookup(["timeout", "ok", "denied"])
        self.assertEqual(run_lookup(lookup, 3), ("success", [(1, "timeout", "retry"), (2, "ok", "return")]))
        self.assertEqual(lookup(), "denied")

    def test_denial_stops_and_leaves_tail(self):
        lookup = scripted_lookup(["busy", "denied", "ok"])
        self.assertEqual(run_lookup(lookup, 3), ("non_retryable", [(1, "busy", "retry"), (2, "denied", "stop")]))
        self.assertEqual(lookup(), "ok")

    def test_exhaustion_marks_stop_and_leaves_tail(self):
        lookup = scripted_lookup(["timeout", "busy", "ok"])
        reason, trace = run_lookup(lookup, 2)
        self.assertEqual(lookup(), "ok")
        self.assertEqual((reason, trace), ("budget_exhausted", [(1, "timeout", "retry"), (2, "busy", "stop")]))

    def test_single_attempt_does_not_imply_a_retry(self):
        lookup = scripted_lookup(["busy", "ok"])
        self.assertEqual(run_lookup(lookup, 1), ("budget_exhausted", [(1, "busy", "stop")]))
        self.assertEqual(lookup(), "ok")

    def test_success_on_last_attempt_is_success(self):
        self.assertEqual(run_lookup(scripted_lookup(["timeout", "ok"]), 2)[0], "success")

    def test_unknown_outcome_does_not_retry(self):
        lookup = scripted_lookup(["invalid_payload", "ok"])
        self.assertEqual(run_lookup(lookup, 3), ("non_retryable", [(1, "invalid_payload", "stop")]))
        self.assertEqual(lookup(), "ok")


if __name__ == "__main__":
    unittest.main(verbosity=2)
