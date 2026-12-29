# 0014 — A skin bends its own mesh, and always from rest

**Status**: Accepted
**Date**: 2026-12-29

## Context

A posed model has to be a plain katachi mesh, so that it can be checked, drawn and written. At rest it has to be the mesh that katachi made, bit for bit ([ADR 0011](0011-rest-is-exact.md)).

## Decision

The skin remembers where every vertex was when it was made. `ayatsuri_bend` puts the vertices of the mesh itself to where the pose takes them from there, and `ayatsuri_unbend` puts them back.

A vertex with several bones goes to its place at rest plus the weighted sum of the ways that its bones take it. On paper that is glTF's weighted sum of matrices (§3.7.3.3). In numbers it differs: at rest every way is exactly 0, while a sum
of weights is 1 only but for rounding.

Everything is looked at first. When one vertex would leave the world, none is moved.

## Consequences

- **Positive** — Materials, texture places, sharp edges and names stay without being copied, and katachi needs no way to copy a mesh.
- **Positive** — Nothing adds up: the thousandth picture is as right as the first.
- **Positive** — A pose at rest gives the same file, byte for byte, for every kind of shape that katachi has (`tests/bend.tcyr`).
- **Negative** — One mesh shows one pose at a time. For several figures in one model a part is copied first, and each copy is bent by itself.
- **Negative** — Whoever moves the mesh after the skin was made loses that at the next bend.

## Alternatives considered

- **A new mesh for each pose.** katachi can't copy a mesh into another one, and what marks the tip of a cone can't be read from outside.
- **From pose to pose.** Shorter, and every picture would carry the rounding of all before it.
