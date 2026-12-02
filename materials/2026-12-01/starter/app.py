import argparse

from retry import run_lookup


SCENARIOS = {
    "recover": (["timeout", "busy", "ok"], 3),
    "denied": (["timeout", "denied", "ok"], 3),
    "exhausted": (["timeout", "busy", "ok"], 2),
}


def scripted_lookup(outcomes):
    remaining = iter(outcomes)
    return lambda: next(remaining)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=SCENARIOS)
    args = parser.parse_args()
    outcomes, limit = SCENARIOS[args.case]
    reason, trace = run_lookup(scripted_lookup(outcomes), limit)
    for attempt, outcome, decision in trace:
        print(f"attempt={attempt} outcome={outcome} decision={decision}")
    print(f"reason={reason}")
