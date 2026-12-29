#!/usr/bin/env python3
"""play.py: a person who walks, runs, does half of each, stands still, and waves meanwhile, played a second time.

tests/play.cyr writes the movements as play.glb and what it shows as play.txt. This reads the movements from that file by
the words of the glTF 2.0 specification (as tests/reference/judge.py does) and plays them by the rules that the
documents state (docs/adr/0023 to 0025), with time in exact fractions and poses in 45 digits. It shares no code with the
library. When the feet are put down, and how far a stride goes, are numbers of the gaits and not asked of the library.

    python3 tests/reference/play.py build/gates/files/elf/play
"""
import math
import pathlib
import struct
import sys
from decimal import Decimal as D
from fractions import Fraction as F

import fade
import mix
from judge import File, samplers_of
from pose import series

MOMENT = F(1 / 60)
SOON = F(1, 1000000)
STRIDES = {"walk": F(1.4), "run": F(2.5)}                                        # metres, for a person with hips at 0.9 m
ZERO, ONE = D(0), D(1)


def dec(x):
    return D(x.numerator) / D(x.denominator)


def f32(x):
    return struct.unpack("<f", struct.pack("<f", float(x)))[0]


class Movement:
    def __init__(self, file, move, joints):
        self.tracks = []
        for channel, (at, rows, how) in ((c, samplers_of(file, move)[c["sampler"]]) for c in move["channels"]):
            self.tracks.append((joints.index(channel["target"]["node"]), channel["target"]["path"], how,
                                [F(float(t)) for t in at], [[D(float(x)) for x in row] for row in rows]))
        self.long = max(t[3][-1] for t in self.tracks)

    def pose(self, part, rest):
        """Every bone at this part of the movement: its way from rest, its turn as a matrix, and its size."""
        time = F(f32(part * self.long))                                          # soorat takes an f32
        change = [[[ZERO] * 3, [ZERO, ZERO, ZERO, ONE], [ONE] * 3] for _ in rest]
        for bone, what, how, at, rows in self.tracks:
            v = between(at, rows, how, time, what == "rotation")
            if what == "rotation":
                v = [x / sum(y * y for y in v).sqrt() for x in v]
            v = [D(f32(x)) for x in v]                                           # and gives f32
            if what == "translation":
                change[bone][0] = [a - b for a, b in zip(v, rest[bone])]
            else:
                change[bone][1 if what == "rotation" else 2] = v
        return [(v, mix.matrix(q), s) for v, q, s in change]


def between(at, rows, how, time, turns):
    """What a sampler gives (3.11 and appendix C of the specification)."""
    wide = 3 if how == "CUBICSPLINE" else 1
    value = rows[1::3] if wide == 3 else rows
    if time <= at[0] or time >= at[-1]:
        return value[0] if time <= at[0] else value[-1]
    k = max(i for i in range(len(at)) if at[i] <= time)
    span, t = dec(at[k + 1] - at[k]), dec((time - at[k]) / (at[k + 1] - at[k]))
    a, b = value[k], value[k + 1]
    if how == "STEP":
        return a
    if how == "CUBICSPLINE":
        leave, reach = rows[3 * k + 2], rows[3 * k + 3]
        return [(2 * t ** 3 - 3 * t ** 2 + 1) * x + span * (t ** 3 - 2 * t ** 2 + t) * m
                + (-2 * t ** 3 + 3 * t ** 2) * y + span * (t ** 3 - t ** 2) * n for x, y, m, n in zip(a, b, leave, reach)]
    if not turns:
        return [(1 - t) * x + t * y for x, y in zip(a, b)]
    dot = sum(x * y for x, y in zip(a, b))
    if dot < 0:
        dot, b = -dot, [-y for y in b]
    if dot > D("0.9995"):                                                        # soorat mixes turns so near straight, as
        return [(1 - t) * x + t * y for x, y in zip(a, b)]                       # the specification allows: 4e-7 beside it
    apart, along = fade.norm([x - y for x, y in zip(a, b)]), fade.norm([x + y for x, y in zip(a, b)])
    angle = 2 * mix.arctan(apart / along)
    if angle == 0:
        return a
    one, other = series((1 - t) * angle, (1 - t) * angle, 1), series(t * angle, t * angle, 1)
    return [one * x + other * y for x, y in zip(a, b)]


def mixed(poses, weights):
    """The middle of poses, bone by bone: the plain mean of ways and sizes, and the even middle of turns."""
    if len(poses) == 1:
        return poses[0]
    whole = sum(weights)
    mean = lambda rows: [sum(w * row[k] for w, row in zip(weights, rows)) / whole for k in range(3)]
    return [(mean([b[0] for b in bones]), mix.middle([b[1] for b in bones], weights), mean([b[2] for b in bones]))
            for bones in zip(*poses)]


class Play:
    """What one figure does. `now` is the movements that play, with their weights, and `part` how far they are."""

    def __init__(self, rest):
        self.rest, self.now, self.part, self.fade, self.gone = rest, [], F(0), None, F(0)
        self.way, self.slip = F(0), F(0)

    def cycle(self, now):
        return sum(w * m.long for m, w, _ in now) / sum(w for _, w, _ in now)

    def source(self, now, part):
        if not now:
            return [([ZERO] * 3, mix.turn([ZERO] * 3), [ONE] * 3) for _ in self.rest]
        return mixed([m.pose(part % 1, self.rest) for m, _, _ in now], [dec(w) for _, w, _ in now])

    def shown(self, ahead=F(0)):
        part = self.part + ahead / self.cycle(self.now) if self.now else F(0)
        pose = self.source(self.now, part)
        if self.fade is None or self.gone + ahead >= self.fade:
            return pose
        t = dec((self.gone + ahead) / self.fade)
        left, on = fade.at(fade.LEFT, t), fade.at(fade.ON, t)
        after = []
        for (v, m, s), (place, going, arc, turning, size) in zip(pose, self.rests):
            turn = mix.turn([left * a + on * b for a, b in zip(arc, turning)])
            after.append(([x + left * a + on * b for x, a, b in zip(v, place, going)], mix.product(turn, m),
                          [x + left * a for x, a in zip(s, size)]))
        return after

    def speed(self):
        """Metres a second, now."""
        v = sum(w * stride for _, w, stride in self.now) / sum(w * m.long for m, w, _ in self.now) if self.now else F(0)
        if self.fade is not None:
            t = self.gone / self.fade
            v += self.slip * sum(n * t ** k for k, n in enumerate(fade.LEFT))
        return v

    def go(self, now, length, step):
        was, later, speed = self.shown(), self.shown(MOMENT), self.speed()
        part = self.part if step else F(0)
        if length:
            new = self.source(now, part)
            on = self.source(now, part + MOMENT / self.cycle(now) if now else F(0))
            by, self.rests = dec(length / MOMENT), []
            for a, b, c, d in zip(was, new, later, on):
                place = [x - y for x, y in zip(a[0], b[0])]
                going = fade.calm([(x - y - z) * by for x, y, z in zip(c[0], d[0], place)], place)
                arc, next_ = mix.arc(mix.product(a[1], b[1], True)), mix.arc(mix.product(c[1], d[1], True))
                assert fade.norm([x - y for x, y in zip(next_, arc)]) < 1, "a turn beyond half a turn isn't in this test"
                turning = fade.calm([(x - y) * by for x, y in zip(next_, arc)], arc)
                self.rests.append((place, going, arc, turning, [x - y for x, y in zip(a[2], b[2])]))
        self.now, self.part, self.fade, self.gone = now, part, length or None, F(0)
        self.slip = F(0)
        self.slip = speed - self.speed() if length else F(0)

    def tick(self, by):
        """Lets time pass: the marks that came by, which are at 0 and at a half of each cycle."""
        before, passed = self.part, []
        if self.now:
            cycle = self.cycle(self.now)
            self.part += by / cycle
            steady = self.now and sum(w * stride for _, w, stride in self.now) / sum(w * m.long for m, w, _ in self.now)
            self.way += steady * by
            soon = SOON / cycle
            low = before + soon if self.told else before - F(1, 10 ** 12)
            passed = [k % 2 for k in range(math.floor(low * 2) + 1, math.floor((self.part + soon) * 2) + 1)]
            if not self.told and low < 0:
                passed = [k % 2 for k in range(0, math.floor((self.part + soon) * 2) + 1)]
            self.told = True
        if self.fade is not None:
            t0 = self.gone / self.fade
            self.gone += by
            over = self.fade - self.gone <= SOON
            t1 = F(1) if over else self.gone / self.fade
            whole = lambda t: sum(n * t ** (k + 1) / (k + 1) for k, n in enumerate(fade.LEFT))
            self.way += self.slip * self.fade * (whole(t1) - whole(t0))
            if over:
                self.fade = None
        return passed


def f64(word):
    return struct.unpack("<d", struct.pack("<q", int(word)))[0]


def main():
    folder = pathlib.Path(sys.argv[1])
    file = File(folder / "play.glb")
    joints = file.doc["skins"][0]["joints"]
    names = [file.doc["nodes"][j].get("name") for j in joints]
    rest = [[D(float(x)) for x in file.doc["nodes"][j].get("translation", [0, 0, 0])] for j in joints]
    moves = {m["name"]: Movement(file, m, joints) for m in file.doc["animations"]}
    walk, run, wave = ((moves[n], F(1), STRIDES.get(n)) for n in ("walk", "run", "wave"))
    half = [(walk[0], F(1, 2), walk[2]), (run[0], F(1, 2), run[2])]
    me, arm = Play(rest), names.index("right upper arm")
    me.told = False
    me.now = [walk]
    marks, seen, at, worst, place, count = [], [], None, 0.0, 0.0, 0
    lines = [line.split() for line in (folder / "play.txt").read_text().splitlines()]
    told = {}
    for line in lines:
        if line[0] == "mark":
            marks.append((int(line[1]), bytes.fromhex(line[2]).decode()))
        elif line[0] == "at":
            at = told.setdefault(int(line[1]), ([f64(x) for x in line[2:]], []))
        else:
            at[1].append([f64(x) for x in line[1:]])
    for i in range(1, 361):
        for k in me.tick(F(1, 60)):
            seen.append((i, ["left foot", "right foot"][k]))
        if i in told:
            pose = me.shown()
            waves = F(i - 60, 20) if 60 < i <= 80 else F(1) if 80 < i <= 240 else F(260 - i, 20) if 240 < i <= 260 else F(0)
            if waves > 0:
                other = wave[0].pose(F(i, 60) / wave[0].long % 1, rest)
                over = other if waves == 1 else mixed([pose, other], [dec(1 - waves), dec(waves)])
                pose = pose[:arm] + over[arm:]
            for (v, m, s), row in zip(pose, told[i][1]):
                q = mix.quaternion(m)
                long = math.sqrt(sum(x * x for x in row[3:7])) * (1 if row[6] >= 0 else -1)
                mine = [float(x) for x in v + q + s]
                theirs = row[:3] + [x / long for x in row[3:7]] + row[7:]
                worst = max([worst] + [abs(a - b) for a, b in zip(mine, theirs)])
                count += 10
            way = float(me.way)
            due = [1 + way * 0.5, 0, 2 + way * math.sqrt(3) / 2, 30]
            place = max([place] + [abs(a - b) for a, b in zip(due, told[i][0])])
        if i == 96:
            me.go([run], F(0.4), True)
        if i == 190:
            me.go(half, F(0.3), True)
        if i == 200:
            me.go([run], F(0.2), True)
        if i == 300:
            me.go([], F(0.5), False)
    assert seen == marks, f"the feet: {seen} and not {marks}"
    assert len(told) == 72 and len(joints) == 21, "all of it"
    print(f"a person who walks, runs and waves, played a second time from the file: {count} numbers of 72 poses are off by {worst:.1e} at most,",
          f"the place by {place:.1e} m, and all {len(marks)} feet come down in the same ticks")
    # What soorat gives between two soft keys may be off by a step of f32 (tests/curve.tcyr), and a fade makes more of it.
    return worst > 2e-7 or place > 1e-13


if __name__ == "__main__":
    sys.exit(int(main()))
