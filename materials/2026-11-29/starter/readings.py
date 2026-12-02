import argparse


CATALOG = (
    {"id": 11, "title": "模块阅读", "minutes": 8, "is_read": False},
    {"id": 21, "title": "SQL 入门", "minutes": 15, "is_read": True},
    {"id": 31, "title": "工具调用", "minutes": 12, "is_read": False},
)


def select_readings(catalog, max_minutes, unread_only=False):
    return [row["id"] for row in catalog if row["minutes"] <= max_minutes]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("max_minutes", type=int)
    parser.add_argument("--unread-only", action="store_true")
    args = parser.parse_args()
    print(select_readings(CATALOG, args.max_minutes, args.unread_only))
