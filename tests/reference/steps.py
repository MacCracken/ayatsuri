#!/usr/bin/env python3
"""steps.py: do the feet of a finished file stand still? For horse.glb, which docs/examples/models/horse.cyr writes.

It reads the file as tests/reference/judge.py does, by the words of the glTF 2.0 specification, and plays its movements
while the horse goes ahead. A foot that is down has to stay in one place of the world. When it is down, and how fast the
horse goes, is not asked of the library: it is worked out here from the numbers of the gaits (sharira's, for a horse with
its hips at 1.2 m) and the horse's size.

    python3 tests/reference/steps.py build/gates/files/elf/horse/horse.glb
"""
import math
import pathlib
import sys

import numpy as np

from judge import File, posed, samplers_of

HIP, SHORTER, LOOKS = 1.3, 0.8, 120
FEET = ["left forefoot", "right forefoot", "left hind foot", "right hind foot"]
GAITS = {                                                    # seconds, stride in metres, part on the ground, when each is put down
    "walk": (1.2, 1.8, 0.75, (0.0, 0.5, 0.75, 0.25)),
    "trot": (0.8, 2.5, 0.5, (0.0, 0.5, 0.5, 0.0)),
    "canter": (0.6, 3.5, 0.4, (0.2, 0.4, 0.0, 0.2)),
    "gallop": (0.45, 5.0, 0.3, (0.42, 0.32, 0.12, 0.0)),
}


def main():
    file = File(pathlib.Path(sys.argv[1]))
    nodes = file.doc["nodes"]
    above = {c: i for i, node in enumerate(nodes) for c in node.get("children", [])}
    number = {node.get("name"): i for i, node in enumerate(nodes)}
    moves = {move["name"]: move for move in file.doc["animations"]}
    assert set(moves) == set(GAITS), "the movements are the four gaits"
    worst, low, keys = 0.0, 0.0, []
    for name, (seconds, stride, down, when) in GAITS.items():
        samplers = samplers_of(file, moves[name])
        long = max(at[-1] for at, _, _ in samplers)
        assert abs(long - seconds * math.sqrt(HIP / 1.2)) < 1e-6, "how long a cycle is"
        for at, rows, how in samplers:
            first, last = (rows[1], rows[-2]) if how == "CUBICSPLINE" else (rows[0], rows[-1])
            assert at[0] == 0 and at[-1] == long and np.array_equal(first, last), "the end is the beginning"
        speed = stride * SHORTER * HIP / 1.2 / long
        for foot, begins in zip(FEET, when):
            start = None
            for k in range(LOOKS):
                part = (k + 0.5) / LOOKS
                time = (begins + down * part) * long
                _, world = posed(file.doc, above, moves[name], samplers, time % long)
                at = world[number[foot]][:3, 3] + [0, 0, speed * time]           # the horse goes along Z
                start = at if start is None else start
                worst = max(worst, float(np.linalg.norm(at - start)))
                time = (begins + down + (1 - down) * part) * long
                _, world = posed(file.doc, above, moves[name], samplers, time % long)
                low = min(low, float(world[number[foot]][1, 3]) - 0.15 * HIP)
        keys.append(max(len(at) for at, _, _ in samplers))
    print(f"a horse in four gaits, read from its file: a foot that is down moves by {worst * 1000:.2f} mm at most,",
          f"one in the air is {abs(low) * 1000:.2f} mm under the ground at most, and a cycle has {min(keys)} to {max(keys)} keys")
    return worst > 0.001 or low < -0.00065


if __name__ == "__main__":
    sys.exit(int(main()))
