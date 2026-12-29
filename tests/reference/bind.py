#!/usr/bin/env python3
"""bind.py: how much of each bone a vertex follows after three runs, worked out a second time, for tests/bind.tcyr.

It shares no code with the library and calculates in exact fractions: a vertex begins with the first bone alone, and each
run hands t of what it has of one bone on to the next one, t being how far the vertex lies along the run's line. Every
expected value is rounded once, at the end.

    python3 tests/reference/bind.py            # writes tests/reference/bind_data.cyr anew
    python3 tests/reference/bind.py --check    # says whether that file is what this script writes
"""
import pathlib
import random
import struct
import sys
from fractions import Fraction

OUT = pathlib.Path(__file__).with_name("bind_data.cyr")
CASES, POINTS = 24, 16


def bits(x):
    return struct.unpack("<q", struct.pack("<d", float(x)))[0]


def along(x, begin, end):
    way = [b - a for a, b in zip(begin, end)]
    t = sum((c - a) * w for a, c, w in zip(begin, x, way)) / sum(w * w for w in way)
    return min(max(t, Fraction(0)), Fraction(1))


def main():
    random.seed(20261229)
    lines, points, wanted = [], [], []
    for case in range(CASES):
        # A limb: joints one after the other, and a run around each of them, longer in every third limb, so that runs
        # overlap and a vertex follows up to four bones.
        size = 10.0 ** random.uniform(-2, 2)
        joint = [[random.uniform(-size, size) for _ in range(3)] for _ in range(5)]
        if case % 3 == 0:
            joint = [[random.gauss(0, 0.05 * size), k * size / 4, random.gauss(0, 0.05 * size)] for k in range(5)]
        runs = []
        for k in range(3):
            a, b = joint[k], joint[k + 1]
            if case % 3 == 0:
                a, b = joint[0], joint[4]
            runs.append((a, b))
            lines += [bits(v) for v in a + b]
        for i in range(POINTS):
            a, b = joint[i % 4], joint[i % 4 + 1]
            far = random.random()
            x = [u + (v - u) * far + random.gauss(0, 0.1 * size) for u, v in zip(a, b)]
            if i < 5:
                x = joint[i]                                                     # exactly at an end
            points += [bits(v) for v in x]
            weight = [Fraction(1), Fraction(0), Fraction(0), Fraction(0)]
            for k, (begin, end) in enumerate(runs):
                t = along([Fraction(v) for v in x], [Fraction(v) for v in begin], [Fraction(v) for v in end])
                goes = weight[k] * t
                weight[k] -= goes
                weight[k + 1] += goes
            assert sum(weight) == 1
            wanted += [bits(w) for w in weight]
    text = ["# bind_data.cyr — random limbs and what their vertices have to follow, written by tests/reference/bind.py. Change that,",
            "# not this file.", "#",
            "# LINES: the begin and the end of each limb's three runs. POINTS: its vertices. WANTED: their weights for the bones",
            "# 1 to 4.", "",
            f"const LIMBS = {CASES};", f"const LIMB_POINTS = {POINTS};"]
    for name, values, wide in (("lines", lines, 3), ("points", points, 3), ("wanted", wanted, 4)):
        text.append(f"var {name}: i64[{len(values)}] = {{")
        text += ["    " + ", ".join(str(v) for v in values[i:i + wide]) + "," for i in range(0, len(values), wide)]
        text.append("};")
    text = "\n".join(text) + "\n"
    if "--check" in sys.argv:
        same = OUT.read_text() == text
        print("tests/reference/bind_data.cyr is", "what the script writes" if same else "something else")
        return not same
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(int(main()))
