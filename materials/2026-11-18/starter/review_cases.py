"""Small review observations; no model is trained or called."""
import argparse
import json
from statistics import mean


def metrics():
    truth = [5, 8, 13]
    predicted = [4, 9, 11]
    return {"truth_minutes": truth, "predicted_minutes": predicted,
            "absolute_errors": [abs(a - b) for a, b in zip(truth, predicted)],
            "mae_minutes": mean(abs(a - b) for a, b in zip(truth, predicted)),
            "mse_minutes_squared": mean((a - b) ** 2 for a, b in zip(truth, predicted))}


def agent_observation():
    return {"fixture": "手工构造的验收案例，未运行模型",
            "status": "done", "tool_result": {"minutes": 20},
            "final_answer": "预计 999 分钟。"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=["metrics", "agent"])
    args = parser.parse_args()
    print(json.dumps(metrics() if args.case == "metrics" else agent_observation(),
                     ensure_ascii=False, indent=2))
