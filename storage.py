import json
from math import isfinite


def check(x, y):
    for num in (x, y):
        if type(num) not in (int, float) or abs(num) > 1e12 or not isfinite(num):
            raise ValueError("Enter numbers between -1 trillion and 1 trillion.")
    return float(x), float(y)


def save(path, points):
    data = json.dumps(points, allow_nan=False)
    with open(path, "w", encoding="utf-8") as file:
        file.write(data)


def load(path):
    with open(path, encoding="utf-8") as file:
        rows = json.load(file)
    if not isinstance(rows, list):
        raise ValueError("Expected a list of points.")

    points = []
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError("Each point needs two coordinates.")
        points.append(check(*row))
    return points
