# 0003 — Rigs and movements are part of the model's program

**Status**: Accepted. For what a window makes, [0026](0026-programs-and-lists.md) has another form beside it, a list of steps
**Date**: 2026-12-28

## Context

A katachi model is a Cyrius program with parameters. Bones have to sit where the parameters put the shoulders, so they can't be written down apart from the model.

## Decision

A rig is a few more calls in the same program, and so are its movements. ayatsuri has no command of its own; `pose` and `film` become commands of the model.

## Consequences

- **Positive** — A wider cart moves its rider's bones along.
- **Positive** — Nothing to parse, and no second language to learn.
- **Negative** — A change means compiling, about two seconds.
- **Neutral** — A window with a timeline needs rigs as data. That was decided on 2026-12-29, together with katachi's and hada's same question ([ADR 0026](0026-programs-and-lists.md)).

## Alternatives considered

- **A file format for rigs.** It would need the model's parameters in it.
