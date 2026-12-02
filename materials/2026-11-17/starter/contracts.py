"""Local teaching protocol; it is not a provider SDK schema."""
import json


class ValidationError(ValueError):
    pass


def parse_reply(raw):
    try:
        reply = json.loads(raw)
    except (json.JSONDecodeError, TypeError) as error:
        raise ValidationError("回复需要是 JSON 对象") from error
    if not isinstance(reply, dict):
        raise ValidationError("回复需要是对象")
    kind = reply.get("type")
    expected = {"type", "call_id", "name", "arguments"} if kind == "tool_call" else {"type", "text"}
    if kind not in ("tool_call", "final") or set(reply) != expected:
        raise ValidationError("回复类型或字段不符合约定")
    if kind == "final":
        if not isinstance(reply["text"], str) or not reply["text"].strip() or len(reply["text"]) > 2000:
            raise ValidationError("最终回复需要是非空文本，最多 2000 字符")
    else:
        for key in ("call_id", "name"):
            if not isinstance(reply[key], str) or not reply[key].strip() or len(reply[key]) > 60:
                raise ValidationError("调用编号和工具名称需要是非空文本，最多 60 字符")
        if not isinstance(reply["arguments"], dict):
            raise ValidationError("工具参数需要是对象")
    return reply
