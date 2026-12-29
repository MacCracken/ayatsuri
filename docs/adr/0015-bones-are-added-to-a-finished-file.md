# 0015 — Bones are added to katachi's finished file

**Status**: Accepted
**Date**: 2026-12-29

## Context

katachi writes the mesh and carries each vertex's bones and weights into the file ([ADR 0010](0010-katachi-carries-the-numbers.md)). Bones, a skin and movements are still missing in it. glTF 2.0 has rules for them that a model can break: the weights of every
vertex of a skinned mesh sum to 1, all bones of a skin have a common root, and a movement moves something.

## Decision

- **Added, not rewritten.** Places in katachi's text are looked for as JSON has them, by name and nesting, and not by how katachi writes today. All that it wrote stays, byte for byte, but for the length of the data.
- **A vertex that follows no bone is refused**, with its part and its number. What stands still is bound to a bone that does.
- **One skin for all parts**, with all bones in the order they were made. A bone has the same number in the rig, in soorat and in the skin.
- **Several roots get a node above them**, which is no bone.
- **A movement without any motion** moves its first bone to where it is, so that its name and its length are kept.
- **The mesh is written at rest**, also while it is bent, and stays bent.

## Consequences

- **Positive** — There is one writer of meshes. What it learns, such as pictures and tangents, comes along by itself.
- **Positive** — A preview and a file can't differ: both take the same f32 numbers ([ADR 0012](0012-a-movement-is-what-gltf-can-hold.md)).
- **Positive** — Checked in three ways on 15 models: the same bytes on three targets, Khronos's validator without an error or a warning, and `tests/reference/judge.py`, which knows only the specification. The validator alone let four of twelve
  deliberate mistakes pass, such as a bone matrix with a wrong sign. The judge let none.
- **Negative** — A crate beside a figure is part of the skin, though it never moves. A viewer calculates it anyway.
- **Negative** — Two of katachi's records are known here by their layout, because this bundle has to compile without katachi. A test compares them.

## Alternatives considered

- **Leaving the skin off parts that nobody bound.** Their vertices have the attributes all the same, and Khronos's validator warns of that. To take them out again, the whole file would have to be numbered anew.
- **Binding loose vertices to the first bone in silence.** A forgotten sleeve would then be found by whoever looks at the game.
- **A writer of our own for the whole file.** Two writers for the same mesh, and two places for each mistake.
