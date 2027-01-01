# 0032 — A root goes along with its triangle

**Status**: Accepted
**Date**: 2026-12-31

## Context

Loose hair grows at hundreds of places, and tawami wants to know in every tick where each of them is and how it is turned. Bones alone say that only for a head that is one bone. At the neck and in a beard a place follows several, and there a bone's turn isn't the skin's.

## Decision

**A root is a place on a triangle of the surface**, not on a bone: three corners, and how much of each. It goes where the bent triangle goes, and is turned as that is: its normal is the skin's, and what lay along its first edge still does.

**What it takes is laid out once.** A corner's place is a sum over bones, and so is a root's. So each root keeps, for each of its bones, one place and two edges, already weighted. In a tick that is at most twelve small products, and no vertex is bent.

**A turn for all roots of one bone.** Most of a head follows one bone. Where a bone only turns and moves, all of its roots are turned as it is, and that is worked out once.

**No memory.** What comes out depends on the pose alone. So it doesn't matter in which order ticks come, or whether one is left out.

**On a model of katachi's the triangle is the one that katachi writes**: a face of four corners is cut along the same diagonal as in the file.

## Consequences

- **Positive** — A root lies on the mesh that `ayatsuri_bend` bends within 4e-16 m, and for figures from files within 2e-15 for each metre of their triangles.
- **Positive** — 300 roots on a head take 0.06 ms, those with three bones each 0.14 ms.
- **Positive** — What comes out is what `tawami_hair_lead_each` takes.
- **Negative** — At an edge between two triangles the turn jumps, as the flat triangles do. Roots stay on their own triangle, so no hair sees it.

## Alternatives considered

- **Roots on bones** — right for a helmet, wrong where the skin stretches: hair would leave the skin at the neck.
- **The smooth normal of the vertices** — what is drawn is smooth, but the place isn't on a smooth surface, and the turn about the normal would still need an edge.
