# 0027 — Taking back is putting back what was laid aside

**Status**: Accepted
**Date**: 2026-12-29

## Context

A window takes changes back, one after the other, and does them again. After that the rig has to be the one that was there, to the last bit, or a model that is saved after a change of mind is another one. There are three ways:

1. **Begin anew** and do all steps but the last. It needs nothing but the list, and is right by itself. But a list has steps that take a third of a second, such as weights by the shape for 10,000 vertices, and a drag of the mouse takes a step back sixty times a second.
2. **Do the opposite**: a turn by −30° after one by 30°. It is short, and it is wrong: numbers with a point don't undo each other. A weight that was set to 1 has forgotten what the others were.
3. **Lay aside** what a step is about to change, and put it back.

## Decision

**The third.** Before a step changes something, what it changes is laid aside with it: the old place, the old key, the old name, the old weights of the vertices that got others. To take it back is to put that back.

- For weights only the vertices that did change are kept.
- A bone that is taken out, or hung on another, changes the numbers of many bones, and with them tracks, weights and ends. There all of these are made anew, and the old ones are laid aside as a whole.
- A movement that is taken out stays in memory at its address.
- **To do it again is to do it once more**: the same call on the same rig gives the same bits.
- When a step belongs to the one before it, both go together.

## Consequences

- **Positive** — A key is taken back in 1.2 µs, and a bone that was taken out of a rig with 10,000 vertices in less than 3 ms.
- **Positive** — It never needs memory, so taking back can't fail.
- **Positive** — It can be tested without knowing what a step does: 10,000 random changes, and at each step back the rig is compared with what it was.
- **Negative** — It takes memory: 96 bytes for each vertex whose weights a step changes, and for a bone that is taken out all bones, tracks and weights once more, which is 0.9 MB for 10,000 vertices.
- **Negative** — Whatever is added to a rig later has to be laid aside as well. The test compares every number of a rig, and `tests/state.cyr` has to learn new ones.
- **Negative** — Nothing else may change the rig in the meantime. That is a rule for the window, and isn't checked.

## Alternatives considered

- **A copy of the whole rig for each step.** The simplest, and 1 MB for each key that is dragged.
- **muharrir's list of commands** instead of one here. A window has that for everything it does, and a step of this list is one of its commands ([guide](../guides/in-a-window.md#undo-for-the-whole-window)). But the list itself is what is saved, so it is here.
