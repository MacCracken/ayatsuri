# 0035 — Hair is combed by a few locks, and all at once

**Status**: Accepted (the steps: the maintainer, 2026-12-31)
**Date**: 2026-12-31

## Context

Three hundred strands can't be drawn by hand. What a hand can say is where hair grows, how a few locks lie, and some things about all of it. It has to be the same in a program, in a window and in both forms of its file ([ADR 0026](0026-programs-and-lists.md)).

## Decision

**Five things are said**: hair on some faces, a lock, a length, a parting, and waves. A lock can be drawn anew or taken away. Each is a call and a step of the same name.

**The strands follow from all of it together**, when they are asked for. What is kept is only what was said. So the order doesn't matter, taking back is easy, and the files stay small.

**Spread evenly, and the first of them as well.** Places by area, of which the strands get those that are farthest from all before them.

**Link by link after the nearest locks**, sixteen of them, by the fourth power of how near they grow. Each counts by as much as it is more than the seventeenth, as with bones ([ADR 0017](0017-less-the-fifth-and-the-rest-by-squares.md)), so nothing jumps where another takes its place (since 0.8.0). A lock turns with the skin from where it grows to where the strand does, and that fades within one and a half times the radius that the skin has there.

**As far off the skin as the locks.** Blending and turning alone put strands into the figure: up to 6.4 cm deep, on the sample head with 16 locks that don't touch it. A strand now is led around the part on which it grows, at the distance that the locks around it have after as many metres.

**A parting is a line**, and a strand leaves out the locks for which the way over the skin crosses it.

**Everything is rounded the same way everywhere**: sums, products, roots, and ganita's rounded sine for waves ([ADR 0008](0008-same-bytes-and-one-ulp.md)).

## Consequences

- **Positive** — The same head from a program, from CYML and from TOML is the same file, to the last byte, on all three targets.
- **Positive** — A second calculation in Python, from the description alone, has every place of 300 strands within 6e-8 m.
- **Positive** — While the sample figure looks around, and while it walks, no strand is in its head, neck, shoulders or back by tawami's count, in 482 pictures.
- **Negative** — 300 strands on 7,000 faces take 0.19 s, so a window combs once in a while and not at each movement of the mouse.
- **Negative** — Only the part that the hair grows on is kept free. A hat or a collar isn't: tawami keeps hair out of those while it moves.
- **Negative** — Where a strand meets a shoulder head-on, a link can be turned by more than the 40° that tawami advises.

## Alternatives considered

- **Strokes of a comb** that turn what they touch — closer to the hand, but each one depends on all before it. They can be added as steps later.
- **The turn of the skin all along the strand** — right for short hair; the ends of long hair fly off, or go into the back.
- **A field of directions in space** around the locks — smoother where hair lies close, but a curl has two directions in one place.
