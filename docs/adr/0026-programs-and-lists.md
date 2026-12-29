# 0026 — A rig is written as a program, or made in a window as a list

**Status**: Accepted (the maintainer, 2026-12-29: "yes the front end should be able edit")
**Date**: 2026-12-29

## Context

A rig is part of the model's program ([ADR 0003](0003-rigs-are-programs.md)), and a window can't change a program: it can hold anything, and to change it in one place and keep the rest as it was written is a compiler's work. But bones are placed, weights painted and keys set by eye, so a rig is what a window is needed for most.

hada and katachi have the same question, and there was to be one answer for all three (W5). hada gave it on the same day, for textures and for models: a program for what is written, and a list of steps for what the window makes ([hada's ADR 0023](https://github.com/MacCracken/hada/blob/main/docs/adr/0023-programs-and-lists.md)).

## Decision

**Both, as in hada.** What somebody writes is a program, as before. What is made in the window is **a list of steps, saved as data**.

- **A step is one call with its numbers**: a bone, a key, a part that follows a bone, a stroke of weights. For each there is a public function that does the same.
- **The list goes on from what is there.** That is an empty rig, or one that a program has made. So a window can set the keys of a rig whose bones a program puts where the model's parameters want them.
- **A program can load a list** with one call, and a list can be written out as a program, to go on with by hand. There is no way back.
- **The file is CYML or TOML**, both loaded and both saved, as kiran's scenes are. In CYML every step can have a note below its `---`.
- Bones, movements and parts are called by their names, as numbers change when one is taken out.

This replaces "rigs are part of the model's program" of ADR 0003 where a window is at work. Everything else in it stays, and so does its reason: a rig whose bones follow the model's parameters is a program.

## Consequences

- **Positive** — Taking back is taking the last step off, whatever it was, and the frontend needs one way to do that for shapes, surfaces and bones.
- **Positive** — A list from a stranger runs no code. A program does.
- **Positive** — A list can be compared and reviewed: a step is a few lines, with names in them.
- **Negative** — There is a file format to keep working. From 1.0.0 on, old lists have to open.
- **Negative** — A list comes from strangers and is read, so it has to be checked and fuzzed.
- **Negative** — A list made for one shape of a model doesn't follow its parameters. When the shoulders get wider, the bones of the list stay.
- **Neutral** — A vertex is called by its number in its part. When the model's program makes other vertices, the painted weights are on others. Weights by the shape are worked out anew, and are the better choice there.

## Alternatives considered

- **The glTF file as what the window saves.** It has bones, weights and keys, but in f32, with the easings worked into slopes, and nothing of how they came about: no "by the shape", and no way back.
- **The state instead of the steps**: all bones, weights and keys as they are in the end. It would be smaller after much work. But 10,000 vertices with four weights each are a megabyte that nobody can read, where "by the shape" is one step, and a rig of a program could not be under it.
- **Programs only**, or a window that writes programs. hada's ADR has why not.
