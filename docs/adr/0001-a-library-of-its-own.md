# 0001 — A library of its own, called ayatsuri

**Status**: Accepted
**Date**: 2026-12-28

## Context

A model needs bones, its surface has to follow them, and somebody has to make, mix and write its movements. sharira has bones of living bodies, katachi has shapes, soorat plays
keys and has the matrices for drawing. What lies between them had no home ([plan](../development/plan.md), §1.2).

## Decision

A repository of its own. The name is **ayatsuri** (操り, Japanese: working a puppet by its strings), beside katachi, form, and hada, skin. The license is GPL-3.0-only, the toolchain
cyrius 6.7.24, with hisab 3.6.0, sharira 2.2.0, soorat 2.1.0 and katachi 0.1.0 as the neighbours' versions.

## Consequences

- **Positive** — A game moves a figure without a modeler, and a model gets bones without an engine.
- **Negative** — One more repository to keep in step with four others.
- **Neutral** — Nothing of that name in the AUR, on PyPI, npm or crates.io (2026-12-28).

## Alternatives considered

- **In katachi.** A game would load the modeler to move a figure.
- **In sharira.** By its own words it says what a body is, and "other libraries decide what it does, how it moves, and how it looks".
- **In soorat.** Poses are needed without drawing, as in katachi's tables.
- **In kiran.** Its port comes first, and mine-cart runs without it.
- **Other names.** karakuri (からくり, the clockwork puppets): the best known, but taken on PyPI, npm and crates.io. sugata (姿, figure, pose): free. kugutsu (傀儡, puppet): free, but also
  means a person who is someone's tool.
