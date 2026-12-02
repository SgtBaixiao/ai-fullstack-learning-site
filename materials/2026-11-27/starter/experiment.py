"""Run the controlled training/validation experiment without dependencies."""
import argparse
import json

from data import create_candidates, create_data
from model import mse, predict, select_best


def prediction_rows(rows, w, b):
    return [dict(row, predicted=predict(row["x"], w, b), error=predict(row["x"], w, b) - row["y"])
            for row in rows]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--w", type=float, default=2.0, help="manual slope: minutes per thousand characters")
    parser.add_argument("--b", type=float, default=0.0, help="manual intercept: minutes")
    parser.add_argument("--train-last-y", type=float, help="change only the last training label")
    parser.add_argument("--validation-last-y", type=float, help="change only the last validation label")
    args = parser.parse_args()
    train, validation = create_data()
    if args.train_last_y is not None:
        train[-1]["y"] = args.train_last_y
    if args.validation_last_y is not None:
        validation[-1]["y"] = args.validation_last_y
    candidates = create_candidates()
    try:
        candidate_scores = [{"w": w, "b": b, "train_mse": mse(train, w, b)} for w, b in candidates]
        selected = select_best(train, candidates)
        mean = sum(row["y"] for row in train) / len(train)
        answer = {
            "units": {"x": "thousand characters", "y": "minutes", "mse": "minutes squared"},
            "training_rows": train,
            "manual": {"w": args.w, "b": args.b, "rows": prediction_rows(train, args.w, args.b),
                       "train_mse": mse(train, args.w, args.b)},
            "mean_baseline": {"predicted_minutes": mean, "train_mse": mse(train, 0.0, mean),
                              "validation_mse": mse(validation, 0.0, mean)},
            "candidate_training_scores": candidate_scores,
            "selected_by_exercise": dict(selected, validation_rows=prediction_rows(validation, selected["w"], selected["b"]),
                                         validation_mse=mse(validation, selected["w"], selected["b"])),
            "test_set": "not provided; validation results only",
        }
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(answer, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
