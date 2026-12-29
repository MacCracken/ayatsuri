# 0007 — Reaching and steps are sharira's

**Status**: Accepted
**Date**: 2026-12-28

## Context

To put a hand on a lever, or a foot on the ground, somebody has to find the angles. sharira does it for two bones and for chains, and knows when and where each foot is down in six gaits.

## Decision

ayatsuri calls sharira for that and has no solver of its own. What is missing goes there as a request.

## Consequences

- **Positive** — AGNOS has one place for it.
- **Negative** — Some of 0.3.0 waits for sharira's 2.3 and 2.4. What works with 2.2.0 was measured: a foot on the trot stays where it is put within 0.4 mm, and at most times within 1e-11 m
  ([note 004](../architecture/004-what-keeps-a-foot-still.md)).

## Alternatives considered

- **A solver here.** There would be two.
