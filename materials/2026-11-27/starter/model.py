"""Prediction, squared error and the learner's candidate-selection exercise."""
import math


def finite_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("values must be finite numbers")


def predict(x, w, b):
    for value in (x, w, b):
        finite_number(value)
    return w * x + b


def mse(rows, w, b):
    if not rows:
        raise ValueError("at least one record is required")
    squared_errors = []
    for row in rows:
        finite_number(row["y"])
        error = predict(row["x"], w, b) - row["y"]
        squared_errors.append(error ** 2)
    return sum(squared_errors) / len(squared_errors)


def select_best(train_rows, candidates):
    if not train_rows or not candidates:
        raise ValueError("training records and candidates must be nonempty")
    # Exercise: evaluate every candidate using training MSE.
    # Return the first candidate having the smallest MSE; do not modify inputs.
    # This starter deliberately chooses only the first candidate.
    w, b = candidates[0]
    return {"w": w, "b": b, "train_mse": mse(train_rows, w, b)}
