# 0004 — Two bundles: one for games, one for making

**Status**: Accepted
**Date**: 2026-12-28

## Context

A game plays and mixes movements. Making them needs katachi, and sharira for reaching and steps.

## Decision

`dist/ayatsuri.cyr` is for games: poses, movements, mixing. It needs soorat's core and not katachi. `dist/ayatsuri-rig.cyr` is for making: all of the first, and binding, checks and glTF. It needs katachi.
A program takes the one or the other.

## Consequences

- **Positive** — A game doesn't compile a modeler.
- **Negative** — Two bundles to test.

## Alternatives considered

- **One bundle.** Unused code is left out of a program, but it has to be compiled, and what it depends on has to be there.
