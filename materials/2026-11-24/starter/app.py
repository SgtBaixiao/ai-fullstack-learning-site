import argparse
import json
from cases import CASE_NAMES, get_case
from evaluator import evaluate


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=CASE_NAMES, default="success")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    for name in CASE_NAMES if args.all else (args.case,):
        task, observation, answer = get_case(name)
        print(json.dumps({"case": name, "task": task, "observation": observation,
                          "answer": answer, "decision": evaluate(task, observation, answer)},
                         ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
