"""Read-only catalog and arithmetic tools, with one validation exercise."""
from copy import deepcopy
from contracts import ValidationError

CATALOG = [
    {"title": "Python 模块课程", "minutes": 12},
    {"title": "SQL 入门课程", "minutes": 8},
]


def lookup_readings(arguments):
    if set(arguments) != {"keyword"}:
        raise ValidationError("查询只接受 keyword 字段")
    keyword = arguments["keyword"]
    if not isinstance(keyword, str) or not 1 <= len(keyword.strip()) <= 40:
        raise ValidationError("关键词清理后需要是 1–40 字符的文本")
    matches = [row for row in CATALOG if keyword.strip().casefold() in row["title"].casefold()]
    if not matches:
        raise LookupError("没有匹配的阅读材料")
    return {"items": deepcopy(matches)}


def validate_minutes(arguments):
    if set(arguments) != {"minutes"}:
        raise ValidationError("求和只接受 minutes 字段")
    values = arguments["minutes"]
    if not isinstance(values, list) or not values:
        raise ValidationError("minutes 需要是非空列表")
    # Exercise: validate at most 5 items, exact integer type (not bool),
    # and each value in [0, 240]. Raise ValidationError before arithmetic.
    # Preserve the argument object and all values without coercion.
    return values


def sum_minutes(arguments):
    values = validate_minutes(arguments)
    return {"minutes": sum(values)}


class ToolDispatcher:
    def __init__(self):
        self._tools = {"lookup_readings": lookup_readings, "sum_minutes": sum_minutes}

    def execute(self, name, arguments):
        function = self._tools.get(name)
        if function is None:
            return {"ok": False, "error": {"code": "unknown_tool", "message": "工具未注册"}}
        try:
            return {"ok": True, "data": function(arguments)}
        except ValidationError as error:
            return {"ok": False, "error": {"code": "invalid_arguments", "message": str(error)}}
        except LookupError as error:
            return {"ok": False, "error": {"code": "not_found", "message": str(error)}}
        except Exception as error:
            # This lab records unexpected failures separately; production systems
            # should also retain diagnostic information in protected logs.
            return {"ok": False, "error": {"code": "tool_failure", "message": type(error).__name__}}
