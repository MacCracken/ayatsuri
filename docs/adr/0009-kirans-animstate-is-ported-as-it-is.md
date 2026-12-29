# 0009 — kiran's AnimState is ported as planned

**Status**: Accepted
**Date**: 2026-12-28

## Context

kiran's `AnimState` says which movement plays and fades from one to the next. Its port is planned in kiran's phase 5.3. Mixing by weight is this library's work.

## Decision

`AnimState` is ported as that plan says. Later it asks this library for the mixing (0.6.0). Nothing here blocks kiran's port, and nothing here waits for it before then.

## Consequences

- **Positive** — The accepted plan of the port stays as it is.
- **Negative** — For a while kiran says "half of each" and nobody mixes them, as in Rust 1.1.0.
- **Neutral** — `AnimNode::once` plays for ever, in Rust 1.1.0 and so in the port, unless the maintainer decides otherwise (R7 of the [plan](../development/plan.md#5-requests-to-other-projects)). This library's own
  "once" ends (phase 5.2), whatever is decided.

## Alternatives considered

- **Taking it out of the port.** That plan is accepted.
