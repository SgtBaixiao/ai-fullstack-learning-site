import argparse
import json

from catalog import CATALOG
from planner import build_plan


def positive_integer(text):
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError("请输入正整数") from None
    if value < 1:
        raise argparse.ArgumentTypeError("请输入正整数")
    return value


def main():
    parser = argparse.ArgumentParser(description="列出不超过单篇时间上限的未读文章")
    parser.add_argument("--max-minutes", type=positive_integer, default=12)
    parser.add_argument("--max-items", type=positive_integer)
    args = parser.parse_args()
    result = build_plan(CATALOG, args.max_minutes, args.max_items)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
