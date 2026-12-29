# 0010 — katachi carries the numbers of bones and weights into the file

**Status**: Accepted
**Date**: 2026-12-28

## Context

katachi's writer joins corners into the vertices of the file, and the mesh's numbers are gone afterwards. The [plan](../development/plan.md) concluded that katachi would have to write weights, bones and movements (R3). Its scope says
"animation: not in this library".

The probe P1 tried two other ways, and both gave every one of 11,602 vertices its own numbers: the writer takes along numbers whose meaning it doesn't know, or ayatsuri finds the vertices again in the finished file, by their
faces ([note 001](../architecture/001-a-vertex-is-told-by-its-face.md)).

## Decision

**katachi carries them.** The maintainer chose this on 2026-12-28 ("Add the 38 lines"). It is `katachi_glb_with` in katachi 0.1.1
([its ADR 0013](https://github.com/MacCracken/katachi/blob/main/docs/adr/0013-vertices-carry-numbers.md)). ayatsuri hands over `JOINTS_0` and `WEIGHTS_0` for every vertex of the mesh. Bones, skins and movements it adds to
the finished file itself.

The other way stays as the second calculation: a test finds every vertex by its face and compares.

## Consequences

- **Positive** — katachi promises which vertex is which. Nothing here rests on the order of the faces in a file.
- **Positive** — katachi stays free of animation, and there is one writer.
- **Negative** — Phase 2.2 waits for the maintainer to move the pin to katachi 0.1.1, which has it.
- **Neutral** — katachi doesn't check what it carries. That weights sum to 1 and that a bone exists is checked here.

## Alternatives considered

- **Finding the vertices by their faces.** It needs no change in katachi, but relies on an order that nobody promises.
- **Finding them by their place alone.** Where two lips lie on each other, 8 of 16 can't be told.
- **katachi writes bones and movements.** It would have to know what they are.
