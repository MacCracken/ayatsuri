#!/usr/bin/env python3
"""judge.py: do the files of tests/files.cyr say what the model says, and do they bend as it does?

It reads each file by the words of the glTF 2.0 specification and nothing else, and shares no code with the library. For
every <name>.glb in a folder it looks at:

- everything that katachi wrote: the places, normals, texture places and triangles of <name>.plain.glb are all there,
  with the same bytes, and so are its names and materials;
- every vertex of the file: which vertex of the mesh it is, is found by its face (docs/architecture/001), and it has to
  have that one's bones and weights;
- every bone: its name, its parent, and the matrix that takes its place at rest off;
- every movement: its name and length; and with the skin bent by it at ten times (3.7.3, 3.11 and appendix C), how far
  each vertex is from where ayatsuri_bend puts it. It may be as far as the rounding to f32 allows for that vertex
  (`allowed`), and in the tube, which is a metre long, 1e-7 m;
- <name>.sampled.glb, the same with straight keys only: at each of them it has what the file itself gives, and between two
  it is no farther from that than a straight way is from such a curve.

    python3 tests/reference/judge.py build/gates/files/elf
"""
import json
import pathlib
import struct
import sys

import numpy as np

KINDS = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
REST = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1], "scale": [1, 1, 1]}


class File:
    """A binary glTF file (4.4 of the specification)."""

    def __init__(self, path):
        raw = path.read_bytes()
        magic, version, length = struct.unpack("<III", raw[:12])
        assert (magic, version, length) == (0x46546C67, 2, len(raw)), "the header"
        size, kind = struct.unpack("<II", raw[12:20])
        assert kind == 0x4E4F534A and size % 4 == 0, "the JSON chunk"
        self.doc = json.loads(raw[20:20 + size])
        many, kind = struct.unpack("<II", raw[20 + size:28 + size])
        end = 28 + size + many
        assert kind == 0x004E4942 and many % 4 == 0 and end <= length, "the binary chunk"
        self.data = raw[28 + size:end]
        while end < length:                                            # others may follow, which nobody has to know (4.4.3)
            more, kind = struct.unpack("<II", raw[end:end + 8])
            assert more % 4 == 0 and kind not in (0x4E4F534A, 0x004E4942), "a chunk behind the binary one"
            end += 8 + more
        assert end == length, "the end of the file"
        assert len(self.doc["buffers"]) == 1 and many - 3 <= self.doc["buffers"][0]["byteLength"] <= many, "the buffer"

    def numbers(self, i):
        """Accessor i, a row for each element (3.6.2)."""
        a = self.doc["accessors"][i]
        v = self.doc["bufferViews"][a["bufferView"]]
        kind, width = np.dtype(KINDS[a["componentType"]]), WIDTHS[a["type"]]
        stride = v.get("byteStride", kind.itemsize * width)
        at = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        assert (a["count"] - 1) * stride + kind.itemsize * width <= v["byteLength"], "an accessor that leaves its view"
        rows = np.ndarray((a["count"], width), kind, self.data, at, (stride, kind.itemsize))
        for name, best in (("min", rows.min(0)), ("max", rows.max(0))):
            assert name not in a or np.array_equal(np.array(a[name], kind), best), f"the {name} of an accessor"
        return rows


def f64(word):
    return struct.unpack("<d", struct.pack("<q", int(word)))[0]


def told(path):
    """What the model says, from the text beside the file."""
    parts, bones, clips = [], [], []
    for line in path.read_text().splitlines():
        what, *rest = line.split()
        if what == "part":
            parts.append(([], []))
        elif what == "v":
            parts[-1][0].append(([f64(x) for x in rest[:3]], [(int(b), f64(w)) for b, w in zip(rest[3::2], rest[4::2])]))
        elif what == "f":
            parts[-1][1].append((int(rest[0]), [int(v) for v in rest[1:]]))
        elif what == "bone":
            bones.append((int(rest[0]), [f64(x) for x in rest[1:4]], bytes.fromhex(rest[4]).decode()))
        elif what == "clip":
            clips.append((f64(rest[0]), bytes.fromhex(rest[1]).decode(), []))
        elif what == "at":
            clips[-1][2].append((f64(rest[0]), []))
        elif what == "p":
            clips[-1][2][-1][1].append([f64(x) for x in rest])
    return parts, bones, clips


def between(at, keys, how, time, turns, straight=False):
    """What a sampler gives at a time (3.11 and appendix C). With `straight` a turn is mixed as Blender does it, number by
    number, and not evenly along its arc."""
    n = len(at)
    if how == "CUBICSPLINE":
        assert len(keys) == 3 * n, "three rows for each key"
    else:
        assert len(keys) == n, "a row for each key"
    value = keys[1::3] if how == "CUBICSPLINE" else keys
    if time <= at[0] or time >= at[-1]:
        v = value[0] if time <= at[0] else value[-1]
    else:
        k = int(np.searchsorted(at, time, "right")) - 1
        span = at[k + 1] - at[k]
        t = (time - at[k]) / span
        a, b = value[k], value[k + 1]
        if how == "STEP":
            v = a
        elif how == "CUBICSPLINE":
            leave, reach = keys[3 * k + 2], keys[3 * k + 3]
            v = ((2 * t ** 3 - 3 * t ** 2 + 1) * a + span * (t ** 3 - 2 * t ** 2 + t) * leave
                 + (-2 * t ** 3 + 3 * t ** 2) * b + span * (t ** 3 - t ** 2) * reach)
        elif turns:
            d = float(a @ b)
            b, d = (-b, -d) if d < 0 else (b, d)
            angle = np.arctan2(np.linalg.norm(a - b) * np.linalg.norm(a + b) / 2, d)
            v = a if angle == 0 else (np.sin((1 - t) * angle) * a + np.sin(t * angle) * b) / np.sin(angle)
            v = (1 - t) * a + t * b if straight else v
        else:
            v = (1 - t) * a + t * b
    return v / np.linalg.norm(v) if turns else v


def matrix(change):
    """A node's own transform: first sized, then turned, then moved (3.5.3)."""
    x, y, z, w = change["rotation"]
    m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * change["scale"]
    m[:3, 3] = change["translation"]
    return m


def samplers_of(file, move):
    """The samplers of a movement: times, rows and the way between them."""
    return [(file.numbers(s["input"])[:, 0].astype(float), file.numbers(s["output"]).astype(float),
             s.get("interpolation", "LINEAR")) for s in move["samplers"]]


def posed(doc, above, move, samplers, time, straight=False):
    """Every node's own change at a time of a movement, and where that puts it in the world."""
    change = [{k: node.get(k, v) for k, v in REST.items()} for node in doc["nodes"]]
    for channel in move["channels"]:
        node, what = channel["target"]["node"], channel["target"]["path"]
        change[node][what] = between(*samplers[channel["sampler"]], time, what == "rotation", straight)
    world = {}

    def of(i):
        if i not in world:
            world[i] = of(above[i]) @ matrix(change[i]) if i in above else matrix(change[i])
        return world[i]

    for i in range(len(doc["nodes"])):
        of(i)
    return change, world


def skinned(points, which, weights, skin):
    """The points where their bones take them (3.7.3.3)."""
    full = np.concatenate([points, np.ones((len(points), 1))], axis=1)
    return np.einsum("vb,vbij,vj->vi", weights, skin[which], full)[:, :3]


def allowed(joints, above, world, change, binds, points, which, weights, got):
    """How far rounding to f32 can move each vertex, to the first order and with a hundredth more for the rest.

    The file has the places at rest and the weights in f32, each off by half a step at most. Between two keys soorat's
    numbers are f32 as well, and off by a step of the largest key at most (tests/curve.tcyr). With four numbers of a
    quaternion off by 2^-24 each, a turn is off by 2^-22 radians. That moves a vertex by as much as it is away from the
    joint, for every bone from its own up to the root.
    """
    full = np.concatenate([points, np.ones((len(points), 1))], axis=1)
    far = np.zeros((len(joints), len(points)))
    there = np.zeros((len(joints), len(points), 3))
    for k, j in enumerate(joints):
        used = ((which == k) & (weights > 0)).any(1)
        if not used.any():
            continue
        skin = world[j] @ binds[k]
        there[k] = (full @ skin.T)[:, :3]
        off = 2.0 ** -24 * np.linalg.norm(points, axis=1) * np.linalg.norm(skin[:3, :3], 2)
        b = j
        while b is not None:
            over = np.eye(4) if above.get(b) is None else world[above[b]]
            here = np.linalg.solve(over, np.concatenate([there[k], np.ones((len(points), 1))], axis=1).T).T[:, :3]
            way = np.array(change[b]["translation"])
            arm = np.linalg.norm(here - way, axis=1)
            off = off + np.linalg.norm(over[:3, :3], 2) * ((2.0 ** -22 + 2.0 ** -23) * arm + 2.0 ** -23 * np.linalg.norm(way))
            b = above.get(b)
        far[k] = off
    rows = np.arange(len(points))[:, None]
    turned = np.sum(weights * far[which, rows], axis=1)
    mixed = np.sum((weights > 0) * 2.0 ** -25 * np.linalg.norm(there[which, rows] - got[:, None, :], axis=2), axis=1)
    return 1.01 * (turned + mixed)


def same_as_katachi(file, plain):
    """All that katachi wrote is in the file, unchanged."""
    a, b = file.doc, plain.doc
    for key in ("asset", "scene", "materials", "textures", "images"):
        assert a.get(key) == b.get(key), key
    n = len(b["nodes"])
    assert [{k: v for k, v in x.items() if k != "skin"} for x in a["nodes"][:n]] == b["nodes"], "the nodes of the parts"
    assert a["scenes"][0]["nodes"][:-1] == b["scenes"][0]["nodes"], "the scene"
    assert [m["name"] for m in a["meshes"]] == [m["name"] for m in b["meshes"]], "the names of the parts"
    for x, y in zip(a["meshes"], b["meshes"]):
        assert len(x["primitives"]) == len(y["primitives"])
        for p, q in zip(x["primitives"], y["primitives"]):
            assert p["material"] == q["material"] and set(p["attributes"]) - set(q["attributes"]) == {"JOINTS_0", "WEIGHTS_0"}
            for i, j in [(p["attributes"][k], q["attributes"][k]) for k in q["attributes"]] + [(p["indices"], q["indices"])]:
                assert file.numbers(i).tobytes() == plain.numbers(j).tobytes(), "the numbers of a part"


def owners(points, triangles, vertices, faces):
    """The mesh's vertex of each vertex of a primitive, whose triangles come face by face, n - 2 for n corners."""
    who = [None] * len(points)
    at = 0
    for corners in faces:
        for point in triangles[at:at + 3 * (len(corners) - 2)]:
            found = [v for v in corners if np.array_equal(np.array(vertices[v][0], "<f4"), points[point])]
            assert len(found) == 1 and who[point] in (None, found[0]), "a vertex that can't be told by its face"
            who[point] = found[0]
        at += 3 * (len(corners) - 2)
    assert at == len(triangles) and None not in who, "triangles without a face"
    return who


def sampled_well(file, other):
    """A file with straight keys against the one it stands for: how many keys it has, and how near it comes between two
    keys to the farthest that a straight way may be from the curve, h^2 / 8 times the curve's largest second derivative."""
    assert {k: v for k, v in file.doc.items() if k not in ("animations", "accessors", "bufferViews", "buffers")} == \
        {k: v for k, v in other.doc.items() if k not in ("animations", "accessors", "bufferViews", "buffers")}
    many, share = 0, 0.0
    for a, b in zip(file.doc.get("animations", []), other.doc.get("animations", []), strict=True):
        assert a["name"] == b["name"] and a["channels"] == b["channels"], "what is moved"
        for (at, keys, how), (when, rows, way), c in zip(samplers_of(file, a), samplers_of(other, b), a["channels"], strict=True):
            turns = c["target"]["path"] == "rotation"
            many += len(when)
            assert way == "LINEAR" or way == how == "STEP", "a way that isn't straight"
            assert when[0] == at[0] and when[-1] == at[-1] and (np.diff(when) > 0).all(), "the times"
            twins = [k for k in range(len(at) - 1) if at[k + 1] - at[k] < 1e-5]
            assert set(at) - set(at[twins]) <= set(when), "a key of its own that is missing"
            large = np.abs(keys).max()
            for t, row in zip(when, rows):
                want = between(at, keys, how, t, turns)
                want = -want if turns and want @ row < 0 else want
                assert np.abs(want - row).max() <= 2.0 ** -23 * large, "the value of a key"
            if way == "STEP" or np.array_equal(at, when):
                continue
            assert np.diff(when).max() < 1 / 60 + 0.0021, "a gap between two keys"
            value, d = keys[1::3] if how == "CUBICSPLINE" else keys, np.diff(at)
            for u, v in zip(when, when[1:]):
                k = int(np.searchsorted(at, u, "right")) - 1
                if v > at[k + 1]:                                                # the jump at the end of a held key
                    assert v - u < 0.0011, "a jump that takes long"
                    continue
                bend = first = 0.0
                if how == "CUBICSPLINE":
                    leave, reach, rise = keys[3 * k + 2], keys[3 * k + 3], (value[k + 1] - value[k]) / d[k]
                    bend = max(np.linalg.norm((6 * rise - 4 * leave - 2 * reach) / d[k]),
                               np.linalg.norm((-6 * rise + 2 * leave + 4 * reach) / d[k]))
                    first = 1.5 * np.linalg.norm(rise) + np.linalg.norm(leave) + np.linalg.norm(reach)
                    if turns:                                                    # of the curve made to length 1
                        least = min(np.linalg.norm(between(at, keys, how, u + (v - u) * s / 4, False)) for s in range(5)) * 0.99
                        bend = bend / least + 3 * (first / least) ** 2
                elif turns:
                    bend = (np.arccos(min(abs(value[k] @ value[k + 1]), 1)) / d[k]) ** 2
                middle = between(at, keys, how, (u + v) / 2, turns)
                straight = between(when, rows, way, (u + v) / 2, turns)
                off = min(np.linalg.norm(middle - straight), np.linalg.norm(middle + straight) if turns else np.inf)
                may = (v - u) ** 2 / 8 * bend + 2.0 ** -21 * large
                assert off <= may, "a way between two keys"
                share = max(share, off / may)
    return many, share


def judge(path):
    """One file: how many vertices, bones and movements it has; the largest distance of a vertex from where the model puts
    it, in metres and as a part of what is allowed; and how far vertices of the lips are apart."""
    file, plain = File(path), File(path.with_name(path.name[:-4] + ".plain.glb"))
    parts, bones, clips = told(path.with_suffix(".txt"))
    doc = file.doc
    same_as_katachi(file, plain)

    # The bones: nodes behind those of the parts, one skin with all of them in their order, one root in the scene.
    first = len(parts)
    assert len(doc["skins"]) == 1 and all(n["skin"] == 0 for n in doc["nodes"][:first]), "a skin for every part"
    joints = doc["skins"][0]["joints"]
    assert joints == list(range(first, first + len(bones))), "the bones of the skin"
    above = {c: i for i, n in enumerate(doc["nodes"]) for c in n.get("children", [])}
    roots = [i for i, b in enumerate(bones) if b[0] == 0]
    assert len(doc["nodes"]) == first + len(bones) + (len(roots) > 1), "a node above several roots, and no other"
    root = doc["scenes"][0]["nodes"][-1]
    assert root == (first + roots[0] if len(roots) == 1 else len(doc["nodes"]) - 1), "the root"
    binds = file.numbers(doc["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
    for i, (parent, place, name) in enumerate(bones):
        assert doc["nodes"][joints[i]]["name"] == name, "the name of a bone"
        assert above.get(joints[i]) == (joints[parent - 1] if parent else (root if len(roots) > 1 else None)), "a parent"
        want = np.eye(4)
        want[:3, 3] = [-x for x in place]
        assert np.array_equal(binds[i], want), "the matrix that takes a bone's place off"

    # Every vertex: whose it is, and that one's bones and weights.
    pieces = []
    before = 0
    for (vertices, faces), mesh in zip(parts, doc["meshes"]):
        order = list(dict.fromkeys(m for m, _ in faces))
        assert len(order) == len(mesh["primitives"]), "a primitive for each material"
        for material, primitive in zip(order, mesh["primitives"]):
            have = primitive["attributes"]
            points = file.numbers(have["POSITION"])
            who = owners(points, file.numbers(primitive["indices"])[:, 0], vertices, [f for m, f in faces if m == material])
            which, weights = file.numbers(have["JOINTS_0"]), file.numbers(have["WEIGHTS_0"])
            for i, v in enumerate(who):
                hold = vertices[v][1] + [(1, 0.0)] * (4 - len(vertices[v][1]))
                assert [b - 1 for b, _ in hold] == list(which[i]), "the bones of a vertex"
                assert np.array_equal(np.array([w for _, w in hold], "<f4"), weights[i]), "the weights of a vertex"
            pieces.append((points.astype(float), which, weights.astype(float), np.array(who) + before))
        before += len(vertices)

    # Every movement, by a reader of its own.
    moves = doc.get("animations", [])
    assert [m["name"] for m in moves] == [name for _, name, _ in clips], "the names of the movements"
    worst = 0.0
    share = 0.0
    apart = 0
    for move, (length, _, times) in zip(moves, clips):
        samplers = samplers_of(file, move)
        assert max(at[-1] for at, _, _ in samplers) == length and all((np.diff(at) > 0).all() for at, _, _ in samplers)
        for time, places in times:
            change, world = posed(doc, above, move, samplers, time)
            skin = np.array([world[j] @ b for j, b in zip(joints, binds)])
            places = np.array(places)
            for points, which, weights, who in pieces:
                got = skinned(points, which, weights, skin)
                off = np.abs(got - places[who]).max(1)
                worst = max(worst, float(off.max()))
                may = allowed(joints, above, world, change, binds, points, which, weights, got)
                share = max(share, float((off / np.maximum(may, 1e-30)).max()))
                if path.stem == "lips":                          # vertices that were in one place: how far they are apart
                    apart = max(apart, *(np.linalg.norm(got[i] - got[k]) for i in range(len(got)) for k in range(i)
                                         if np.array_equal(points[i], points[k])))
    return sum(len(p[0]) for p in pieces), len(bones), len(moves), worst, share, apart


def main():
    files = sorted(p.with_suffix(".glb") for p in pathlib.Path(sys.argv[1]).glob("*.txt"))
    keys = 0
    all_of = [0, 0, 0]
    worst = most = 0.0
    for path in files:
        try:
            *counts, far, share, apart = judge(path)
            more, _ = sampled_well(File(path), File(path.with_name(path.stem + ".sampled.glb")))
            keys += more
        except (AssertionError, KeyError, IndexError, ValueError) as wrong:
            print(f"{path.name}: {type(wrong).__name__} {wrong}")
            return 1
        all_of = [a + b for a, b in zip(all_of, counts)]
        worst, most = max(worst, far), max(most, share)
        print(f"{path.name}: {counts[0]} vertices, {counts[1]} bones, {counts[2]} movements, {far:.1e} m, {share:.2f} of what is allowed",
              file=sys.stderr)
        # The upper lip opens by 30 degrees in 0.25 s, about the hinge at the back, and the front is a metre from that. The
        # fifth of the ten times is 0.2222 s, and the chord of 8/9 of 30 degrees is what the mouth is open then.
        if path.stem == "lips" and abs(apart - 2 * np.sin(np.radians(30 * 8 / 9) / 2)) > 1e-7:
            print(f"the lips are {apart} m apart")
            return 1
        if share > 1 or (path.stem == "tube" and far > 1e-7):
            print(f"{path.name}: a vertex is {far} m from where the model puts it, {share:.2f} times what is allowed")
            return 1
    print(f"{len(files)} files read by the specification alone: {all_of[0]} vertices with the bones and weights of the mesh,"
          f" {all_of[1]} bones, {all_of[2]} movements")
    print(f"bent at ten times of each, no vertex is more than {worst:.1e} m from where the model puts it,"
          f" {most:.2f} of what f32 allows there")
    print(f"with straight keys only: {keys} keys, each with what the file itself gives, and as near between two as they can be")
    return not files


if __name__ == "__main__":
    sys.exit(int(main()))
