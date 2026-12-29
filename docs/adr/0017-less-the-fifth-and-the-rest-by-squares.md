# 0017 — Down to four bones: less the fifth, and the rest by squares

**Status**: Accepted
**Date**: 2026-12-29

## Context

A vertex follows four bones at most ([ADR 0005](0005-four-bones-blended.md)), but in a figure's trunk seven have a weight. Keeping the four largest tears the surface, because two neighbours keep different ones ([note 003](../architecture/003-cutting-to-four-tears.md)). Phase 3.2
asks that no edge gets longer than twice what it gets with all bones, when an arm is raised by 80° or a leg goes forward by 60°, and that a finer mesh doesn't make it worse.

## Decision

With a vertex's weights w₁ ≥ w₂ ≥ … that sum to 1:

1. The fifth is taken off the first four: aᵢ = wᵢ − w₅. So a bone has faded to 0 where another takes its place.
2. What is missing, 1 − Σa, goes to the same four by the squares of the a: wᵢ′ = aᵢ + (1 − Σa) · aᵢ² / Σa².

Step 2 is new. The probe shared evenly, wᵢ′ = aᵢ / Σa. In the middle of the back Σa is 0.42, so a bone that was just fading in grew more than twice as steeply as it should. By squares, the missing weight goes to those bones that are far from fading.

Measured on the probe's figure in quads: how many times longer an edge gets than with all bones, at most.

| Vertices | Pose | The four largest | Less the fifth, evenly | **By squares** |
|---|---|---|---|---|
| 9,980 | arm raised by 80° | 4.07 | 2.07 | **1.60** |
| 27,874 | | 6.34 | 1.86 | **1.45** |
| 9,980 | leg forward by 60° | 3.48 | 1.31 | **1.19** |
| 27,874 | | 6.07 | 1.35 | **1.18** |
| 9,980 | arm forward by 90° | 4.82 | 2.43 | **1.83** |
| 27,874 | | 7.70 | 2.14 | **1.64** |

A weight below a millionth is not kept. In a file's f32 it could end as a bone with weight 0, which glTF doesn't allow.

## Consequences

- **Positive** — Two lines of arithmetic for each vertex, which look at nothing around it. A second program gets the same within 3e-15.
- **Negative** — Four bones can't be where fifteen would be: with an arm raised by 80° a place on the back is 32 mm away from there. No way tried here changed that, as it is the arm's weight of 0.14 in the middle of the back that has to go.
- **Negative** — The head's weight in the trunk goes further off than before, 31 mm instead of 18 with the head turned by 60°.
- Each vertex notes how much of its weight others had (`lost`), for `ayatsuri_check` in phase 3.4.
- Five bones with exactly the same weight leave nothing. Then the first four have a quarter each. In a real mesh that is a single point at most.

## Alternatives considered

- **Solving the warmth again**, each bone only where it is among the four. The same edges get 2.12 times as long, for each bone fades within a narrow rim; and it takes one more system for each bone.
- **Other powers**: 1 − (w₅/w)ᵖ in step 1, and other powers in step 2, 19 pairs in all. None is better in all poses. Higher ones in step 2 give nearly everything to the largest bone, and tear where two are almost equal.
- **Fitting the weights to example poses** (Landreneau and Schaefer, *Poisson-Based Weight Reduction of Animated Meshes*, Computer Graphics Forum 29(6), 2010; only its abstract was read). It needs poses before there are any.
