# 0034 — Combed hair is a chunk of its own in the file

**Status**: Accepted (the maintainer, 2026-12-31)
**Date**: 2026-12-31

## Context

Loose hair has to get from the program or the window in which it is combed into a game. glTF has no words for strands. A figure is one file today, and a game hands its bytes to soorat and to this library.

## Decision

**The hair lies in the `.glb`, as a chunk of type `HAIR` behind the other two.** A binary glTF file may have more chunks, and whoever doesn't know one passes over it (glTF 2.0, 4.4.3). So the figure stays one file, which everybody can open.

**`ayatsuri_hair_read(&h, &rig, bytes, len)` takes it from the same bytes.** What comes out fits tawami as it is: `t.places` is what `tawami_hair` takes, and `ayatsuri_hair_roots_at` gives what `tawami_hair_lead_each` takes.

**It says all of it in glTF's own terms.** A root is a triangle with places, `JOINTS_0` and `WEIGHTS_0`, not a number of a face that another program could have moved. The joints are those of the file's skin.

**It can grow.** The form has a number, and each head of hair says how long it is. What is added behind what is known today is passed over by a reader of today.

**The strands are in it, not the locks.** A game does no combing. The locks stay in the list or the program.

**A preview goes the same way**: `ayatsuri_hair_comb` makes the block and reads it. So a window can't show other hair than a game gets.

The form is at the head of `src/tress.cyr`, and `tests/reference/hair.py` reads it by those words alone.

## Consequences

- **Positive** — soorat, kiran and the reference reader load the file as before. In a game the roots are where the model has them within 2e-15 m.
- **Positive** — 300 strands of 16 links are 92 KB.
- **Negative** — Khronos's validator warns of a chunk that it doesn't know (`GLB_UNKNOWN_CHUNK_TYPE`). It has no error.
- **Negative** — A program that reads the file and writes it again, such as Blender, drops the hair.

## Alternatives considered

- **A file beside the `.glb`** — no warning, but two files that can get lost or out of step.
- **An extension of glTF, or `extras`** — stays in the JSON, where numbers are text, or needs accessors that no program uses, which the validator marks as well.
- **Strands as lines of a mesh** — any viewer would show them, as thin lines without light, and a game would draw them twice.
