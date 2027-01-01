#!/usr/bin/env python3
"""hair.py: does a file have the hair that its list of steps says?

It combs a head for a second time, in Python and by the words of src/comb.cyr alone, from the list as TOML (<name>.toml)
and the bare mesh (<name>.txt, whose form is at the head of tests/written.cyr), and compares every strand with what lies in
the chunk "HAIR" of <name>.glb, which it reads by the words of src/tress.cyr. No code is shared with the library. It also
looks whether every root lies on a triangle of the mesh, with the bones and weights that this has.

    python3 tests/reference/hair.py build/gates/files/elf/loose/loose
"""
import struct
import sys
import tomllib

import numpy as np


def f64(word):
    return struct.unpack("<d", struct.pack("<q", int(word)))[0]


def unit(x):
    long = np.linalg.norm(x, axis=-1, keepdims=True)
    return x / np.where(long > 0, long, 1)


def mesh(path):
    """The first part: places, bones and weights of the vertices, and the faces."""
    places, holds, faces = [], [], []
    for line in open(path):
        what, *rest = line.split()
        if what == "v":
            places.append([f64(x) for x in rest[:3]])
            holds.append({int(b) - 1: f64(w) for b, w in zip(rest[3::2], rest[4::2])})
        elif what == "f":
            faces.append([int(v) for v in rest[1:]])
        elif what == "bone" or what == "part" and places:
            break
    return np.array(places), holds, faces


def chunk(path):
    """The heads of hair of a file: name, strands, links, and the numbers of roots and places."""
    raw = open(path, "rb").read()
    at, heads = 12, []
    while at < len(raw):
        size, kind = struct.unpack("<II", raw[at:at + 8])
        block = raw[at + 8:at + 8 + size]
        at += 8 + size
        if kind != 0x52494148:
            continue
        form, many = struct.unpack("<II", block[:8])
        assert form == 1, "the form of the chunk"
        p = 8
        for _ in range(many):
            size, long = struct.unpack("<II", block[p:p + 8])
            name = block[p + 8:p + 8 + long].decode()
            q = p + 8 + (long + 3) // 4 * 4
            strands, links = struct.unpack("<II", block[q:q + 8])
            roots = np.frombuffer(block, np.dtype([("corner", [("at", "<f4", 3), ("joints", "u1", 4), ("weights", "<f4", 4)], 3),
                                                   ("on", "<f4", 2)]), strands, q + 8)
            places = np.frombuffer(block, "<f4", 3 * strands * (links + 1), q + 8 + 104 * strands)
            heads.append((name, strands, links, roots, places.reshape(strands, links + 1, 3).astype(float)))
            p += 4 + size
        assert p == len(block), "the end of the chunk"
    assert at == len(raw), "the end of the file"
    return heads


def cut(x, face):
    """The triangles of a face, as katachi cuts it: one of four corners along the shorter diagonal that lies inside."""
    first = 0
    if len(face) == 4:
        a, b, c, d = (x[v] for v in face)
        whole = np.cross(b - a, c - a) + np.cross(c - a, d - a)
        one = np.cross(b - a, c - a) @ whole > 0 and np.cross(c - a, d - a) @ whole > 0
        two = np.cross(c - b, d - b) @ whole > 0 and np.cross(d - b, a - b) @ whole > 0
        first = int((a - c) @ (a - c) > (b - d) @ (b - d)) if one and two else int(not one)
    around = face[first:] + face[:first]
    return [(around[0], around[i], around[i + 1]) for i in range(1, len(around) - 1)]


def on_face(x, face, u, v):
    a, b, c = x[face[0]], x[face[1]], x[face[-1]]
    return a + u * (b - a) + v * (c - a)


def in_triangle(p, a, b, c):
    """How much of the three corners p is, in their plane."""
    (u, v), *_ = np.linalg.lstsq(np.stack([b - a, c - a], 1), p - a, rcond=None)
    return np.array([1 - u - v, u, v])


def nearest(p, a, b, c):
    """For places p and some triangles for each: how much of each corner the nearest place of each is, and how far that is,
    squared. The best of the three sides, and of the inside where p lies above it."""
    ab, ac, n = b - a, c - a, np.cross(b - a, c - a)
    best = np.full(a.shape[:2], np.inf)
    share = np.zeros(a.shape)

    def take(s, where=True):
        nonlocal best
        d = s[..., :1] * a + s[..., 1:2] * b + s[..., 2:] * c - p[:, None]
        far = np.where(where, (d * d).sum(-1), np.inf)
        less = far < best
        best = np.where(less, far, best)
        share[less] = s[less]

    for i, (one, two) in enumerate(((a, b), (b, c), (c, a))):
        way = two - one
        t = np.clip(((p[:, None] - one) * way).sum(-1) / (way * way).sum(-1), 0, 1)
        s = np.zeros_like(share)
        s[..., i], s[..., (i + 1) % 3] = 1 - t, t
        take(s)
    w = p[:, None] - a
    nn = (n * n).sum(-1)
    v = (np.cross(w, ac) * n).sum(-1) / nn
    t = (np.cross(ab, w) * n).sum(-1) / nn
    take(np.stack([1 - v - t, v, t], -1), (v >= 0) & (t >= 0) & (v + t <= 1))
    return share, best


class Skin:
    """The mesh, with normals by N. Max, and how far off it a place is."""

    def __init__(self, x, faces):
        self.x = x
        self.n = np.zeros_like(x)
        for f in faces:
            for i, v in enumerate(f):
                a, b = x[f[(i + 1) % len(f)]] - x[v], x[f[i - 1]] - x[v]
                self.n[v] += np.cross(a, b) / ((a @ a) * (b @ b))
        self.n = unit(self.n)
        t = np.array([t for f in faces for t in cut(x, f)])
        self.t = t[x[t][..., 1].max(1) > 1.2]                              # hair gets nowhere near to the legs
        self.middle = x[self.t].mean(1)
        self.reach = np.linalg.norm(x[self.t] - self.middle[:, None], axis=2).max(1)

    def off(self, p):
        """How far off the places p are, and which way is away."""
        far = np.sqrt(((p[:, None] - self.middle) ** 2).sum(-1))
        near = far - self.reach <= (far + self.reach).min(1, keepdims=True)                      # only these can be it
        few = np.argsort(~near, axis=1, kind="stable")[:, :near.sum(1).max()]
        x = self.x[self.t[few]]
        share, far = nearest(p, x[:, :, 0], x[:, :, 1], x[:, :, 2])
        k = np.arange(len(p))
        i = far.argmin(1)
        on = (share[k, i][..., None] * x[k, i]).sum(1)
        out = (share[k, i][..., None] * self.n[self.t[few[k, i]]]).sum(1)
        way = p - on
        long = np.linalg.norm(way, axis=1)
        side = np.where((way * out).sum(1) >= 0, 1.0, -1.0)
        away = np.where(long[:, None] > 1e-9, unit(way) * side[:, None], unit(out))
        return np.where(long > 1e-9, long * side, 0), away


def sow(x, faces, grows, strands):
    """Where strands grow: the vertices of the triangle and the shares of its corners."""
    t = [one for f in dict.fromkeys(grows) for one in cut(x, faces[f])]
    area = np.cumsum([np.linalg.norm(np.cross(x[b] - x[a], x[c] - x[a])) / 2 for a, b, c in t])
    many = 8 * strands
    i = np.arange(many)
    which = np.minimum(np.searchsorted(area, area[-1] * (i + 0.5) / many), len(t) - 1)
    g = np.roots([1, 0, -1, -1]).real.max()                            # g³ = g + 1
    u, v = np.modf(0.5 + i / g)[0], np.modf(0.5 + i / g / g)[0]
    over = u + v > 1
    u, v = np.where(over, 1 - u, u), np.where(over, 1 - v, v)
    t = np.array(t)[which]
    share = np.stack([1 - u - v, u, v], 1)
    at = (share[..., None] * x[t]).sum(1)
    taken, far = [0], np.full(many, np.inf)
    left = np.arange(many)                                             # the order counts where two are equally far
    for k in range(1, strands):
        far = np.minimum(far, ((at - at[taken[-1]]) ** 2).sum(1))
        rest = left[k:]
        best = k + far[rest].argmax()
        taken.append(left[best])
        left[k], left[best] = left[best], left[k]
    return t[taken], share[taken], at[taken], at


def curve(points, links):
    """The directions of `links` links that are equally long along a centripetal Catmull-Rom curve, and its length."""
    p = np.vstack([2 * points[0] - points[1], points, 2 * points[-1] - points[-2]])
    dense = [points[0]]
    for i in range(len(points) - 1):
        q = p[i:i + 4]
        t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1) ** 0.5)])
        for s in np.arange(1, 33) / 32:                                # as often as the library measures it
            at = t[1] + s * (t[2] - t[1])
            a = [q[k] + (q[k + 1] - q[k]) * (at - t[k]) / (t[k + 1] - t[k]) for k in range(3)]
            b = [a[k] + (a[k + 1] - a[k]) * (at - t[k]) / (t[k + 2] - t[k]) for k in range(2)]
            dense.append(b[0] + (b[1] - b[0]) * s)
    dense = np.array(dense)
    gone = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))])
    at = np.stack([np.interp(np.linspace(0, gone[-1], links + 1), gone, dense[:, k]) for k in range(3)], 1)
    return unit(np.diff(at, axis=0)), gone[-1]


def turned(a, b, left, d):
    """d turned by the smallest turn from a to b, or by as much of it as is `left`, between the quaternions."""
    half = unit(a + b)
    v, w = np.cross(a, half), (a * half).sum(-1, keepdims=True)
    v, w = left * v, left * w + 1 - left
    v, w = v / np.sqrt((v * v).sum(-1, keepdims=True) + w * w), w / np.sqrt((v * v).sum(-1, keepdims=True) + w * w)
    return d + 2 * np.cross(v, np.cross(v, d) + w * d)


def comb(skin, faces, said, strands, links):
    x = skin.x
    t, share, at, seeds = sow(x, faces, said["faces"], strands)
    out = unit((share[..., None] * skin.n[t]).sum(1))
    locks = []
    for face, (u, v), points in said["locks"]:
        root = on_face(x, faces[face], u, v)
        best = min(cut(x, faces[face]), key=lambda c: -in_triangle(root, *x[list(c)]).min())
        normal = unit(in_triangle(root, *x[list(best)]) @ skin.n[list(best)])
        ways, long = curve(np.vstack([root, np.reshape(points, (-1, 3))]), links)
        high = skin.off(root + np.cumsum(ways, 0) * long / links)[0]
        locks.append((root, normal, ways, long, high))

    # How much a strand takes of each lock.
    roots = np.array([l[0] for l in locks])
    far = ((at[:, None] - roots) ** 2).sum(-1)
    if "parting" in said:
        a, b = (np.array(p) for p in said["parting"])
        i = ((seeds - (a + b) / 2) ** 2).sum(1).argmin()
        up = skin.off(seeds[i:i + 1])[1][0]                            # which way the skin looks there

        def side(p, q, r):
            return np.cross(q - p, r - p) @ up >= 0

        for s in range(strands):
            apart = np.array([side(a, b, at[s]) != side(a, b, r) and side(at[s], r, a) != side(at[s], r, b) for r in roots])
            if not apart.all():
                far[s][apart] = np.inf
    w = (far.min(1, keepdims=True) / far) ** 2
    if len(locks) > 16:                                                # the sixteen nearest, each less the next one's
        w = np.maximum(w - np.sort(w, axis=1)[:, -17:-16], 0)
    long = np.full(strands, said.get("length") or 0.0)
    if not said.get("length"):
        long = (w * [l[3] for l in locks]).sum(1) / w.sum(1)
    step = (long / links)[:, None]

    ways = np.zeros((strands, links, 3))
    high = np.zeros((strands, links))
    for k, (root, normal, d, length, off) in enumerate(locks):
        round_ = np.linalg.norm(out - normal, axis=1) / np.maximum(np.linalg.norm(at - root, axis=1), 1e-300)
        for j in range(links):
            s = step[:, 0] * j
            i = np.minimum(s / (length / links), links - 1)
            m = np.floor(i + 1e-9).astype(int)
            rest = np.where(i - m < 1e-9, 0, i - m)[:, None]
            way = d[m] + rest * (d[np.minimum(m + 1, links - 1)] - d[m])
            left = np.clip(1 - s * round_ / 1.5, 0, 1)[:, None]
            ways[:, j] += w[:, k:k + 1] * turned(np.broadcast_to(normal, out.shape), out, left, way)
            high[:, j] += w[:, k] / w.sum(1) * off[m]
    ways = unit(ways)

    if "waves" in said:
        wide, wave = said["waves"]
        side = unit(np.cross(out, ways.sum(1)))
        s = step * np.arange(links + 1)
        to = wide * np.minimum(s / wave, 1) * np.sin(2 * np.pi * s / wave)
        for j in range(links):
            across = unit(side - (side * ways[:, j]).sum(1, keepdims=True) * ways[:, j])
            ways[:, j] = unit(ways[:, j] * step + across * (to[:, j + 1] - to[:, j])[:, None])

    places = [at]
    for j in range(links):
        way, here = ways[:, j].copy(), places[-1]
        due = np.minimum(high[:, j], step[:, 0] * (j + 1) / 4)
        for turn in range(4):
            end = here + step * way
            off, away = skin.off(end)
            low = off < due - 1e-9
            if turn == 3 or not low.any():
                break
            way[low] = unit(end + (due - off)[:, None] * away - here)[low]
        places.append(here + step * way)
    return t, share, np.stack(places, 1)


def steps(path):
    """What the list says of each head of hair."""
    said = {}
    for e in tomllib.load(open(path, "rb"))["entries"]:
        kind = e["kind"]
        if kind == "hair":
            said[e["name"]] = {"faces": e["faces"], "strands": e["strands"], "links": e["links"], "locks": []}
        elif kind == "lock":
            said[e["hair"]]["locks"].append((e["face"], e["on"], e["points"]))
        elif kind == "hair-length":
            said[e["hair"]]["length"] = e["length"]
        elif kind == "hair-parting":
            said[e["hair"]]["parting"] = (e["begin"], e["end"])
        elif kind == "hair-waves":
            said[e["hair"]]["waves"] = (e["wide"], e["long"])
    return said


def main():
    name = sys.argv[1]
    x, holds, faces = mesh(name + ".txt")
    skin = Skin(x, faces)
    said = steps(name + ".toml")
    worst = 0.0
    strands = 0
    for head, many, links, roots, places in chunk(name + ".glb"):
        s = said.pop(head)
        assert (many, links) == (s["strands"], s["links"]), "how many strands and links"
        t, share, mine = comb(skin, faces, s, many, links)
        for i in range(many):
            for k in range(3):
                corner = roots["corner"][i][k]
                assert np.array_equal(corner["at"], x[t[i][k]].astype("<f4")), f"strand {i} grows on another triangle"
                of = {int(b): w for b, w in zip(corner["joints"], corner["weights"]) if w > 0}
                due = {b: np.float32(w) for b, w in holds[t[i][k]].items() if np.float32(w) > 0}
                assert of == due, f"strand {i} has other bones or weights than its skin"
            assert np.abs(roots["on"][i] - share[i][1:]).max() < 1e-7, f"strand {i} grows elsewhere on its triangle"
        far = np.linalg.norm(places - mine, axis=2)
        worst = max(worst, far.max())
        strands += many
    assert not said, "hair of the list that isn't in the file"
    print(f"{strands} strands combed a second time: none is more than {worst:.1e} m from where the file has it")
    sys.exit(int(worst > 1e-6))


main()
