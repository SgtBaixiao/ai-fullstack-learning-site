"""Small fictional reading records: x is thousands of characters, y is minutes."""


def create_data():
    train = [
        {"id": "T1", "x": 1.0, "y": 4.0},
        {"id": "T2", "x": 2.0, "y": 6.0},
        {"id": "T3", "x": 3.0, "y": 8.0},
    ]
    validation = [
        {"id": "V1", "x": 4.0, "y": 11.0},
        {"id": "V2", "x": 5.0, "y": 13.0},
    ]
    return train, validation


def create_candidates():
    return [(2.0, 0.0), (1.0, 2.0), (2.0, 2.0), (2.0, 3.0), (3.0, 0.0)]
