#!/usr/bin/env python3
"""mix.py: poses mixed by weight, worked out a second time, for tests/mix.tcyr.

It shares no code with the library and goes another way: 45 digits in place of f64, turns as matrices and Rodrigues'
formula in place of quaternions, and for the middle of several turns no Newton's method, but the plain pull of all of
them, step by step, until it is less than 1e-32. Two turns take the same way, and so their even way is not assumed, but
comes out of it. Every expected value is rounded once.

    python3 tests/reference/mix.py            # writes tests/reference/mix_data.cyr anew
    python3 tests/reference/mix.py --check    # says whether that file is what this script writes
"""
import pathlib
import random
import struct
import sys
from decimal import Decimal as D, getcontext

import pose

getcontext().prec = 45
OUT = pathlib.Path(__file__).with_name("mix_data.cyr")
CASES = 72


def bits(x):
    return struct.unpack("<q", struct.pack("<d", float(x)))[0]


def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def arctan(x):
    """The arc tangent of x, 0 or more: halved three times, and then its series."""
    for _ in range(3):
        x = x / (1 + (1 + x * x).sqrt())
    total, power, n = D(0), x, 1
    while abs(power) > D(10) ** -50:
        total += power / n if n % 4 == 1 else -power / n
        power *= x * x
        n += 2
    return 8 * total


def matrix(q):
    """The turn of a quaternion of any length, as a matrix."""
    x, y, z, w = q
    by = 2 / (x * x + y * y + z * z + w * w)
    return [[1 - by * (y * y + z * z), by * (x * y - z * w), by * (x * z + y * w)],
            [by * (x * y + z * w), 1 - by * (x * x + z * z), by * (y * z - x * w)],
            [by * (x * z - y * w), by * (y * z + x * w), 1 - by * (x * x + y * y)]]


def product(a, b, back=False):
    """a b, or with `back` a and then b undone."""
    return [[sum(a[i][k] * (b[j][k] if back else b[k][j]) for k in range(3)) for j in range(3)] for i in range(3)]


def arc(m):
    """The axis of a turn times its angle, from its matrix: less than half a turn."""
    v = [(m[2][1] - m[1][2]) / 2, (m[0][2] - m[2][0]) / 2, (m[1][0] - m[0][1]) / 2]
    s, c = sum(x * x for x in v).sqrt(), (m[0][0] + m[1][1] + m[2][2] - 1) / 2
    if s == 0:
        return [D(0)] * 3
    angle = arctan(s / c) if c > 0 else pose.PI / 2 if c == 0 else pose.PI - arctan(-s / c)
    return [x * angle / s for x in v]


def turn(v):
    """The matrix of an axis times an angle (Rodrigues)."""
    angle = sum(x * x for x in v).sqrt()
    if angle == 0:
        return [[D(int(i == j)) for j in range(3)] for i in range(3)]
    s, c = pose.series(angle, angle, 1), pose.series(angle, D(1), 0)
    x, y, z = [a / angle for a in v]
    t = 1 - c
    return [[t * x * x + c, t * x * y - s * z, t * x * z + s * y],
            [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
            [t * x * z - s * y, t * y * z + s * x, t * z * z + c]]


def middle(turns, weights):
    """The turn from which the pulls of all of them, each by its angle and its weight, add up to nothing."""
    all_ = sum(weights)
    at = turns[weights.index(max(weights))]
    for _ in range(3000):
        pull = [D(0)] * 3
        for m, w in zip(turns, weights):
            v = arc(product(m, at, True))
            pull = [p + w * a / all_ for p, a in zip(pull, v)]
        if max(abs(p) for p in pull) < D(10) ** -32:
            return at
        at = product(turn(pull), at)
    raise SystemExit("a middle that isn't found")


def quaternion(m):
    """The quaternion of a turn by less than half a turn, w first of all."""
    w = ((1 + m[0][0] + m[1][1] + m[2][2]) / 4).sqrt()
    return [(m[2][1] - m[1][2]) / (4 * w), (m[0][2] - m[2][0]) / (4 * w), (m[1][0] - m[0][1]) / (4 * w), w]


def main():
    random.seed(20261231)
    given, wanted = [], []
    for case in range(CASES):
        n = 2 if case % 3 == 0 else random.randint(3, 6)
        # How far they are apart: like two movements of one body, or nearly not at all, or a lot.
        spread = [0.6, 0.001, 1.2][case // 3 % 3]
        base = [random.gauss(0, 0.4) for _ in range(3)]
        row, weights, turns, places, sizes = [float(n)], [], [], [], []
        for i in range(6):
            axis = [b + random.uniform(-spread, spread) for b in base]
            angle = sum(a * a for a in axis) ** 0.5
            m = quaternion(turn([D(a) for a in axis])) if angle < 3 else [D(0), D(0), D(0), D(1)]
            q = [f32(float(x)) for x in m] if case % 2 else [float(x) * 1.7 for x in m]
            if i % 2:
                q = [-x for x in q]                                              # the same turn
            v = [f32(random.uniform(-2, 2)) for _ in range(3)]
            s = [f32(random.uniform(0.5, 2)) for _ in range(3)]
            w = random.choice([1.0, 0.5, random.random() + 0.01, random.random() + 0.01])
            row += [w] + v + q + s
            if i < n:
                weights.append(D(w))
                places.append([D(x) for x in v])
                turns.append(matrix([D(x) for x in q]))
                sizes.append([D(x) for x in s])
        given.append(row)
        mean = lambda rows: [sum(w * r[k] for w, r in zip(weights, rows)) / sum(weights) for k in range(3)]
        wanted.append(mean(places) + quaternion(middle(turns, weights)) + mean(sizes))
    text = ["# mix_data.cyr — poses to be mixed and what has to come of it, written by tests/reference/mix.py. Change that, not",
            "# this file.", "#",
            "# MIX_GIVEN: 67 f64 a mix: how many poses, and for each of six a weight, a way, a turn and a size. MIX_WANTED: the way,",
            "# the turn with w above 0, and the size.", "", f"const MIXES = {CASES};"]
    for name, rows in (("mix_given", given), ("mix_wanted", wanted)):
        values = [bits(v) for row in rows for v in row]
        text.append(f"var {name}: i64[{len(values)}] = {{")
        text += ["    " + ", ".join(str(v) for v in values[i:i + 4]) + "," for i in range(0, len(values), 4)]
        text.append("};")
    text = "\n".join(text) + "\n"
    if "--check" in sys.argv:
        same = OUT.read_text() == text
        print("tests/reference/mix_data.cyr is", "what the script writes" if same else "something else")
        return not same
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
