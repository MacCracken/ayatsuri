#!/usr/bin/env python3
"""judge.py: is the order of the rows in a table of poses right?

Reads tables that poses.cyr wrote, and shares no code with it or with katachi. It draws each picture of the rider with
the cart twice from random places where the viewer may stand: once with a depth buffer, and once by painting the rows
one over the other, as mine-cart does. Wherever the two show surfaces at different distances, the order is wrong.

    python3 judge.py build/elf/build/poses-5.table build/elf/build/poses-24.table
"""
import random
import re
import sys

import numpy as np

WIDE, HIGH, ZOOM = 160, 120, 260.0


def read(path):
    """The constants and the rows of a table."""
    text = open(path).read()
    consts = {k: int(v) for k, v in re.findall(r"const CART_(\w+) = (-?\d+);", text)}
    body = text[text.index("{") + 1:text.rindex("}")]
    rows = np.array([int(x) for x in re.findall(r"-?\d+", body)]).reshape(-1, 16)
    return consts, rows


def draw(rows, eye, paint):
    """The distance that each pixel shows. Rows that face away are left out."""
    seen = np.full((HIGH, WIDE), np.inf)
    corners = rows[:, 1:].reshape(-1, 3, 5)[:, :, :3] - eye
    for c in corners:
        # Straight lines through the eye stay straight when the picture is moved so that it looks at the origin.
        x = WIDE / 2 + ZOOM * (c[:, 0] / c[:, 2] + eye[0] / -eye[2])
        y = HIGH / 2 + ZOOM * (c[:, 1] / c[:, 2] + eye[1] / -eye[2])
        area = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if area >= 0:
            continue
        left, right = int(max(x.min(), 0)), int(min(x.max() + 1, WIDE))
        top, low = int(max(y.min(), 0)), int(min(y.max() + 1, HIGH))
        if left >= right or top >= low:
            continue
        px, py = np.meshgrid(np.arange(left, right) + 0.5, np.arange(top, low) + 0.5)
        a = ((x[1] - px) * (y[2] - py) - (x[2] - px) * (y[1] - py)) / area
        b = ((x[2] - px) * (y[0] - py) - (x[0] - px) * (y[2] - py)) / area
        g = 1 - a - b
        inside = (a >= 0) & (b >= 0) & (g >= 0)
        with np.errstate(divide="ignore"):
            z = 1 / (a / c[0, 2] + b / c[1, 2] + g / c[2, 2])
        part = seen[top:low, left:right]
        take = inside if paint else inside & (z < part)
        part[take] = z[take]
    return seen


def judge(path, rounds, backwards=False):
    """How many pixels show the wrong surface, and how many show any."""
    consts, rows = read(path)
    always = [consts["PART_TUB"], consts["PART_CRATE"]]
    poses = sorted(set(rows[:, 0]) - set(always))
    wrong = shown = 0
    for pose in poses:
        those = rows[np.isin(rows[:, 0], always + [pose])]
        for _ in range(rounds):
            eye = np.array([random.uniform(-consts["SIDE"], consts["SIDE"]),
                            random.uniform(consts["TOP"], consts["BOTTOM"]), -consts["DISTANCE"]])
            truth = draw(those, eye, False)
            painted = draw(those[::-1] if backwards else those, eye, True)
            hit = np.isfinite(truth)
            shown += hit.sum()
            wrong += (np.abs(painted[hit] - truth[hit]) > truth[hit] * 0.001).sum()
    return len(poses), wrong, shown


def main():
    random.seed(1)
    bad = False
    for path in sys.argv[1:]:
        poses, wrong, shown = judge(path, 20)
        _, control, _ = judge(path, 1, backwards=True)
        name = path.split("/")[-1]
        print(f"{name}: {poses} riders from 20 places each, {wrong} pixels wrong"
              + ("" if control > 100 else "; but backwards it looks right as well, so this proves nothing"))
        print(f"{name}: {shown} pixels looked at, {control} wrong when painted backwards", file=sys.stderr)
        bad = bad or wrong > 0 or control <= 100
    return bad


if __name__ == "__main__":
    sys.exit(int(main()))
