# 0002 — The rider in mine-cart is the first use

**Status**: Accepted
**Date**: 2026-12-28

## Context

A library without a user drifts. cyrius-mine-cart draws its rider from a table that katachi wrote. The table holds the rider twice, standing and ducked, and the picture jumps from the one to the
other.

## Decision

One rig gives both riders and those between them. The game draws the picture that belongs to the tick of the crouch.

## Consequences

- **Positive** — It needs no weights by themselves, no file and no engine, so the first release can be about being right.
- **Positive** — The end can be checked: the rig's two old poses give the rows that the game has now, to the last one. The probe did that already ([note 006](../architecture/006-what-mine-carts-table-holds.md)).
- **Negative** — 20 triangles don't ask for soft skin. M3 needs another figure.

## Alternatives considered

- **kiran.** Its port comes first.
- **cyrius-chellys-beach-dash**, a running dog. A scaffold, and planned with flat pictures.
