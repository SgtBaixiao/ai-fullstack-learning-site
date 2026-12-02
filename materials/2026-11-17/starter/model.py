"""Offline adapters for the same next_reply(messages) interface."""
from copy import deepcopy
import json


def call(call_id, name, arguments):
    return {"type": "tool_call", "call_id": call_id, "name": name, "arguments": arguments}


def final(text):
    return {"type": "final", "text": text}


class FixedModel:
    """A test fixture: records inputs but ignores results when selecting replies."""
    def __init__(self, replies):
        self.replies = deepcopy(replies)
        self.inputs = []

    def next_reply(self, messages):
        self.inputs.append(deepcopy(messages))
        index = len(self.inputs) - 1
        if index >= len(self.replies):
            raise RuntimeError("固定回复已用完")
        value = self.replies[index]
        return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


class ReadingModel:
    """Rule-based demonstration that builds replies from actual tool observations."""
    def __init__(self):
        self.inputs = []

    def next_reply(self, messages):
        self.inputs.append(deepcopy(messages))
        step = len(self.inputs)
        if step == 1:
            reply = call("r1", "lookup_readings", {"keyword": "课程"})
        else:
            observation = messages[-1]["content"]
            if not observation["ok"]:
                reply = final("工具失败，请检查错误记录。")
            elif step == 2:
                values = [row["minutes"] for row in observation["data"]["items"]]
                reply = call("r2", "sum_minutes", {"minutes": values})
            else:
                reply = final("这些材料共需 {} 分钟。".format(observation["data"]["minutes"]))
        return json.dumps(reply, ensure_ascii=False)


def make_model(scenario):
    if scenario == "success":
        return ReadingModel()
    replies = {
        "recover": [call("r1", "lookup_readings", {"keyword": "不存在的主题"}),
                    call("r2", "lookup_readings", {"keyword": "SQL"}), final("SQL 入门课程需要 8 分钟。")],
        "loop": [call("r{}".format(i), "lookup_readings", {"keyword": "SQL"}) for i in range(1, 21)],
        "unknown": [call("r1", "delete_files", {}), final("工具未注册，停止此请求。")],
        "duplicate": [call("r1", "lookup_readings", {"keyword": "SQL"}),
                      call("r1", "lookup_readings", {"keyword": "Python"})],
        "malformed": ['{"type": "tool_call", "name": "lookup_readings"}'],
        "bad-minutes": [call("r1", "sum_minutes", {"minutes": [-1, True]}), final("请检查前一条工具结果。")],
        "wrong-final": [call("r1", "sum_minutes", {"minutes": [12, 8]}), final("共需 999 分钟。")],
    }
    return FixedModel(replies[scenario])
