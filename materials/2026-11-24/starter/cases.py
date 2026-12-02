"""Handwritten fixtures; no model calls or measured model success rate."""
from copy import deepcopy

TASK = {"expected_call_id": "catalog-1", "per_article_max": 12, "unread_only": True, "budget": 20}
OBSERVATION = {"call_id": "catalog-1", "status": "ok", "items": [
    {"id": 1, "title": "模块阅读", "minutes": 8, "is_read": False},
    {"id": 2, "title": "SQL入门", "minutes": 15, "is_read": True},
    {"id": 3, "title": "工具调用", "minutes": 12, "is_read": False},
    {"id": 4, "title": "界面草图", "minutes": 8, "is_read": True},
]}


def get_case(name):
    task = deepcopy(TASK)
    observation = deepcopy(OBSERVATION)
    answer = {"selected_ids": [1, 3], "total_minutes": 20}
    if name == "wrong_total":
        answer["total_minutes"] = 999
    elif name == "unknown_id":
        answer = {"selected_ids": [99], "total_minutes": 8}
    elif name == "already_read":
        answer = {"selected_ids": [4], "total_minutes": 8}
    elif name == "too_long":
        observation["items"].append({"id": 5, "minutes": 13, "is_read": False})
        answer = {"selected_ids": [5], "total_minutes": 13}
    elif name == "over_budget":
        task["budget"] = 19
    elif name == "tool_failed":
        observation["status"] = "error"
    elif name == "old_call":
        observation["call_id"] = "catalog-old"
    elif name == "duplicate":
        answer = {"selected_ids": [1, 1], "total_minutes": 16}
    elif name != "success":
        raise ValueError("未知场景")
    return task, observation, answer


CASE_NAMES = ("success", "wrong_total", "unknown_id", "already_read", "too_long",
              "over_budget", "tool_failed", "old_call", "duplicate")
