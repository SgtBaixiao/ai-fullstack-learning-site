"""Small one-dimensional metric contracts for a teaching exercise."""
from math import isfinite


def validated_pairs(truth, predicted):
    """Accept finite int/float lists or tuples; never mutate the inputs."""
    if not isinstance(truth, (list, tuple)) or not isinstance(predicted, (list, tuple)):
        raise ValueError("use lists or tuples")
    if not truth or len(truth) != len(predicted):
        raise ValueError("nonempty inputs with equal lengths are required")
    pairs = list(zip(truth, predicted))
    for actual, guess in pairs:
        for value in (actual, guess):
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
                raise ValueError("values must be finite int/float numbers, not booleans")
    return pairs


def mean_absolute_error(truth, predicted):
    pairs = validated_pairs(truth, predicted)
    return sum(abs(actual - guess) for actual, guess in pairs) / len(pairs)


def mean_squared_error(truth, predicted):
    pairs = validated_pairs(truth, predicted)
    # Keep validation intact. Implement the calculation without changing inputs.
    raise NotImplementedError("independently implement mean squared error")
