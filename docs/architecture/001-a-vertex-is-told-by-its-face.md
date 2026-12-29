# 001 — A vertex of the file is told by its face

**Affects**: the test for bones in glTF (phase 2.2). The library itself has katachi carry the numbers ([ADR 0010](../adr/0010-katachi-carries-the-numbers.md)).

katachi's writer gives corners that agree in place, normal and texture place one vertex, and splits a mesh vertex whose corners don't agree. The mesh's numbers are not in the file. What stays the same, in katachi 0.1.0
and in its sources of 2026-12-28:

- a part is a mesh, and has one primitive for each material, in the order in which its faces first name them;
- in a primitive the faces come in their own order, and a face of n corners gives n − 2 triangles.

So a triangle's face can be counted off, and each of its three vertices is that corner of the face which lies in the same place, rounded to f32. Measured with `scripts/probes/src/bones.cyr` against a
writer that carries the numbers along:

| Mesh | Vertices | In the file | Not told by place alone | Not told by face | Wrong |
|---|---|---|---|---|---|
| Tube | 336 | 389 | 0 | 0 | 0 |
| Six shapes | 430 | 580 | 0 | 0 | 0 |
| Two lips that touch | 16 | 16 | **8** | 0 | 0 |
| mine-cart's cart | 60 | 170 | 0 | 0 | 0 |
| Ball | 10,114 | 10,447 | 0 | 0 | 0 |

The ball takes 9 ms. Every primitive of a mesh with a skin needs weights (glTF 2.0, §3.8.4), so a part gets them whole or not at all.
