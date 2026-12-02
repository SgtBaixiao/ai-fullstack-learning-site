"""Deterministic acceptance of one fixed tool observation and structured answer."""


def result(accepted, code, message):
    return {"accepted": accepted, "code": code, "message": message}


def evaluate(task, observation, answer):
    # task comes from trusted application configuration, not the model answer.
    if not isinstance(observation, dict):
        return result(False, "invalid_evidence", "工具观察必须是对象")
    if observation.get("call_id") != task["expected_call_id"]:
        return result(False, "invalid_evidence", "工具结果与本次调用不匹配")
    if observation.get("status") != "ok":
        return result(False, "tool_failure", "本次工具没有成功返回目录")
    catalog = observation.get("items")
    if not isinstance(catalog, list) or not catalog:
        return result(False, "invalid_evidence", "需要非空目录作为证据")
    seen = set()
    for row in catalog:
        if (not isinstance(row, dict) or type(row.get("id")) is not int or row["id"] <= 0
                or row["id"] in seen or type(row.get("minutes")) is not int or row["minutes"] <= 0
                or type(row.get("is_read")) is not bool):
            return result(False, "invalid_evidence", "目录编号、分钟或状态格式错误")
        seen.add(row["id"])
    if not isinstance(answer, dict):
        return result(False, "invalid_answer", "候选答复必须是对象")
    selected_ids = answer.get("selected_ids")
    total = answer.get("total_minutes")
    if (not isinstance(selected_ids, list) or not selected_ids
            or any(type(value) is not int or value <= 0 for value in selected_ids)
            or len(set(selected_ids)) != len(selected_ids) or type(total) is not int or total < 0):
        return result(False, "invalid_answer", "选择编号必须非空且不重复，总分钟必须为非负整数")

    # Exercise: verify selected IDs against the catalog and task rules.
    # Then calculate actual total, compare with the answer and the budget.
    return result(True, "accepted", "结构检查已通过；业务验收留作练习")
