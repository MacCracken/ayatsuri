#!/usr/bin/env python3
"""warm.py: the weights that a surface gets from its shape, worked out a second time.

Reads what tests/warmth.cyr wrote, and shares no code with the library. Every face gets its middle as a point of its own,
as the library's method has it, but the way from there is another one: the finer surface of triangles is written down
whole, its matrix comes from the slopes of the functions that are 1 at one corner and 0 at the others, and not from
cotangents, and is brought back to the vertices by the matrix that says what a middle is the mean of. Whether the way
to a bone stays inside is asked of every triangle, by the signs of volumes. And the system is a full one, solved by LAPACK.

What lies on a surface is looked up again, too: the nearest place on each triangle by its two sides' normal equations.

    python3 tests/reference/warm.py build/gates/files/elf
"""
import pathlib
import sys

import numpy as np


def volume(a, b, c, d):
    """Six times the volume of the tetrahedra."""
    return np.einsum("...i,...i", np.cross(b - a, c - a), d - a)


def read(path):
    raw = np.fromfile(path, dtype="<i8")
    n, faces, corners, bones, lines = (int(x) for x in raw[:5])
    parts, at = [], 5
    for size in (3 * n, faces + 1, corners, 6 * lines, lines, n * bones, 8 * n):
        parts.append(raw[at:at + size])
        at += size
    assert at == len(raw)
    points, first, vertex, line, whose, out, follows = parts
    return (points.view("<f8").reshape(n, 3), [vertex[a:b] for a, b in zip(first, first[1:])],
            line.view("<f8").reshape(lines, 2, 3), whose, out.view("<f8").reshape(bones, n),
            follows.reshape(n, 8))


def four(weights):
    """What is left when each vertex, a row, may keep four bones (ADR 0017)."""
    weights = np.maximum(weights, 0)
    weights = weights / weights.sum(axis=1)[:, None]
    fifth = np.partition(weights, -5, axis=1)[:, [-5]] if weights.shape[1] > 4 else 0
    left = np.maximum(weights - fifth, 0)
    left[left < 1e-6] = 0
    return left + (1 - left.sum(axis=1))[:, None] * left ** 2 / (left ** 2).sum(axis=1)[:, None]


def again(path):
    """How many vertices and how many of them don't see their bone, and the largest difference of a weight."""
    points, faces, lines, whose, given, follows = read(path)
    n = len(points)
    back = np.zeros((n + len(faces), n))                                         # what each point of the finer surface is
    back[:n] = np.eye(n)
    for f, face in enumerate(faces):
        back[n + f, face] = 1 / len(face)
    fine = back @ points
    tri = np.array([(a, b, n + f) for f, face in enumerate(faces) for a, b in zip(face, np.roll(face, -1))])
    owner = np.array([f for f, face in enumerate(faces) for _ in face])

    corners = fine[tri]
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    twice = np.linalg.norm(normal, axis=1)
    unit = normal / twice[:, None]
    # The slope of the function that is 1 at a corner and 0 at the others: across the opposite side, one over the height.
    slope = np.stack([np.cross(unit, corners[:, (k + 2) % 3] - corners[:, (k + 1) % 3]) / twice[:, None] for k in range(3)], 1)
    stiff = np.zeros((len(fine), len(fine)))
    area = np.zeros(len(fine))
    for i in range(3):
        np.add.at(area, tri[:, i], twice / 6)
        for j in range(3):
            np.add.at(stiff, (tri[:, i], tri[:, j]), np.einsum("ij,ij->i", slope[:, i], slope[:, j]) * twice / 2)
    stiff, area = back.T @ stiff @ back, back.T @ area

    way = lines[:, 1] - lines[:, 0]
    part = np.einsum("nbk,bk->nb", points[:, None] - lines[None, :, 0], way) / np.einsum("bk,bk->b", way, way)
    spot = lines[None, :, 0] + np.clip(part, 0, 1)[..., None] * way
    far = np.linalg.norm(points[:, None] - spot, axis=2)
    near = far.min(axis=1)
    touching = far <= near[:, None] * (1 + 5e-10)
    share = np.stack([touching[:, whose == b].any(axis=1) for b in range(len(given))], 1)
    count = share.sum(axis=1)

    hidden = 0
    heat = np.zeros(n)
    a, b, c = corners[:, 0], corners[:, 1], corners[:, 2]
    mine = np.zeros((len(faces), n), bool)
    for f, face in enumerate(faces):
        mine[f, face] = True
    for v in range(n):
        p, q = points[v], spot[v, far[v].argmin()]
        across = volume(a, b, c, p) * volume(a, b, c, q) < 0
        x, y, z = (volume(p, q, *side) for side in ((a, b), (b, c), (c, a)))
        through = ((x >= 0) & (y >= 0) & (z >= 0)) | ((x <= 0) & (y <= 0) & (z <= 0))
        if (~mine[owner, v] & across & through).any():
            hidden += 1
        else:
            heat[v] = count[v] / near[v] ** 2

    source = area * heat
    found = np.linalg.solve(stiff + np.diag(source), source[:, None] * share / count[:, None]).T
    return (n, hidden, np.abs(found - given).max(), np.abs(given.sum(axis=0) - 1).max(), given.min(),
            np.abs(spread(follows, len(given)) - four(found.T)).max())


def spread(follows, bones):
    """A row of weights for each vertex, with a column for every bone, from its four bones and four weights."""
    full = np.zeros((len(follows), bones + 1))                                    # column 0 is where no bone is
    np.put_along_axis(full, follows[:, :4], follows[:, 4:].copy().view("<f8"), axis=1)
    return full[:, 1:]


def like(path):
    """How many vertices lie on the surface, and the largest difference of a weight that they got from it."""
    raw = np.fromfile(path, dtype="<i8")
    n, faces, on, bones = (int(x) for x in raw[:4])
    body, face, held, place, given = np.split(raw[4:], np.cumsum([3 * n, 4 * faces, 8 * n, 3 * on]))
    body, place = body.view("<f8").reshape(n, 3), place.view("<f8").reshape(on, 3)
    face, held = face.reshape(faces, 4), spread(held.reshape(n, 8), bones)
    middle, mixed = body[face].mean(axis=1), held[face].mean(axis=1)
    first, second = face.ravel(), np.roll(face, -1, axis=1).ravel()
    a, b, c = body[first], body[second], np.repeat(middle, 4, axis=0)
    of = np.stack([held[first], held[second], np.repeat(mixed, 4, axis=0)], 1)
    u, v = b - a, c - a
    uu, uv, vv = (np.einsum("ij,ij->i", *two) for two in ((u, u), (u, v), (v, v)))
    worst = 0
    for p, got in zip(place, spread(given.reshape(on, 8), bones)):
        x, y = u @ p - np.einsum("ij,ij->i", u, a), v @ p - np.einsum("ij,ij->i", v, a)
        s, t = (vv * x - uv * y) / (uu * vv - uv ** 2), (uu * y - uv * x) / (uu * vv - uv ** 2)
        part = [np.stack([1 - s - t, s, t], 1)]
        for i, (e, f) in enumerate(((a, b), (b, c), (c, a))):
            q = np.clip(np.einsum("ij,ij->i", p - e, f - e) / np.einsum("ij,ij->i", f - e, f - e), 0, 1)
            side = np.zeros((len(a), 3))
            side[:, i], side[:, (i + 1) % 3] = 1 - q, q
            part.append(side)
        part = np.stack(part)
        far = np.linalg.norm(np.einsum("wki,kij->wkj", part, np.stack([a, b, c], 1)) - p, axis=2)
        far[(part < 0).any(axis=2)] = np.inf
        way, k = np.unravel_index(far.argmin(), far.shape)
        worst = max(worst, np.abs(four((part[way, k] @ of[k])[None])[0] - got).max())
    return on, worst


def main():
    files = sorted(pathlib.Path(sys.argv[1]).glob("*.warm"))
    worst = 0
    for path in files:
        n, hidden, off, whole, least, bound = again(path)
        worst = max(worst, off, bound)
        print(f"{path.name}: {n} vertices, {hidden} hidden, {off:.1e} off, sums within {whole:.1e}, least {least:.1e},"
              f" with four bones {bound:.1e} off", file=sys.stderr)
    on, off = like(pathlib.Path(sys.argv[1]) / "on.like")
    worst = max(worst, off)
    print(f"on.like: {on} vertices on a body, {off:.1e} off", file=sys.stderr)
    print(f"weights from the shape of {len(files)} surfaces, down to four, and of what lies on one, by a second calculation: {'within 1e-12' if worst < 1e-12 else worst}")
    return not (files and worst < 1e-12)


if __name__ == "__main__":
    sys.exit(int(main()))
