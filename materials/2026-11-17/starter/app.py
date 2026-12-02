"""Print an offline run; writes no files and uses no network."""
import argparse
import json
from harness import run
from model import make_model
from tools import ToolDispatcher


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario", nargs="?", default="success",
                        choices=["success", "recover", "loop", "unknown", "duplicate", "malformed", "bad-minutes", "wrong-final"])
    parser.add_argument("--max-steps", type=int, default=4)
    args = parser.parse_args()
    result = run("查询目录中的课程，计算总阅读分钟。", make_model(args.scenario), ToolDispatcher(), args.max_steps)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "done" else 2


if __name__ == "__main__":
    raise SystemExit(main())
