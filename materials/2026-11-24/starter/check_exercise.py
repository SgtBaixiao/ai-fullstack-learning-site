from copy import deepcopy
import unittest
from cases import get_case
from evaluator import evaluate


class AcceptanceChecks(unittest.TestCase):
    def decision(self, name):
        return evaluate(*get_case(name))

    def test_success_at_both_boundaries(self):
        self.assertEqual(self.decision("success")["code"], "accepted")
        self.assertTrue(self.decision("success")["accepted"])

    def test_tool_failure(self):
        self.assertEqual(self.decision("tool_failed")["code"], "tool_failure")

    def test_call_association(self):
        self.assertEqual(self.decision("old_call")["code"], "invalid_evidence")

    def test_duplicate_selection(self):
        self.assertEqual(self.decision("duplicate")["code"], "invalid_answer")

    def test_bad_structure(self):
        task, obs, answer = get_case("success")
        for ids, total in [([], 0), ([True], 8), ([1], True)]:
            self.assertEqual(evaluate(task, obs, {"selected_ids": ids, "total_minutes": total})["code"], "invalid_answer")
        obs["items"][1]["id"] = 1
        self.assertEqual(evaluate(task, obs, answer)["code"], "invalid_evidence")

    def test_inputs_preserved(self):
        values = get_case("success")
        snapshot = deepcopy(values)
        evaluate(*values)
        self.assertEqual(values, snapshot)

    def test_unknown_id(self):
        self.assertEqual(self.decision("unknown_id")["code"], "ineligible_selection")

    def test_already_read(self):
        self.assertEqual(self.decision("already_read")["code"], "ineligible_selection")

    def test_per_article_limit(self):
        self.assertEqual(self.decision("too_long")["code"], "ineligible_selection")

    def test_total_mismatch(self):
        self.assertEqual(self.decision("wrong_total")["code"], "total_mismatch")

    def test_over_budget(self):
        self.assertEqual(self.decision("over_budget")["code"], "over_budget")

    def test_new_catalog_and_subset(self):
        task, obs, answer = get_case("success")
        task["expected_call_id"] = "new-call"
        obs = {"call_id": "new-call", "status": "ok", "items": [
            {"id": 40, "minutes": 4, "is_read": False},
            {"id": 60, "minutes": 6, "is_read": False}]}
        self.assertTrue(evaluate(task, obs, {"selected_ids": [60], "total_minutes": 6})["accepted"])
        self.assertEqual(evaluate(task, obs, {"selected_ids": [40, 60], "total_minutes": 9})["code"], "total_mismatch")


if __name__ == "__main__":
    unittest.main(verbosity=2)
