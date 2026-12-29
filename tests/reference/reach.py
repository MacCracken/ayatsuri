#!/usr/bin/env python3
"""reach.py: limbs that reach for a place, worked out a second time, for tests/reach.tcyr.

It shares no code with the library and goes another way: 60 digits in place of f64; no law of cosines, but the bend for
which the limb is as long as it has to be, found by halving; and no quaternions, but the parts of a point along the three
directions of its bone, at rest and then. Every expected value is rounded once.

    python3 tests/reference/reach.py            # writes tests/reference/reach_data.cyr anew
    python3 tests/reference/reach.py --check    # says whether that file is what this script writes
"""
import pathlib
import random
import struct
import sys
from decimal import Decimal as D

from pose import PI, cosine, sine

OUT = pathlib.Path(__file__).with_name("reach_data.cyr")
CASES = 48


def bits(x):
    return struct.unpack("<q", struct.pack("<d", float(x)))[0]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def unit(v):
    long = dot(v, v).sqrt()
    return [x / long for x in v]


def mix(*parts):
    return [sum(k * v[i] for k, v in parts) for i in range(3)]


def aside(v, d):
    return unit(mix((D(1), v), (-dot(v, d), d)))


def turned(axis, degrees, v):
    """v turned about the axis (Rodrigues)."""
    k, c, s = unit(axis), cosine(degrees), sine(degrees)
    return mix((c, v), (s, cross(k, v)), (dot(k, v) * (1 - c), k))


def carried(frame, then, v):
    """v, whose parts along the directions of `frame` are those along the directions of `then` afterwards."""
    return mix(*((dot(v, f), t) for f, t in zip(frame, then)))


def frame(along, over):
    return [along, over, cross(along, over)]


def end(ways, degrees):
    """Where a limb of these lengths ends, along its first bone and to the side to which its joint points."""
    x, y = D(0), D(0)
    for i, long in enumerate(ways):
        bend = degrees * i / (len(ways) - 1)
        x, y = x + long * cosine(bend), y - long * sine(bend)
    return x, y


def bend_for(ways, far):
    """The bend, in degrees, for which it ends `far` away. A limb gets shorter the more it bends."""
    low, high = D(0), D(180)
    for _ in range(190):
        mid = (low + high) / 2
        x, y = end(ways, mid)
        if x * x + y * y > far * far:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def exact(v):
    return [D(float(x)) for x in v]


def main():
    random.seed(20261230)
    given, wanted = [], []
    for case in range(CASES):
        half = case % 3 == 2
        step = 2.0 ** (random.randint(-6, 6) - 10)                               # so that places lie on the rig's grid
        some = lambda most: random.randint(-most, most) * step
        while True:
            body, hip = [some(500) for _ in range(3)], [some(500) for _ in range(3)]
            if half:                                                             # one line, whole numbers of one way
                way = [random.randint(-30, 30) for _ in range(3)]
                marks = [random.randint(8, 15), 0, 0]
                marks[1] = marks[0] + random.randint(1, 4)
                marks[2] = marks[1] + random.randint(8, 15)
                bones = [hip] + [[h + m * w * step for h, w in zip(hip, way)] for m in marks]
            else:
                bones = [hip] + [[some(500) for _ in range(3)] for _ in range(2)]
            side = [random.uniform(-1, 1) for _ in range(3)]
            ways = [[D(b) - D(a) for a, b in zip(bones[i], bones[i + 1])] for i in range(len(bones) - 1)]
            if any(dot(w, w) < D(100 * step) ** 2 for w in (ways[0], ways[-1])):
                continue
            u, w = unit(ways[0]), unit(ways[-1])
            s = unit(exact(side))
            if abs(dot(u, s)) > D("0.9") or abs(dot(unit(cross(u, s)), w)) > D("0.9"):
                continue
            break
        # What the body does, how large the bones are, and how far they have moved.
        turn = [random.uniform(-1, 1) for _ in range(3)] + [random.uniform(-180, 180)]
        move = [random.uniform(-300, 300) * step for _ in range(3)]
        size = [random.uniform(0.5, 2) for _ in range(3)]
        grown = [random.uniform(0.5, 2) if case % 2 else 1.0 for _ in range(len(ways) - 1)]
        last = [random.uniform(0.5, 2) for _ in range(3)] if case % 4 == 1 else [1.0] * 3
        shift = [[random.uniform(-20, 20) * step for _ in range(3)] if case % 4 == 1 else [0.0] * 3 for _ in bones]
        if half:                                                                 # one line it has to stay
            last, shift[1:] = [last[0]] * 3, [[0.0] * 3 for _ in bones[1:]]

        def from_body(x, way=False):
            """A point (or a way) that follows the body, in the model."""
            v = [a * D(z) for a, z in zip(x if way else [p - D(q) for p, q in zip(x, body)], size)]
            v = turned(exact(turn[:3]), D(turn[3]), v)
            return v if way else [p + D(q) + D(m) for p, q, m in zip(v, body, move)]

        # The ways along the bones, as large and as moved as they are.
        by, long = D(1), []
        for i, w in enumerate(ways):
            moved = [a + D(b) for a, b in zip(w, shift[i + 1])]
            by = by * D(grown[i]) if i < len(grown) else by
            if i == len(ways) - 1:
                moved = [a * D(z) for a, z in zip(moved, last)]
            long.append([by * a for a in moved])
        lengths = [dot(w, w).sqrt() for w in long]
        near, far = end(lengths, D(170))
        near, far = (near * near + far * far).sqrt(), sum(lengths)
        start = [D(a) + D(b) for a, b in zip(hip, shift[0])]
        while True:                                                              # not along the joint's side
            to = unit(exact([random.gauss(0, 1) for _ in range(3)]))
            if abs(dot(to, unit(exact(side)))) < D("0.9"):
                break
        reach = near + (far - near) * D([0.02, 0.5, 0.98, 0.999999][case % 4] if case < 24 else random.random())
        goal = [float(x) for x in from_body([a + reach * b for a, b in zip(start, to)])]
        # From here on with what the library gets. The body's turn is undone by turning back, its size by dividing.
        def to_body(x, way=False):
            v = x if way else [p - D(q) - D(m) for p, q, m in zip(x, body, move)]
            v = turned(exact(turn[:3]), -D(turn[3]), v)
            v = [a / D(z) for a, z in zip(v, size)]
            return v if way else [p + D(q) for p, q in zip(v, body)]

        aim = [a - b for a, b in zip(to_body(exact(goal)), start)]
        reach = dot(aim, aim).sqrt()
        aim = unit(aim)
        told, point = [0.0] * 3, unit(exact(side))
        while case % 2:                                                          # it is told where to point, in the model
            told = [random.uniform(-1, 1) for _ in range(3)]
            point = unit(to_body(exact(told), True))
            if abs(dot(point, aim)) < D("0.9"):
                break
        point = aside(point, aim)
        bend = bend_for(lengths, reach)
        x, y = end(lengths, bend)
        along = mix((x / reach, aim), (-y / reach, point))                       # the first bone, and beside it
        beside = mix((y / reach, aim), (x / reach, point))
        axis = cross(along, beside)
        first = unit(long[0])
        hinge = cross(first, aside(exact(side), first))
        places, extra = [], []
        at = start
        for i, w in enumerate(long):
            degrees = bend * i / (len(long) - 1)
            then = frame(mix((cosine(degrees), along), (-sine(degrees), beside)), axis)
            d = unit(w)
            rest = frame(d, aside(hinge, d))
            places.append(from_body(at))
            # A mark on the bone, beside its middle: half of it and a tenth of the limb to the side.
            mark = [m * D(step) for m in (3, -2, 5)]
            by = D(1)
            for g in grown[:i + 1]:
                by *= D(g)
            grow = [by * D(z) for z in last] if i == len(long) - 1 else [by] * 3
            extra.append(from_body([a + b for a, b in zip(at, carried(rest, then, [m * g for m, g in zip(mark, grow)]))]))
            at = [a + b for a, b in zip(at, carried(rest, then, w))]
        places.append(from_body(at))
        if max(abs(a - D(b)) for a, b in zip(places[-1], goal)) > D(10) ** -40:
            return "the second calculation misses the place itself"
        none = [0.0] * 3
        if not half:                                                             # room for the bone in the joint
            bones.insert(1, none), shift.insert(1, none), grown.insert(1, 1.0), places.insert(1, none), extra.insert(1, none)
        given.append([step, float(half)] + body + move + turn + size + sum(bones, []) + sum(shift, []) + grown + last + side
                     + goal + told + [float(bend)])
        wanted.append(sum(places[1:], []) + sum(extra, []))
    wide = len(given[0])
    text = ["# reach_data.cyr — limbs that reach for a place and where they have to be then, written by tests/reference/reach.py.",
            "# Change that, not this file.", "#",
            f"# REACH_GIVEN: {wide} f64 a limb: the step of its places; 1 when a bone lies in its joint; the body's place, way, axis",
            "# with angle, and size; the places of the four bones, and their ways; the sizes of the upper bone, of the one in the",
            "# joint, and the three of the lower one; the joint's side at rest; the goal; its side then, or 0; and the bend.",
            "# REACH_WANTED: 18 f64: where the bone in the joint, the lower one and the end begin, and where a mark on each of the",
            "# three bones is.", "",
            f"const REACHES = {CASES};", f"const REACH_WIDE = {wide};"]
    for name, rows in (("reach_given", given), ("reach_wanted", wanted)):
        values = [bits(v) for row in rows for v in row]
        text.append(f"var {name}: i64[{len(values)}] = {{")
        text += ["    " + ", ".join(str(v) for v in values[i:i + 4]) + "," for i in range(0, len(values), 4)]
        text.append("};")
    text = "\n".join(text) + "\n"
    if "--check" in sys.argv:
        same = OUT.read_text() == text
        print("tests/reference/reach_data.cyr is", "what the script writes" if same else "something else")
        return not same
    OUT.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
