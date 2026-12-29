# 0005 — A surface follows at most four bones, by linear blending

**Status**: Accepted
**Date**: 2026-12-28

## Context

A vertex near a joint belongs to more than one bone. glTF 2.0 says how the bones' transforms are mixed there (§3.7.3.3): by their weighted sum. Every reader has to take four bones for a vertex; more are
allowed, and a reader may ignore them.

## Decision

Linear blending, as glTF has it, and four bones for a vertex at most.

## Consequences

- **Positive** — Every program shows the same figure.
- **Negative** — A bent joint gets thinner on its inside: the trial's tube lost 5.3 % of its volume at 90°. A half-turned bone at an elbow helps.
- **Negative** — Weights that come from the shape by themselves spread over more than four bones in the trunk of a figure, and **the rest can't just be cut off**: that tears the surface. They have to fade out before
  they are dropped ([note 003](../architecture/003-cutting-to-four-tears.md)). The plan didn't know that when this was decided.

## Alternatives considered

- **Dual quaternions** (Kavan and others, 2008). They keep the volume better, but a file can't ask for them, and other programs would draw something else.
- **Eight bones.** Fewer than 0.003 of a weight would be lost, but a reader that takes four shows the tear again.
