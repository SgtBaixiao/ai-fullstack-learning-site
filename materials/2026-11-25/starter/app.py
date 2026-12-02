import argparse
import json

from catalog import create_catalog
from planner import select_plan


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--budget", type=int, default=20)
    parser.add_argument("--max-items", type=int, default=3)
    args = parser.parse_args()
    catalog = create_catalog()
    try:
        plan = select_plan(catalog, args.budget, args.max_items)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps({"budget": args.budget, "max_items": args.max_items,
                      "plan": plan, "within_budget": plan["total_minutes"] <= args.budget,
                      "within_count": len(plan["items"]) <= args.max_items},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
