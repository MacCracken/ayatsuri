# 0003 — Rigs and movements are part of the model's program

**Status**: Accepted
**Date**: 2026-12-28

## Context

A katachi model is a Cyrius program with parameters. Bones have to sit where the parameters put the shoulders, so they can't be written down apart from the model.

## Decision

A rig is a few more calls in the same program, and so are its movements. ayatsuri has no command of its own; `pose` and `film` become commands of the model.

## Consequences

- **Positive** — A wider cart moves its rider's bones along.
- **Positive** — Nothing to parse, and no second language to learn.
- **Negative** — A change means compiling, about two seconds.
- **Neutral** — A window with a timeline may need rigs as data. That is decided at the beginning of 0.5.0, together with katachi's and hada's same question ([roadmap](../development/roadmap.md), phase 6.1).

## Alternatives considered

- **A file format for rigs.** It would need the model's parameters in it.
