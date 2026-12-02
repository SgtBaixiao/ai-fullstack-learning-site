"""One reply per step; at most one tool call per reply."""
from copy import deepcopy
from contracts import ValidationError, parse_reply


def run(task, model, dispatcher, max_steps=4):
    if type(max_steps) is not int or max_steps < 1:
        raise ValueError("max_steps 需要是正整数")
    messages = [{"role": "user", "content": task}]
    trace = []
    seen_ids = set()

    def stop(status, step, answer=None, message=None):
        trace.append({"step": step, "kind": "stop", "reason": status})
        return {"status": status, "answer": answer, "message": message,
                "model_calls": step, "messages": messages, "trace": trace}

    for step in range(1, max_steps + 1):
        try:
            raw = model.next_reply(deepcopy(messages))
        except Exception as error:
            return stop("model_error", step, message=type(error).__name__)
        try:
            reply = parse_reply(raw)
        except ValidationError as error:
            return stop("protocol_error", step, message=str(error))
        trace.append({"step": step, "kind": "model_reply", "reply": deepcopy(reply)})
        if reply["type"] == "final":
            messages.append({"role": "assistant", "content": reply})
            return stop("done", step, answer=reply["text"])
        call_id = reply["call_id"]
        if call_id in seen_ids:
            return stop("protocol_error", step, message="同一轮运行中调用编号重复")
        seen_ids.add(call_id)
        result = dispatcher.execute(reply["name"], reply["arguments"])
        messages.append({"role": "assistant", "content": deepcopy(reply)})
        messages.append({"role": "tool", "call_id": call_id, "content": deepcopy(result)})
        trace.append({"step": step, "kind": "tool_result", "call_id": call_id, "result": deepcopy(result)})
    return stop("limit", max_steps, message="模型回复步数已耗尽")
