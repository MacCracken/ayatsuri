# 0011 — At rest nothing moves, to the last bit

**Status**: Accepted
**Date**: 2026-12-29

## Context

A model with bones that are at rest has to be the model. If it is only nearly so, every vertex of every figure has other bytes as soon as it gets a rig, and no test can tell such a change from a mistake.

It doesn't come by itself. In glTF and in soorat a bone's matrix is its world transform times the opposite of its place at rest, in f32. The world transform adds up the ways from parent to child, and each of them was rounded. With
the hips at 1.12 m and the chest at 1.60 m, the way of 0.48 m in f32 leaves 0.00003 mm. Of 1,000 pairs of places in whole centimetres, 749 leave something.

## Decision

Two things, one for each kind of number.

- **In f64 a pose holds the change from rest**, not the place: a way, a turn and a size about the point where the bone begins. With no change the matrix is 1 on its diagonal and 0 elsewhere by construction. No place is taken off at
  the end, so there is nothing that has to cancel.
- **For f32 the places lie on a grid.** For each axis it has 2^24 steps for the next power of two above the largest place or way in the rig. On it, every place and every way from a parent is exact in f32, and so is their sum. A rig
  less than 2 m tall has steps of 0.0001 mm. Both kinds of number use the same places.

A turn is kept as a quaternion that need not have the length 1. A quarter turn about X is then (1, 0, 0, 1), so right angles are exact, and four of them are no turn at all.

## Consequences

- **Positive** — Tested on 400 random rigs from a tenth of a millimetre to 100 km: soorat's matrices at rest are the identity, bit for bit.
- **Positive** — A rig in its rest pose will give katachi's mesh back (phase 1.3).
- **Negative** — A bone isn't quite where it was put, but up to half a step beside it: 0.00006 mm in a rig less than 2 m tall. `ayatsuri_bone_place` says where it is.
- **Negative** — A bone far away from the others makes the grid coarser for all of them, and moves them by up to a step.
- **Negative** — At rest every bone has the directions of the model. A forearm that points sideways turns about the model's axes, or about its own through `ayatsuri_turn_about`.

## Alternatives considered

- **A fixed grid**, such as a millionth of a metre. Too coarse for an insect, and not exact beyond 16 m.
- **Turning the nearly right matrix into the right one** when it is close enough. It would hide a small pose.
- **Leaving it to soorat.** Its matrices are exact for the joints that they get. The rounding is in the joints.
