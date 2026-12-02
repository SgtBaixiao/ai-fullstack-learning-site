"""A small, synthetic reading-time experiment using only the standard library."""

import argparse
from dataclasses import dataclass, replace
from math import isfinite
from statistics import mean


@dataclass(frozen=True)
class Reading:
    document_id: str
    thousand_chars: float
    minutes: float


@dataclass(frozen=True)
class Model:
    name: str
    slope: float
    intercept: float

    def predict(self, x):
        return self.slope * x + self.intercept


def datasets():
    # All ten records are invented for teaching, not observations of a learner.
    train = (
        Reading("A", 1.0, 4.0),
        Reading("B", 2.0, 7.0),
        Reading("C", 3.0, 8.0),
        Reading("D", 4.0, 11.0),
    )
    validation = (
        Reading("E", 1.5, 6.0),
        Reading("F", 2.5, 7.0),
        Reading("G", 3.5, 10.0),
    )
    test = (
        Reading("H", 1.2, 5.0),
        Reading("I", 2.2, 7.0),
        Reading("J", 3.2, 9.0),
    )
    return train, validation, test


def fit_mean(train):
    if not train:
        raise ValueError("training data must not be empty")
    return Model("mean", 0.0, mean(row.minutes for row in train))


def fit_line(train):
    if not train:
        raise ValueError("training data must not be empty")
    x_bar = mean(row.thousand_chars for row in train)
    y_bar = mean(row.minutes for row in train)
    denominator = sum((row.thousand_chars - x_bar) ** 2 for row in train)
    if denominator == 0:
        raise ValueError("a slope cannot be estimated when all x values are equal")
    numerator = sum(
        (row.thousand_chars - x_bar) * (row.minutes - y_bar) for row in train
    )
    slope = numerator / denominator
    return Model("line", slope, y_bar - slope * x_bar)


def mean_squared_error(truth, predicted):
    if not truth or len(truth) != len(predicted):
        raise ValueError("nonempty, equally sized lists are required")
    return mean((actual - guess) ** 2 for actual, guess in zip(truth, predicted))


def evaluate(model, rows):
    truth = [row.minutes for row in rows]
    predicted = [model.predict(row.thousand_chars) for row in rows]
    return truth, predicted, mean_squared_error(truth, predicted)


def select_model(train, validation):
    # Both candidates learn parameters from TRAIN ONLY.
    candidates = (fit_mean(train), fit_line(train))
    scores = [(model, evaluate(model, validation)[2]) for model in candidates]
    selected = min(scores, key=lambda pair: pair[1])[0]
    return candidates, selected


def print_report(model, rows, label, with_mae=False):
    truth, predicted, mse = evaluate(model, rows)
    print("{} {}: MSE={:.4f} min^2".format(model.name, label, mse))
    print("  predicted:", ", ".join("{:.2f}".format(value) for value in predicted))
    print("  actual:   ", ", ".join("{:.2f}".format(value) for value in truth))
    if with_mae:
        from exercise import mean_absolute_error

        print("  MAE={:.4f} min".format(mean_absolute_error(truth, predicted)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anomaly-minutes", type=float, default=0.0,
                        help="add this many minutes to training record A only")
    parser.add_argument("--with-mae", action="store_true",
                        help="use the learner's MAE implementation in exercise.py")
    parser.add_argument("--test", action="store_true",
                        help="report the selected model on the final test set")
    args = parser.parse_args()
    train, validation, test = datasets()
    new_minutes = train[0].minutes + args.anomaly_minutes
    if not isfinite(new_minutes) or new_minutes < 0:
        parser.error("the changed reading time must be finite and nonnegative")
    train = (replace(train[0], minutes=new_minutes),) + train[1:]
    candidates, selected = select_model(train, validation)
    print("Synthetic records. train=4 validation=3 test=3")
    print("Training record A: {:.2f} min".format(train[0].minutes))
    for model in candidates:
        print("\n{}: y_hat = {:.4f} * x + {:.4f}".format(
            model.name, model.slope, model.intercept))
        print_report(model, train, "train", args.with_mae)
        print_report(model, validation, "validation", args.with_mae)
    print("\nSelected by validation MSE:", selected.name)
    if args.test:
        print_report(selected, test, "test", args.with_mae)
        print("Test results are for final reporting, not further model selection.")
    else:
        print("Test results withheld. Use --test only after fixing your choices.")


if __name__ == "__main__":
    main()
