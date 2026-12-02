"""Fixed prediction review; no model fitting or generalization estimate."""
import json


def metrics(actual, predicted):
    if not actual or len(actual) != len(predicted):
        raise ValueError("需要等长且非空的数据")
    errors = [prediction - target for target, prediction in zip(actual, predicted)]
    return {"n": len(errors), "errors_minutes": errors,
            "mae_minutes": sum(abs(error) for error in errors) / len(errors),
            "mse_minutes_squared": sum(error ** 2 for error in errors) / len(errors)}


def main():
    actual = [8, 12, 14]
    predicted = [7, 11, 22]
    print(json.dumps({"actual_minutes": actual, "predicted_minutes": predicted,
                      "all_rows": metrics(actual, predicted),
                      "first_two_only": metrics(actual[:2], predicted[:2])}, indent=2))


if __name__ == "__main__":
    main()
