from fractions import Fraction
from math import dist, fsum


def exact(points):
    return [(Fraction(str(x)), Fraction(str(y))) for x, y in points]


def turn(a, b, c):
    decimal = any(isinstance(num, float) for num in (*a, *b, *c))
    if decimal:
        a, b, c = exact((a, b, c))
    x, y = a
    total = (b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)
    return float(total) if decimal else total


def crosses(a, b, c, d):
    for i in range(2):
        if max(a[i], b[i]) < min(c[i], d[i]):
            return False
        if max(c[i], d[i]) < min(a[i], b[i]):
            return False

    for p, q, r, s in [(a, b, c, d), (c, d, a, b)]:
        u = turn(p, q, r)
        v = turn(p, q, s)
        if u > 0 and v > 0 or u < 0 and v < 0:
            return False
    return True


def check(points):
    return validate(exact(points))


def validate(points):
    n = len(points)
    if len(set(points)) != n:
        return "Two points share the same position."
    if n < 3:
        return "Add at least three points."

    for i in range(n):
        a = points[i - 1]
        b = points[i]
        c = points[(i + 1) % n]
        if turn(a, b, c) == 0:
            if (a[0] - b[0]) * (c[0] - b[0]) + (a[1] - b[1]) * (c[1] - b[1]) > 0:
                return f"Edges overlap at point {i + 1}."

        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            if crosses(b, c, points[j], points[(j + 1) % n]):
                return f"Edges {i + 1} and {j + 1} intersect."
    return ""


def calculate(points):
    n = len(points)
    points = exact(points)
    error = validate(points)
    lengths = []
    count = n if n >= 3 else max(0, n - 1)
    for i in range(count):
        x, y = points[i]
        x2, y2 = points[(i + 1) % n]
        lengths.append(dist((0, 0), (x2 - x, y2 - y)))

    if n < 3:
        return None, None, lengths, error
    if error:
        return None, fsum(lengths), lengths, error

    total = sum(turn(points[0], points[i], points[i + 1]) for i in range(1, n - 1))
    return float(abs(total) / 2), fsum(lengths), lengths, error
