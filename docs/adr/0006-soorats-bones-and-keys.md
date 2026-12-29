# 0006 — Bones and keys are soorat's

**Status**: Accepted
**Date**: 2026-12-28

## Context

soorat reads skeletons and movements from glTF, works out the values between two keys, each rounded once, and makes the matrices for drawing.

## Decision

ayatsuri uses soorat's types and its functions between two keys. A pose has place, turn and size for each bone, as glTF has.

## Consequences

- **Positive** — What is previewed is what the game plays.
- **Positive** — No second player to prove right.
- **Negative** — soorat's limits are ours: 128 bones, and movements for the first skeleton of a file.
- **Neutral** — A skeleton that is solved by sharira has turns only. They are carried over; the trial found 30 of 32 matrix entries equal to the last bit and the other two within 6e-8.

## Alternatives considered

- **Types of our own.** A second player.
- **sharira's pose.** It has turns only, and the rider's chest has to go down.
