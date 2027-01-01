# 0033 — A tail is a row of bones, turned from rest by the smallest turn

**Status**: Accepted (the call: the maintainer, 2026-12-31)
**Date**: 2026-12-31

## Context

A ponytail swings as tawami says, and a rope of tawami is a row of points. A player of glTF files knows bones with turns, and no points. Something has to make the one out of the other, in a game in every tick, and while a movement for a file is made.

## Decision

**One call, `ayatsuri_along(p, first, points, n)`**, for a row of bones of any rig: made by a program, or from a file. It reads points and writes turns, and knows nothing of tawami. So it also serves a tail, a chain, or a rope that somebody else moves.

**Each bone aims from where it is now**, not from where its point is. Errors don't add up along the row: a rope that gives a little moves each bone by what it gives, and the next one aims anew.

**By the smallest turn from rest.** Points say nothing about a turn along the bone. The smallest turn has none, and as it is counted from rest and not from the tick before, the same points always give the same pose, bit for bit.

**Bones keep their length.** A link that is longer or shorter than its bone changes the direction only.

**All or nothing.** What is refused leaves the pose as it was.

## Consequences

- **Positive** — It is drawn, kept in a file and played as any movement is. soorat reads the figure with a ponytail to the last bit, and a reader that knows only the specification has every vertex within 5.2e-7 m.
- **Positive** — The ponytail of eight bones hangs on the back, is 11.5 cm behind when the head stops after a turn by 70°, and swings on by 20 cm. In 482 pictures no corner of it is in the figure.
- **Negative** — Near a bone that folds right back the smallest turn can jump: there any axis is as small. A rope that resists bending doesn't get there.
- **Negative** — A braid that is twisted by the head's turn doesn't show the twist.

## Alternatives considered

- **The turn from the tick before, carried along** — no jump anywhere, but the tail would slowly twist, and a game that leaves out a tick would show another pose.
- **Bones that stretch to their points** — exact places, and skin that swells and shrinks with every swing.
