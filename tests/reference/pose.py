#!/usr/bin/env python3
"""pose.py: poses of random rigs, worked out a second time, for tests/exact.tcyr.

It shares no code with the library and goes another way: 60 digits in place of f64, Rodrigues' formula for a turn in
place of quaternions, and world transforms with the bones' places taken off at the end, as glTF has it, in place of
changes from rest. Every expected value is rounded once.

    python3 tests/reference/pose.py            # writes tests/reference/pose_data.cyr anew
    python3 tests/reference/pose.py --check    # says whether that file is what this script writes
"""
import pathlib
import random
import struct
import sys
from decimal import Decimal as D, getcontext
from fractions import Fraction

getcontext().prec = 60
OUT = pathlib.Path(__file__).with_name("pose_data.cyr")


def series(x, first, power):
    """The sum of x^n / n! with every second sign turned, from the term `first` = x^power / power! on."""
    total, term, n = D(0), first, power
    while abs(term) > D(10) ** -65:
        total += term
        term = -term * x * x / ((n + 1) * (n + 2))
        n += 2
    return total


def arctan(q):
    """The arc tangent of 1 / q."""
    total, power, n = D(0), D(1) / q, 1
    while power > D(10) ** -65:
        total += power / n if n % 4 == 1 else -power / n
        power /= q * q
        n += 2
    return total


PI = 4 * (4 * arctan(5) - arctan(239))                                           # Machin, 1706


def sine(degrees):
    x = (degrees % 360) * PI / 180
    return series(x, x, 1)


def cosine(degrees):
    return series((degrees % 360) * PI / 180, D(1), 0)


def product(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def shift(v):
    return [[D(int(i == j)) for j in range(3)] + [v[i]] for i in range(3)] + [[D(0), D(0), D(0), D(1)]]


def scale(s):
    return [[s[i] if i == j else D(0) for j in range(3)] + [D(0)] for i in range(3)] + [[D(0), D(0), D(0), D(1)]]


def turn(axis, degrees):
    """Rodrigues, 1840: cos 1 + sin K + (1 - cos) a a^T."""
    long = sum(a * a for a in axis).sqrt()
    a = [x / long for x in axis]
    s, c = sine(degrees), cosine(degrees)
    cross = [[D(0), -a[2], a[1]], [a[2], D(0), -a[0]], [-a[1], a[0], D(0)]]
    return [[(c if i == j else D(0)) + s * cross[i][j] + (1 - c) * a[i] * a[j] for j in range(3)] + [D(0)]
            for i in range(3)] + [[D(0), D(0), D(0), D(1)]]


def quaternion(m):
    """The unit quaternion of a turn, up to its sign, from the largest of its four numbers (Shepperd, 1978)."""
    trace = m[0][0] + m[1][1] + m[2][2]
    squares = [1 + 2 * m[k][k] - trace for k in range(3)] + [1 + trace]           # four times each number's square
    k = max(range(4), key=lambda i: squares[i])
    big = squares[k].sqrt() / 2
    by = 4 * big
    if k == 3:
        return [(m[2][1] - m[1][2]) / by, (m[0][2] - m[2][0]) / by, (m[1][0] - m[0][1]) / by, big]
    i, j = (k + 1) % 3, (k + 2) % 3
    q = [D(0)] * 4
    q[k], q[i], q[j], q[3] = big, (m[i][k] + m[k][i]) / by, (m[j][k] + m[k][j]) / by, (m[j][i] - m[i][j]) / by
    return q


def exact(x):
    """A float as it is."""
    return D(x)


def grid(places, parents):
    """The places on the grid that src/bone.cyr describes: for each axis 2^24 steps for the next power of two above the
    largest place or way."""
    out = [[None] * 3 for _ in places]
    for k in range(3):
        widest = max(max(abs(Fraction(p[k])), abs(Fraction(p[k]) - Fraction(places[up][k])) if up >= 0 else 0)
                     for p, up in zip(places, parents))
        power = Fraction(1)
        while power <= widest:
            power *= 2
        while power / 2 > widest and widest > 0:
            power /= 2
        step = power / 2 ** 24
        for i, p in enumerate(places):
            n = abs(Fraction(p[k])) / step
            whole = (n + Fraction(1, 2)).__floor__()
            value = whole * step * (-1 if p[k] < 0 else 1)
            out[i][k] = D(value.numerator) / D(value.denominator)
    return out


def bits64(x):
    return "0x%016X" % struct.unpack("<Q", struct.pack("<d", float(x) + 0.0))[0]


def bits32(x):
    """x rounded once to f32."""
    near = struct.unpack("<f", struct.pack("<f", float(x)))[0]
    raw = struct.unpack("<i", struct.pack("<f", near))[0]
    best = min((abs(D(struct.unpack("<f", struct.pack("<i", raw + d))[0]) - x), (raw + d) & 1, raw + d)
               for d in (-1, 0, 1) if near != 0) if near != 0 else (0, 0, 0)
    return "0x%08X" % (best[2] & 0xFFFFFFFF)


def main():
    random.seed(20261229)
    rigs, bones, changes, wanted, joints = [], [], [], [], []
    for number in range(24):
        size = [0.01, 1.0, 2.0, 60.0][number % 4]
        n = 1 + number % 8
        parents = [-1] + [random.randrange(-1 if number % 5 == 0 else 0, i) if number % 3 else i - 1 for i in range(1, n)]
        places = [[random.uniform(-size, size) for _ in range(3)] for _ in range(n)]
        moved = [[D(0)] * 3 for _ in range(n)]
        turned = [shift([D(0)] * 3) for _ in range(n)]
        sized = [[D(1)] * 3 for _ in range(n)]
        begin = len(changes) // 6
        for i in range(n):
            for _ in range(random.randrange(5)):
                kind = random.randrange(4)
                if kind == 0:
                    v = [random.uniform(-size, size) / 4 for _ in range(3)]
                    moved[i] = [a + exact(b) for a, b in zip(moved[i], v)]
                    changes += [0, i + 1] + [bits64(x) for x in v] + [0]
                elif kind == 3:
                    v = [random.uniform(0.5, 2) for _ in range(3)] if random.random() < 0.5 else [random.uniform(0.5, 2)] * 3
                    sized[i] = [a * exact(b) for a, b in zip(sized[i], v)]
                    changes += [2, i + 1] + [bits64(x) for x in v] + [0]
                else:
                    v = [random.uniform(-1, 1) for _ in range(3)] if kind == 1 else [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]][random.randrange(3)]
                    degrees = random.choice([random.uniform(-180, 180), random.uniform(-3000, 3000), 90.0, 30.0, -45.0])
                    turned[i] = product(turn([exact(x) for x in v], exact(degrees)), turned[i])
                    changes += [1, i + 1] + [bits64(x) for x in v] + [bits64(degrees)]
        rigs += [n, len(bones) // 4, begin, len(changes) // 6 - begin]
        used = grid(places, parents)
        worlds = []
        for i in range(n):
            up = parents[i]
            bones += [up + 1] + [bits64(x) for x in places[i]]
            way = [a - (used[up][k] if up >= 0 else 0) + b for k, (a, b) in enumerate(zip(used[i], moved[i]))]
            world = product(product(shift(way), turned[i]), scale(sized[i]))
            if up >= 0:
                world = product(worlds[up], world)
            worlds.append(world)
            skin = product(world, shift([-x for x in used[i]]))
            wanted += [bits64(skin[a][b]) for a in range(3) for b in range(4)]
            joints += [bits32(x) for x in way + quaternion(turned[i]) + sized[i] + [-x for x in used[i]]]
    text = ["# pose_data.cyr — poses of random rigs and what they have to give, written by tests/reference/pose.py. Change that,",
            "# not this file.", "#",
            "# RIGS: how many bones, the first of them, the first change and how many changes. BONES: the parent and the place.",
            "# CHANGES: 0 a move, 1 a turn, 2 a size; the bone; and its numbers. WANTED: 12 f64 a bone. JOINTS: 13 f32 a bone:",
            "# the way, the turn, the size, and the bone's place taken off.", "",
            f"const RIGS = {len(rigs) // 4};"]
    for name, values, wide in (("rigs", rigs, 4), ("bones", bones, 4), ("changes", changes, 6), ("wanted", wanted, 4),
                               ("joints", joints, 8)):
        text.append(f"var {name}: {'u32' if name == 'joints' else 'i64'}[{len(values)}] = {{")
        text += ["    " + ", ".join(str(v) for v in values[i:i + wide]) + "," for i in range(0, len(values), wide)]
        text.append("};")
    text = "\n".join(text) + "\n"
    if "--check" in sys.argv:
        same = OUT.read_text() == text
        print("tests/reference/pose_data.cyr is", "what the script writes" if same else "something else")
        return not same
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(int(main()))
