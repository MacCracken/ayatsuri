# 0013 — A run hands on what a bone has

**Status**: Accepted
**Date**: 2026-12-29

## Context

Binding by hand has to be short to write, and right for a limb with several joints. A vertex may follow four bones at most ([ADR 0005](0005-four-bones-blended.md)), and its weights have to sum to 1, also after they are rounded to f32 for a file.

## Decision

A part begins with one bone. A run from bone `a` to bone `b` takes, from each vertex that follows `a`, the share t of what it has of `a` and gives it to `b`; t goes evenly from 0 to 1 along a line. Other bones keep what they have.

- A run that would give any vertex a fifth bone is refused, and nothing is changed. Nothing is ever dropped in silence.
- A single vertex takes shares, which are divided by their sum. So no weights that a caller gives can sum to something else.
- The largest weight is what the others leave of 1. In f64 the sum is off by 2.2e-16 at most, and by 4.1e-8 with every weight rounded to f32. glTF's validator allows 2e-7 for each weight.
- Bones with the same weight are in the order they were made, so the bytes of a file don't depend on the order of the calls that gave them.

## Consequences

- **Positive** — A chain is bound from its first bone to its last by one call for each joint, and the sum stays 1 by itself.
- **Positive** — Weights are within 3.4e-16 of a second calculation in exact fractions (`tests/bind.tcyr`).
- **Negative** — The order of the runs matters. A run from a bone that nobody follows yet does nothing, and only `ayatsuri_loose` or a look at the picture shows that something was forgotten.
- **Neutral** — The way from one bone to the next is even. A softer curve can come as a call of its own when somebody needs one.

## Alternatives considered

- **Weights painted for each bone**, made to sum to 1 at the end. That is what a mouse does well and a program doesn't.
- **By the distance to the bones.** That belongs to weights by themselves (0.2.0), and it reaches across from one leg to the other.
- **Dropping the smallest weight when there are five.** It tears the surface ([note 003](../architecture/003-cutting-to-four-tears.md)).
