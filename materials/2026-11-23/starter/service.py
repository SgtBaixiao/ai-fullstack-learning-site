"""Input rules independent of the SQLite query implementation."""
from repository import select_readings


def find_readings(connection, max_minutes=15, unread_only=False):
    if type(max_minutes) is not int or not 1 <= max_minutes <= 60:
        raise ValueError("每篇上限必须是1到60之间的整数")
    if type(unread_only) is not bool:
        raise ValueError("未读选项必须是布尔值")
    return select_readings(connection, max_minutes, unread_only)
