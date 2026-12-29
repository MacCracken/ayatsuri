# 0016 — Straight keys, for programs that need them

**Status**: Accepted
**Date**: 2026-12-29

## Context

A movement is written with its own few keys and their slopes ([ADR 0012](0012-a-movement-is-what-gltf-can-hold.md)). Every program that follows the specification plays it exactly. Blender doesn't: it drops the slopes, and a rider who ducks is 30 cm off for a moment
([note 009](../architecture/009-what-blender-leaves-out.md)). Blender is where most people will look at a model first.

## Decision

A second way to save, `ayatsuri_glb_sampled` and `ayatsuri_save_sampled`. A movement gets as many keys a second as the caller says, besides its own, each with what a preview plays at that moment, and straight ways between them. The first way stays as it is and is the one for games.

- What is straight already is written as it is: held tracks, and ways and sizes that go evenly.
- A bone that is held until another key begins lets go a thousandth of a second before it. That is far enough apart for Blender to keep both keys, and too short to be seen.

## Consequences

- **Positive** — The rider is within 0.6 µm in Blender. Of 15 models 14 are within a millimetre, and the wildest random one, which was 5 m off, is within 5 cm.
- **Positive** — At every key the file has the same bits as a preview. Between two it is no farther off than a straight way is from such a curve: h²/8 times its largest second derivative, with h the time between two keys. The gate checks that for each of 6,871 keys.
- **Negative** — A larger file: 7 % for the rider, more for long movements. And it isn't exact between the keys.
- **Negative** — ADR 0012 turned down "many keys" as the way to write easings. It is still not the way: this is for programs that can't do better.

## Alternatives considered

- **Always straight keys**, as Blender itself writes files. Games would get larger files with less in them.
- **Slopes that Blender guesses right.** It guesses from the neighbouring keys, so each easing would need keys of its own, and the next version may guess differently.
- **Leaving it to a note.** Whoever opens the file in Blender doesn't read it.
