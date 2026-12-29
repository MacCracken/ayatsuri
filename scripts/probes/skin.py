#!/usr/bin/env python3
"""skin.py: do the two files of bones.cyr bend as they should?

Reads each file by the words of the glTF 2.0 specification and nothing else, takes the movement at a time between two
keys, bends the tube, and compares it with what geometry says: above the joint, half a metre up, a point (x, y, z) goes to
(x, 1/2 + (y - 1/2) cos a - z sin a, (y - 1/2) sin a + z cos a), below it nothing moves, and in between a point is where its
weight puts it on the way from the one to the other. The weight is (y - 0.4) / 0.2 there.

    python3 skin.py build/elf/build/bones-carried.glb build/elf/build/bones-found.glb
"""
import json
import struct
import sys

import numpy as np

KINDS = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def accessor(doc, data, i):
    """The numbers of accessor i, a row for each element."""
    a = doc["accessors"][i]
    v = doc["bufferViews"][a["bufferView"]]
    kind, width = np.dtype(KINDS[a["componentType"]]), WIDTHS[a["type"]]
    stride = v.get("byteStride", kind.itemsize * width)
    at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.array([np.frombuffer(data, kind, width, at + k * stride) for k in range(a["count"])])


def matrix(node, turn=None):
    """A node's own transform."""
    x, y, z, w = turn if turn is not None else node.get("rotation", [0, 0, 0, 1])
    m = np.eye(4)
    m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                 [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                 [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    m[:3, 3] = node.get("translation", [0, 0, 0])
    return m


def slerp(a, b, s):
    """The turn between two keys, 3.11 and appendix C of the specification."""
    d = a @ b
    if d < 0:
        b, d = -b, -d
    angle = np.arccos(min(d, 1))
    if angle < 1e-6:
        return a
    return (np.sin((1 - s) * angle) * a + np.sin(s * angle) * b) / np.sin(angle)


def bend(path, time):
    """The points of the only mesh at rest and at a time of the first movement."""
    raw = open(path, "rb").read()
    size = struct.unpack("<I", raw[12:16])[0]
    doc, data = json.loads(raw[20:20 + size]), raw[28 + size:]
    turns = {}
    for channel in doc["animations"][0]["channels"]:
        sampler = doc["animations"][0]["samplers"][channel["sampler"]]
        at, keys = accessor(doc, data, sampler["input"])[:, 0], accessor(doc, data, sampler["output"]).astype(float)
        k = max(int(np.searchsorted(at, time, "right")) - 1, 0)
        turns[channel["target"]["node"]] = slerp(keys[k], keys[k + 1], (time - at[k]) / (at[k + 1] - at[k]))
    above = {c: i for i, n in enumerate(doc["nodes"]) for c in n.get("children", [])}

    def world(i):
        m = matrix(doc["nodes"][i], turns.get(i))
        return world(above[i]) @ m if i in above else m

    node = next(n for n in doc["nodes"] if "skin" in n)
    skin = doc["skins"][node["skin"]]
    binds = accessor(doc, data, skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    bones = np.array([world(j) @ b for j, b in zip(skin["joints"], binds)])
    attributes = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
    rest = accessor(doc, data, attributes["POSITION"]).astype(float)
    which, weights = accessor(doc, data, attributes["JOINTS_0"]), accessor(doc, data, attributes["WEIGHTS_0"])
    full = np.concatenate([rest, np.ones((len(rest), 1))], axis=1)
    return rest, np.einsum("vb,vbij,vj->vi", weights, bones[which], full)[:, :3]


def main():
    worst = []
    for path in sys.argv[1:]:
        far = 0
        for time in (0.0, 0.125, 0.25, 0.5, 0.75):
            angle = np.radians(90 * (2 * time if time <= 0.5 else 2 - 2 * time))
            rest, got = bend(path, time)
            x, y, z = rest.T
            turned = np.stack([x, 0.5 + (y - 0.5) * np.cos(angle) - z * np.sin(angle),
                               (y - 0.5) * np.sin(angle) + z * np.cos(angle)], axis=1)
            part = np.clip((y - 0.4) / 0.2, 0, 1)[:, None]
            far = max(far, np.abs(got - (rest + part * (turned - rest))).max())
        worst.append(far)
        print(f"{path.split('/')[-1]}: {len(rest)} vertices, at five times"
              f" {'within a ten-thousandth of a millimetre' if far < 1e-7 else f'{far:.1e} m'} of where geometry says")
        print(f"{path}: {far:.1e} m", file=sys.stderr)
    return max(worst) >= 1e-7


if __name__ == "__main__":
    sys.exit(int(main()))
