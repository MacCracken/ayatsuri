#!/usr/bin/env python3
"""fade.py: poses in the middle of a fade, worked out a second time, for tests/fade.tcyr.

It shares no code with the library and goes another way: 45 digits in place of f64, turns as matrices and Rodrigues'
formula in place of quaternions, and in place of the finished polynomials the ones that follow from what they have to
do: a polynomial of the fifth degree is fixed by its value and its first two slopes at both ends. Every expected value
is rounded once.

    python3 tests/reference/fade.py            # writes tests/reference/fade_data.cyr anew
    python3 tests/reference/fade.py --check    # says whether that file is what this script writes
"""
import pathlib
import random
import struct
import sys
from decimal import Decimal as D
from fractions import Fraction

import mix
from pose import PI

OUT = pathlib.Path(__file__).with_name("fade_data.cyr")
CASES = 60
MOMENT = D(1 / 60)


def bits(x):
    return struct.unpack("<q", struct.pack("<d", float(x)))[0]


def fifth(ends):
    """The polynomial with these values, slopes and second slopes at 0 and at 1: its numbers from t^0 to t^5."""
    rows = []
    for t in (0, 1):
        rows.append([Fraction(t ** k) for k in range(6)])
        rows.append([Fraction(k * t ** (k - 1) if k > 0 else 0) for k in range(6)])
        rows.append([Fraction(k * (k - 1) * t ** (k - 2) if k > 1 else 0) for k in range(6)])
    rows = [row + [Fraction(e)] for row, e in zip(rows, ends)]
    for i in range(6):                                                           # Gauss
        k = next(k for k in range(i, 6) if rows[k][i] != 0)
        rows[i], rows[k] = rows[k], rows[i]
        rows[i] = [x / rows[i][i] for x in rows[i]]
        for j in range(6):
            if j != i:
                rows[j] = [a - rows[j][i] * b for a, b in zip(rows[j], rows[i])]
    return [row[6] for row in rows]


LEFT = fifth([1, 0, 0, 0, 0, 0])                                                 # what is left of a difference
ON = fifth([0, 1, 0, 0, 0, 0])                                                   # and of its going on


def at(numbers, t):
    return sum(D(n.numerator) / D(n.denominator) * t ** k for k, n in enumerate(numbers))


def norm(v):
    return sum(x * x for x in v).sqrt()


def calm(v, d):
    most = D("2.5") * norm(d)
    return [x * most / norm(v) for x in v] if norm(v) > most else v


def main():
    random.seed(20270101)
    given, wanted = [], []
    for case in range(CASES):
        # Four poses of one bone: what was shown, the new movement, and both a moment later; and the new one now.
        spread = [0.5, 0.05, 1.3][case % 3]
        base = [random.gauss(0, 0.3) for _ in range(3)]
        poses, axes = [], []
        for i in range(5):
            if i in (0, 1, 4):
                axis = [b + random.uniform(-spread, spread) for b in base]
            else:                                                                # a moment later it is near
                axis = [a + random.uniform(-0.05, 0.05) * (1 + 3 * (case % 5 == 0)) for a in axes[i - 2]]
            axes.append(axis)
            place = [random.uniform(-1, 1) for _ in range(3)] if i in (0, 1, 4) else [x + random.uniform(-0.05, 0.05) for x in poses[i - 2][:3]]
            poses.append(place + [float(x) for x in mix.quaternion(mix.turn([D(a) for a in axis]))]
                         + [random.uniform(0.5, 2) for _ in range(3)])
        fade = random.choice([0.1, 0.25, 0.3, 1.0])
        gone = fade * random.choice([0.001, 0.1, random.random(), random.random(), 0.9, 0.999])
        was, new, was_on, new_on, now = [[D(x) for x in p] for p in poses]
        t = D(gone) / D(fade)
        left, on, by = at(LEFT, t), at(ON, t), D(fade) / MOMENT
        turns = [mix.matrix(p[3:7]) for p in (was, new, was_on, new_on, now)]
        place = [a - b for a, b in zip(was[:3], new[:3])]
        going = calm([(a - b - c) * by for a, b, c in zip(was_on[:3], new_on[:3], place)], place)
        arc = mix.arc(mix.product(turns[0], turns[1], True))
        later = mix.arc(mix.product(turns[2], turns[3], True))
        beyond = [x - x * 2 * PI / norm(later) for x in later]
        if norm([a - b for a, b in zip(beyond, arc)]) < norm([a - b for a, b in zip(later, arc)]):
            later = beyond
        turning = calm([(a - b) * by for a, b in zip(later, arc)], arc)
        size = [a - b for a, b in zip(was[7:], new[7:])]
        shown = mix.product(mix.turn([left * a + on * b for a, b in zip(arc, turning)]), turns[4])
        given.append(sum(poses, []) + [fade, gone])
        wanted.append([x + left * a + on * b for x, a, b in zip(now[:3], place, going)] + mix.quaternion(shown)
                      + [x + left * a for x, a in zip(now[7:], size)])
    text = ["# fade_data.cyr — poses in the middle of a fade, written by tests/reference/fade.py. Change that, not this file.", "#",
            "# FADE_GIVEN: 52 f64 a fade: five poses of a bone, each a way, a turn and a size: what was shown, the new movement,",
            "# both a moment later, and the new one now; then how long the fade is, and how much of it has gone. FADE_WANTED: the",
            "# way, the turn with w above 0, and the size.", "", f"const FADES = {CASES};"]
    for name, rows in (("fade_given", given), ("fade_wanted", wanted)):
        values = [bits(v) for row in rows for v in row]
        text.append(f"var {name}: i64[{len(values)}] = {{")
        text += ["    " + ", ".join(str(v) for v in values[i:i + 4]) + "," for i in range(0, len(values), 4)]
        text.append("};")
    text = "\n".join(text) + "\n"
    if "--check" in sys.argv:
        same = OUT.read_text() == text
        print("tests/reference/fade_data.cyr is", "what the script writes" if same else "something else")
        return not same
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
