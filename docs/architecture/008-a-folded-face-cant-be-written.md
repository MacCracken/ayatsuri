# 008 — A folded face can't be written

**Affects**: a model in a pose (phase 1.3), and files of it.

A face with three or four corners can be bent into any shape. One with more, such as the lid of a cylinder, is cut into triangles by katachi when it is written, and for that its outline must not cross itself. A pose crosses it when the
corners of one face follow different bones far enough apart: move one corner of a lid across to the other side and beyond, and `katachi_check` and `katachi_glb` refuse the mesh (`tests/bend.tcyr`, "a pose that katachi can't write").

Two things follow:

- The bend itself is right and returns no error. The mesh gets one afterwards, from katachi, and **keeps it**: nothing after that is moved or written ([katachi's ADR 0009](https://github.com/MacCracken/katachi/blob/main/docs/adr/0009-errors-stay-in-the-mesh.md)).
  A program that writes many pictures should stop there.
- A lid that follows one bone moves as a whole and can't fold. In a file with bones (phase 2.2) the question doesn't come up: there the mesh is written at rest.
