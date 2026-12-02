"""Reading rules; no HTTP objects or page rendering."""
import re


READINGS = (
    {"id": 1, "title": "模块阅读", "minutes": 8, "is_read": False},
    {"id": 2, "title": "SQL入门", "minutes": 15, "is_read": True},
    {"id": 3, "title": "工具调用", "minutes": 12, "is_read": False},
)


def parse_max_minutes(raw):
    if raw is None:
        return 30
    if not isinstance(raw, str) or re.fullmatch(r"[0-9]+", raw) is None:
        raise ValueError("max_minutes必须是1到60之间的整数")
    value = int(raw)
    # Exercise: reject values outside the inclusive range 1..60.
    return value


def list_readings(max_minutes):
    return [dict(reading) for reading in READINGS if reading["minutes"] <= max_minutes]
