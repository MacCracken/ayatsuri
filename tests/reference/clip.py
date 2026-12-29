#!/usr/bin/env python3
"""clip.py: random movements worked out a second time, for tests/curve.tcyr.

From the keys as a program gives them, it makes the samplers of glTF by the rules that src/clip.cyr and src/play.cyr
state, and then the values between the keys by appendix C of the glTF 2.0 specification, all in 60 digits, each result
rounded once to f32. Two turns that are closer than soorat's limit, a cosine above 0.9995, are mixed straight and made to
length 1, as the specification allows (C.4, step 4).

    python3 tests/reference/clip.py            # writes tests/reference/clip_data.cyr anew
    python3 tests/reference/clip.py --check    # says whether that file is what this script writes
"""
import math
import pathlib
import random
import struct
import sys
from decimal import Decimal as D

from pose import bits32, bits64, cosine, grid, series, sine

OUT = pathlib.Path(__file__).with_name("clip_data.cyr")
EVEN, SOFT, SOFT_START, SOFT_END, HOLD = range(5)
SLOPES = {EVEN: (1, 1), SOFT: (0, 0), SOFT_START: (0, 2), SOFT_END: (2, 0), HOLD: (0, 0)}
LINEAR, STEP, CUBIC = range(3)


def number(word):
    """The f32 with these bits, exactly."""
    return D(struct.unpack("<f", struct.pack("<I", int(word, 16)))[0])


def f32(x):
    return number(bits32(x))


def before(x):
    """The next smaller f32 of one above 0."""
    return number("0x%08X" % (int(bits32(x), 16) - 1))


def times(a, b):
    """First the turn a, then b (Hamilton's product b a)."""
    (x, y, z, w), (p, q, r, s) = a, b
    return [s * x + p * w + q * z - r * y, s * y - p * z + q * w + r * x, s * z + p * y - q * x + r * w,
            s * w - p * x - q * y - r * z]


def unit(q):
    long = sum(x * x for x in q).sqrt()
    return [x / long for x in q]


def settle(q):
    """The f32 near a turn that stay as they are when they are made to length 1."""
    q = [f32(x) for x in unit(q)]
    for _ in range(8):
        again = [f32(x) for x in unit(q)]
        if again == q:
            break
        q = again
    return q


def angle(c):
    """The arc cosine, by Newton's method."""
    a = D(math.acos(float(c)))
    for _ in range(6):
        s, k = series(a, a, 1), series(a, D(1), 0)
        a += (k - c) / s
    return a


def between(part, mode, stamps, values, now):
    """The value at a time: values are lists, or (slope in, value, slope out) for the cubic."""
    plain = [v[1] for v in values] if mode == CUBIC else values
    if now <= stamps[0]:
        return plain[0]
    if now >= stamps[-1]:
        return plain[-1]
    k = max(i for i, t in enumerate(stamps) if t <= now)
    d = stamps[k + 1] - stamps[k]
    t = (now - stamps[k]) / d
    a, b = plain[k], plain[k + 1]
    if mode == STEP or d < D(2) ** -23:                                          # soorat holds what is closer than that
        return a
    if mode == LINEAR and part != 1:
        return [x + t * (y - x) for x, y in zip(a, b)]
    if mode == LINEAR:
        c = sum(x * y for x, y in zip(a, b))
        if c < 0:
            b, c = [-y for y in b], -c
        if c > D(struct.unpack("<f", struct.pack("<f", 0.9995))[0]):
            return unit([(1 - t) * x + t * y for x, y in zip(a, b)])
        arc = angle(c)
        u, v = (1 - t) * arc, t * arc
        return unit([series(u, u, 1) * x + series(v, v, 1) * y for x, y in zip(a, b)])
    out, into = values[k][2], values[k + 1][0]
    v = [(2 * t**3 - 3 * t**2 + 1) * a[i] + d * (t**3 - 2 * t**2 + t) * out[i] + (-2 * t**3 + 3 * t**2) * b[i]
         + d * (t**3 - t**2) * into[i] for i in range(len(a))]
    return unit(v) if part == 1 else v


def main():
    random.seed(20261230)
    tracks, keys, stamps_out, values_out, asked, wanted = [], [], [], [], [], []
    for number_ in range(60):
        part = number_ % 3
        place = [[random.uniform(-2, 2) for _ in range(3)] for _ in range(2)]
        used = grid(place, [-1, 0])
        way = [a - b for a, b in zip(used[1], used[0])]
        length = random.choice([0.45, 1.0, 2.5, 60.0])
        end = f32(D(length))
        kinds = random.choice([[EVEN], [SOFT], [HOLD], [EVEN, HOLD], [SOFT_START, SOFT_END], [EVEN, SOFT, SOFT_START, SOFT_END, HOLD]])
        given = sorted(random.uniform(0, length) for _ in range(random.randrange(1, 6)))
        if number_ % 4 == 0:
            given[0] = 0.0
        if number_ % 5 == 0:
            given[-1] = length
        own, begin = [], len(keys) // 6
        for t in given:
            ease = random.choice(kinds)
            if part == 0:
                v = [random.uniform(-0.5, 0.5) for _ in range(3)] + [0.0]
                value = [a + D(b) for a, b in zip(way, v)]
            elif part == 2:
                v = [random.uniform(0.3, 3) for _ in range(3)] + [0.0]
                value = [D(x) for x in v[:3]]
            else:
                axis = random.choice([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [random.uniform(-1, 1) for _ in range(3)]])
                v = axis + [random.choice([random.uniform(-179, 179), 90.0, -90.0, 180.0, -180.0, 45.0, random.uniform(-3, 3)])]
                long = sum(D(x) * D(x) for x in axis).sqrt()
                value = [D(x) / long * sine(D(v[3]) / 2) for x in axis] + [cosine(D(v[3]) / 2)]
            keys += [bits64(t), ease] + [bits64(x) for x in v]
            own.append((f32(D(t)), ease, value))
        rest = [list(way), [D(0), D(0), D(0), D(1)], [D(1)] * 3][part]
        if own[0][0] != 0:
            own.insert(0, (D(0), own[0][1], rest))
        if own[-1][0] != end:
            own.append((end, own[-1][1], rest))
        eases = [e for _, e, _ in own[1:]]
        soft = any(e in (SOFT, SOFT_START, SOFT_END) for e in eases)
        mode = CUBIC if soft else STEP if eases and all(e == HOLD for e in eases) else LINEAR
        points = []                                                              # time, value, how it is reached
        for t, ease, value in own:
            last = points[-1][1] if points else None
            if part == 1:
                toward = sum(x * y for x, y in zip(value, last)) if last else value[3]
                # Exactly half a turn apart: as it was given. The cosine of 90 degrees is 1e-61 here, and not 0.
                value = settle([-x for x in value] if toward < D(10) ** -50 * -1 else value)
            else:
                value = [f32(x) for x in value]
            if last and ease == HOLD and mode != STEP and before(t) > points[-1][0]:
                points.append((before(t), last, HOLD))
            points.append((t, value, ease))
        stamps = [t for t, _, _ in points]
        values = [v for _, v, _ in points]
        if mode == CUBIC:
            wide = len(values[0])
            into, out = [[D(0)] * wide for _ in points], [[D(0)] * wide for _ in points]
            for i in range(1, len(points)):
                d = stamps[i] - stamps[i - 1]
                u, v = SLOPES[points[i][2]] if d >= D(0.000001) else (0, 0)
                out[i - 1] = [f32(u * (b - a) / d) for a, b in zip(values[i - 1], values[i])]
                into[i] = [f32(v * (b - a) / d) for a, b in zip(values[i - 1], values[i])]
            values = list(zip(into, values, out))
        when = [float(t) for t in stamps[:4]] + [random.uniform(0, length) for _ in range(12)] + [-1.0, 2 * length]
        flat = [x for v in values for x in (v if mode != CUBIC else v[0] + v[1] + v[2])]
        tracks += [part, bits64(length), begin, len(given), mode, len(stamps), len(stamps_out), len(values_out), len(asked),
                   len(when), len(wanted), 0] + [bits64(x) for p in place for x in p]
        stamps_out += [bits32(t) for t in stamps]
        values_out += [bits32(x) for x in flat]
        asked += [bits64(t) for t in when]
        for t in when:
            now = f32(D(t)) if t > 0 else D(t)
            wanted += [bits32(x) for x in between(part, mode, stamps, values, now)]
    text = ["# clip_data.cyr — random movements of one track and what they have to give, written by tests/reference/clip.py.",
            "# Change that, not this file.", "#",
            "# TRACKS, 18 words each: 0 the part, 1 the length, 2 the first key and 3 how many; 4 the mode of the sampler, 5 how",
            "# many times it has, 6 the first of them in STAMPS and 7 of its values in VALUES; 8 the first moment in ASKED, 9 how",
            "# many, and 10 the first of what they have to give in WANTED; 12 the places of two bones. KEYS, 6 words each: the",
            "# time, the easing, and a way, an axis and degrees, or a size.", "", f"const TRACKS = {len(tracks) // 18};"]
    for name, words, wide in (("tracks", tracks, 6), ("keys", keys, 5), ("stamps", stamps_out, 8), ("values", values_out, 8),
                              ("asked", asked, 4), ("wanted", wanted, 8)):
        kind = "u32" if name in ("stamps", "values", "wanted") else "i64"
        text.append(f"var {name}: {kind}[{len(words)}] = {{")
        wide = {5: 6}.get(wide, wide)
        rows = [", ".join(str(v) for v in words[i:i + wide]) + "," for i in range(0, len(words), wide)]
        text += ["    " + r for r in rows]
        text.append("};")
    text = "\n".join(text) + "\n"
    if "--check" in sys.argv:
        same = OUT.read_text() == text
        print("tests/reference/clip_data.cyr is", "what the script writes" if same else "something else")
        return not same
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(int(main()))
