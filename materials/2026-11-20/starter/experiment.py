"""Compare fixed synthetic predictions, not trained models or real learner data."""
import argparse
from math import isclose, isfinite, sqrt
from statistics import mean, median
from metrics import mean_absolute_error, validated_pairs


def reference_mse(truth, predicted):
    pairs = validated_pairs(truth, predicted)
    return mean((actual - guess) ** 2 for actual, guess in pairs)


def fixtures(error_minutes):
    truth = [5.0, 8.0, 13.0]
    candidates = {
        "A": [5.0, 8.0, 13.0 + error_minutes],
        "B": [8.0, 11.0, 16.0],
    }
    return truth, candidates


def compare(error_minutes, mse_fn=reference_mse):
    if not isfinite(error_minutes) or not 0 <= error_minutes <= 60:
        raise ValueError("error_minutes must be finite and between 0 and 60")
    truth, candidates = fixtures(error_minutes)
    scores = {}
    for name, predicted in candidates.items():
        scores[name] = {
            "predicted": predicted,
            "errors": [guess - actual for actual, guess in zip(truth, predicted)],
            "mae": mean_absolute_error(truth, predicted),
            "mse": mse_fn(truth, predicted),
        }
    return truth, scores


def best_names(scores, metric):
    best = min(row[metric] for row in scores.values())
    return "/".join(name for name, row in scores.items()
                    if isclose(row[metric], best, rel_tol=1e-12, abs_tol=1e-12))


def print_detail(error_minutes, mse_fn):
    truth, scores = compare(error_minutes, mse_fn)
    print("Synthetic comparison set only. No training or final test set.")
    print("Changed variable: A's third prediction error = {:.2f} min".format(error_minutes))
    print("Truth:", truth)
    for name, row in scores.items():
        errors = row["errors"]
        print("\nCandidate", name)
        print("  predicted:", row["predicted"])
        print("  signed errors:", errors)
        print("  absolute contributions:", [abs(value) for value in errors])
        print("  squared contributions:", [value ** 2 for value in errors])
        print("  MAE={:.4f} min; MSE={:.4f} min^2; RMSE={:.4f} min".format(
            row["mae"], row["mse"], sqrt(row["mse"])))
    print("\nSmallest MAE:", best_names(scores, "mae"))
    print("Smallest MSE:", best_names(scores, "mse"))
    print("Ties keep both names. These three records do not establish generalization.")


def print_sweep(mse_fn):
    print("k_min  A_MAE  B_MAE  A_MSE  B_MSE  MAE_choice  MSE_choice")
    for error_minutes in (0, 3, 5, 6, 8, 9, 12):
        _, rows = compare(error_minutes, mse_fn)
        print("{:5.0f} {:6.2f} {:6.2f} {:6.2f} {:6.2f} {:>11} {:>11}".format(
            error_minutes, rows["A"]["mae"], rows["B"]["mae"],
            rows["A"]["mse"], rows["B"]["mse"],
            best_names(rows, "mae"), best_names(rows, "mse")))


def constant_demo(mse_fn):
    # This optional demonstration fits two constants on TRAINING DATA only.
    # It compares their training objectives and does not estimate future accuracy.
    print("\nOptional constant-prediction training example; no held-out evaluation.")
    for truth in ([4, 6, 8], [4, 6, 8, 30]):
        print("Training labels:", truth)
        for rule, value in (("mean", mean(truth)), ("median", median(truth))):
            print("  {} c={:.2f}: train MAE={:.2f}, train MSE={:.2f}".format(
                rule, value, mean_absolute_error(truth, [value] * len(truth)),
                mse_fn(truth, [value] * len(truth))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--error-minutes", type=float, default=8.0,
                        help="change A's third prediction only, 0..60 minutes")
    parser.add_argument("--sweep", action="store_true", help="show a fixed comparison table")
    parser.add_argument("--with-exercise", action="store_true", help="use the learner's MSE function")
    parser.add_argument("--constant-demo", action="store_true", help="optional training objective example")
    args = parser.parse_args()
    if not isfinite(args.error_minutes) or not 0 <= args.error_minutes <= 60:
        parser.error("--error-minutes must be finite and between 0 and 60")
    if args.with_exercise:
        from metrics import mean_squared_error
        mse_fn = mean_squared_error
    else:
        mse_fn = reference_mse
    if args.sweep:
        print_sweep(mse_fn)
    else:
        print_detail(args.error_minutes, mse_fn)
    if args.constant_demo:
        constant_demo(mse_fn)


if __name__ == "__main__":
    main()
