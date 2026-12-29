# 0018 — What lies on a body is bound like it

**Status**: Accepted
**Date**: 2026-12-29

## Context

Warmth goes along a surface, and to a bone only on a way that stays inside. A belt, a helmet or a button is a surface of its own. In a part of its own it finds the bones by itself, but not as the body beside it does: with a leg forward by 60° a belt that hung 5 mm away was 7 mm inside the thigh. In one part with
the body it sees no bone at all, for the body is in the way. The plan named Dionne and de Lasa, *Geodesic Voxel Binding for Production Character Meshes*, 2013, for such meshes: they fill the figure with cubes and let the distance go through those.

## Decision

1. `ayatsuri_bind_like(s, part, body)`: each vertex takes the weights that the body has at the nearest place on its surface, at rest, and is brought down to four bones as in [ADR 0017](0017-less-the-fifth-and-the-rest-by-squares.md). A face with more than three corners is looked at as four or more triangles around its middle, as for the warmth.
2. A piece that no bone warms isn't guessed at. `ayatsuri_bind_warm` stops with `AYATSURI_ERR_COLD` and names the part and the first vertex of the piece, and nothing is bound.
3. No cubes.

Measured in five poses (arm up 80°, arm forward 90°, leg forward 60°, head turned 60°, chest bent 40°), on a figure with 4.5 cm from vertex to vertex:

| | Its distance to the body changes by | The nearest it gets | Its own shape changes by |
|---|---|---|---|
| Belt, 5.4 mm away, like the body | 2.0 mm | 4.7 mm | bends with the leg |
| Belt, by its own shape | 13 mm | **7 mm inside** | |
| Belt, to the spine alone | 42 mm | 11 mm inside | 0 |
| Helmet, 7.1 mm away, to the head alone | 14 mm | 3.9 mm | 0 |
| Helmet, like the body | 0.5 mm | 6.9 mm | 10.6 mm |

So soft things are bound like the body, and hard ones to one bone. The head moves in its helmet, as it follows the arms a little.

## Consequences

- **Positive** — Clothes keep their distance in every pose, for a reason that can be seen: they follow the same bones.
- **Positive** — Skins with holes work as they are. A hole of 12 cm in the belly changes the weights at its rim by 0.11 at most.
- **Negative** — What lies on the body has to be a part of its own, and has to be bound again after the body is.
- **Negative** — Far away from the body the nearest place can jump, from one leg to the other for the hem of a skirt, and so can the weights. Cloth like that is [tawami's](../development/plan.md) task.

## Alternatives considered

- **Cubes**, as in the paper. They give a belt weights of its own, which again aren't those of the body under it. And a cube is either inside or not: the result hangs on where the grid lies.
- **Warming what is cold by its nearest bone.** That is the guess that phase 3.3 rules out: a button on the belly would follow the thigh.
