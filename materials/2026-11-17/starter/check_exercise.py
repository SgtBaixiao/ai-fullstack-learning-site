"""Acceptance checks: no network, filesystem state or installed packages."""
from copy import deepcopy
import unittest
from harness import run
from model import FixedModel, call, final, make_model
from tools import ToolDispatcher


def results(outcome):
    return [event["result"] for event in outcome["trace"] if event["kind"] == "tool_result"]


class ExerciseChecks(unittest.TestCase):
    def test_success_uses_observed_data(self):
        model = make_model("success")
        outcome = run("查询课程", model, ToolDispatcher(), 3)
        self.assertEqual(outcome["status"], "done")
        self.assertEqual(outcome["answer"], "这些材料共需 20 分钟。")
        self.assertEqual(model.inputs[1][-1]["call_id"], "r1")
        self.assertEqual(model.inputs[2][-1]["content"]["data"]["minutes"], 20)

    def test_model_receives_isolated_history(self):
        class EditingModel:
            def next_reply(self, messages):
                messages[0]["content"] = "changed"
                return '{"type":"final","text":"结束"}'
        outcome = run("原任务", EditingModel(), ToolDispatcher())
        self.assertEqual(outcome["messages"][0]["content"], "原任务")

    def test_unknown_tool_is_not_executed(self):
        outcome = run("任务", make_model("unknown"), ToolDispatcher())
        self.assertEqual(results(outcome)[0]["error"]["code"], "unknown_tool")

    def test_error_is_in_next_context_and_recovery_is_visible(self):
        model = make_model("recover")
        outcome = run("任务", model, ToolDispatcher())
        self.assertEqual(results(outcome)[0]["error"]["code"], "not_found")
        self.assertTrue(results(outcome)[1]["ok"])
        self.assertEqual(model.inputs[1][-1]["content"]["error"]["code"], "not_found")

    def test_step_limit_counts_final_replies(self):
        model = make_model("loop")
        outcome = run("任务", model, ToolDispatcher(), 3)
        self.assertEqual(outcome["status"], "limit")
        self.assertEqual(len(model.inputs), 3)
        self.assertEqual(len(results(outcome)), 3)
        self.assertIsNone(outcome["answer"])
        limited = run("任务", make_model("success"), ToolDispatcher(), 2)
        self.assertEqual(limited["status"], "limit")
        self.assertEqual(run("任务", make_model("success"), ToolDispatcher(), 3)["status"], "done")
        for invalid in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                run("任务", make_model("success"), ToolDispatcher(), invalid)

    def test_duplicate_call_id_stops_before_second_execution(self):
        outcome = run("任务", make_model("duplicate"), ToolDispatcher())
        self.assertEqual(outcome["status"], "protocol_error")
        self.assertEqual(len(results(outcome)), 1)

    def test_malformed_reply_stops_without_tool_execution(self):
        outcome = run("任务", make_model("malformed"), ToolDispatcher())
        self.assertEqual(outcome["status"], "protocol_error")
        self.assertEqual(results(outcome), [])

    def test_valid_bounds_and_inputs_are_preserved(self):
        args = {"minutes": [0, 240]}
        original = deepcopy(args)
        value = ToolDispatcher().execute("sum_minutes", args)
        self.assertEqual(value, {"ok": True, "data": {"minutes": 240}})
        self.assertEqual(args, original)
        for args in ({}, {"minutes": [1], "extra": 2}):
            self.assertEqual(ToolDispatcher().execute("sum_minutes", args)["error"]["code"], "invalid_arguments")

    def invalid(self, values):
        model = FixedModel([call("v1", "sum_minutes", {"minutes": values}), final("检查结果")])
        observation = results(run("校验", model, ToolDispatcher()))[0]
        self.assertFalse(observation["ok"], observation)
        self.assertEqual(observation["error"]["code"], "invalid_arguments")

    def test_boolean_is_rejected(self):
        for values in ([True], [False, 12]):
            with self.subTest(values=values):
                self.invalid(values)

    def test_non_integer_types_are_rejected_before_arithmetic(self):
        for value in (12.0, "12", None, [12]):
            with self.subTest(value=value):
                self.invalid([value])

    def test_each_value_is_in_range(self):
        for values in ([-1], [241], [12, 8, -1]):
            with self.subTest(values=values):
                self.invalid(values)

    def test_list_size_is_bounded(self):
        for values in ([], [1] * 6):
            with self.subTest(values=values):
                self.invalid(values)
        self.assertTrue(ToolDispatcher().execute("sum_minutes", {"minutes": [1] * 5})["ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
