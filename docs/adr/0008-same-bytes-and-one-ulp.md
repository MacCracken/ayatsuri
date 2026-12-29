# 0008 — The same bytes in files, and one ulp in a game

**Status**: Accepted
**Date**: 2026-12-28

## Context

The sibling libraries promise the same result on x86_64, aarch64 and Windows. Then one checksum tests a whole file, and a recorded game can be compared. kiran's port asks for results within 1 ulp of the exact one.

## Decision

**Files** are computed in f64 and rounded once; the same program with the same parameters writes the same bytes on every target. **In a game** every result is within 1 ulp of its formula's exact value and has the
same bits on every target. **Time never adds up errors**: it is counted, not summed.

- `sin`, `cos`, `exp` and the like come from ganita's correctly rounded functions, those ending in `_cr`.
- The order of bones, keys and weights follows from the calls, never from a hash or an address.
- Expected values come from a formula, a cited source or a second calculation, never from a run of ayatsuri.

## Consequences

- **Positive** — "The feet slide after an hour" can't creep in. sharira's f32 time shows how it would: 1 mm after one hour, 15 mm after ten ([note 004](../architecture/004-what-keeps-a-foot-still.md)).
- **Negative** — A repair to a formula changes the bytes of the files that use it. The CHANGELOG has to say so.

## Alternatives considered

- **Best effort.** No test could compare.
