#!/usr/bin/env python3
"""heat.py: the weights of a small figure, worked out a second time; and what is left of them with four bones.

Reads the figures and weights that heat.cyr wrote, and shares no code with it. For the first, the matrix comes from the
slopes of the hat functions on each triangle, not from cotangents; whether a way stays inside is asked of every triangle
by the signs of volumes; and the system is a full one, solved by LAPACK. The second is bent with all the weights and with
four for each vertex.

    python3 heat.py build/elf/build/heat-small.bin build/elf/build/heat-body.bin
"""
import sys

import numpy as np


def volume(a, b, c, d):
    """Six times the volume of the tetrahedra."""
    return np.einsum("...i,...i", np.cross(b - a, c - a), d - a)


def read(path):
    """Points, triangles, bones (from, to), and a row of weights for each bone."""
    raw = np.fromfile(path, dtype="<i8")
    n, t, bones = raw[:3]
    at = np.cumsum([3, 3 * n, 3 * t, 6 * bones, n * bones])
    return (raw[at[0]:at[1]].view("<f8").reshape(n, 3), raw[at[1]:at[2]].reshape(t, 3),
            raw[at[2]:at[3]].view("<f8").reshape(bones, 2, 3), raw[at[3]:at[4]].view("<f8").reshape(bones, n))


def again(path):
    """The weights once more: 1 when they differ."""
    points, tri, lines, given = read(path)
    n = len(points)

    corners = points[tri]
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    twice = np.linalg.norm(normal, axis=1)
    unit = normal / twice[:, None]
    # The slope of the function that is 1 at a corner and 0 at the others: across the opposite side, one over the height.
    slope = np.stack([np.cross(unit, corners[:, (k + 2) % 3] - corners[:, (k + 1) % 3]) / twice[:, None] for k in range(3)], 1)
    stiff = np.zeros((n, n))
    area = np.zeros(n)
    for i in range(3):
        np.add.at(area, tri[:, i], twice / 6)
        for j in range(3):
            np.add.at(stiff, (tri[:, i], tri[:, j]), np.einsum("ij,ij->i", slope[:, i], slope[:, j]) * twice / 2)

    way = lines[:, 1] - lines[:, 0]
    part = np.einsum("nbk,bk->nb", points[:, None] - lines[None, :, 0], way) / np.einsum("bk,bk->b", way, way)
    spot = lines[None, :, 0] + np.clip(part, 0, 1)[..., None] * way
    far = np.linalg.norm(points[:, None] - spot, axis=2)
    near = far.min(axis=1)
    share = far <= near[:, None] * (1 + 1e-9)
    count = share.sum(axis=1)

    hidden = 0
    heat = np.zeros(n)
    a, b, c = corners[:, 0], corners[:, 1], corners[:, 2]
    for v in range(n):
        p, q = points[v], spot[v, far[v].argmin()]
        apart = (tri != v).all(axis=1)
        across = volume(a, b, c, p) * volume(a, b, c, q) < 0
        x, y, z = (volume(p, q, *side) for side in ((a, b), (b, c), (c, a)))
        through = ((x >= 0) & (y >= 0) & (z >= 0)) | ((x <= 0) & (y <= 0) & (z <= 0))
        if (apart & across & through).any():
            hidden += 1
        else:
            heat[v] = count[v] / near[v] ** 2

    source = area * heat
    found = np.linalg.solve(stiff + np.diag(source), source[:, None] * share / count[:, None]).T
    print(f"a second calculation: {hidden} vertices don't see their nearest bone, and the weights differ by"
          f" {'less than 1e-12' if np.abs(found - given).max() < 1e-12 else np.abs(found - given).max()}")
    print(f"largest difference {np.abs(found - given).max():.1e}", file=sys.stderr)
    return np.abs(found - given).max() > 1e-12



def turn(axis, degrees):
    """A turn about an axis, as a matrix."""
    c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
    m = np.eye(3)
    i, j = [(1, 2), (2, 0), (0, 1)][axis]
    m[i, i] = m[j, j] = c
    m[i, j], m[j, i] = -s, s
    return m


def four(path):
    """How far the edges of the bent figure are stretched, with all weights and with four."""
    points, tri, lines, weights = read(path)
    weights = weights.T
    order = np.sort(weights, axis=1)[:, ::-1]
    cut = np.where(weights >= order[:, 3:4], weights, 0)
    less = np.maximum(weights - order[:, 4:5], 0)
    print("\nof a vertex's weight is lost, at most, when it keeps " + ", ".join(
        f"{k} bones: {(1 - order[:, :k].sum(axis=1)).max():.3f}" for k in (4, 5, 6, 8)))
    kinds = [("all bones", weights), ("the four largest", cut), ("the four largest, less the fifth", less)]
    edges = np.unique(np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1), axis=0)

    def long(p):
        return np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1)

    print(f"\n{len(points)} vertices, bent: the longest that an edge gets, by its length at rest, and how far a vertex is"
          " from where all bones put it, at most")
    for name, bones, joint, m in (("an arm raised by 80 degrees", (3, 4, 5), lines[3, 0], turn(2, 80)),
                                  ("a leg forward by 60 degrees", (6, 7, 8), lines[6, 0], turn(0, -60)),
                                  ("an elbow bent by 120 degrees", (4, 5), lines[4, 0], turn(1, -120))):
        bent = (points - joint) @ m.T + joint
        full = points + (weights[:, bones].sum(axis=1) / weights.sum(axis=1))[:, None] * (bent - points)
        for kind, w in kinds:
            share = w[:, bones].sum(axis=1) / w.sum(axis=1)
            moved = points + share[:, None] * (bent - points)
            print(f"{name}, {kind}: {(long(moved) / long(points)).max():.2f},"
                  f" {np.linalg.norm(moved - full, axis=1).max() * 1000:.1f} mm")


def main():
    bad = again(sys.argv[1])
    four(sys.argv[2])
    return bad


if __name__ == "__main__":
    sys.exit(int(main()))
