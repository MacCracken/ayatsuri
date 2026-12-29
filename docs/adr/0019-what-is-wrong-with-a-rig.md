# 0019 — What is wrong with a rig, in numbers

**Status**: Accepted
**Date**: 2026-12-29

## Context

`check` is to find four mistakes in a rig: a vertex without a bone, more than four bones, a joint that gets too thin, and one that bends too far. The first is plain. For the others somebody has to say how thin is too thin.

## Decision

| Name | It is there when |
|---|---|
| `loose_vertex` | a vertex follows no bone |
| `too_many_bones` | a vertex that was bound by its shape lost more than **a quarter** of its weight to the limit of four ([ADR 0017](0017-less-the-fifth-and-the-rest-by-squares.md)), or a fifth bone was asked for by hand |
| `thin_joint` | a vertex between bones keeps less than **a third** of its volume in a pose |
| `bent_too_far` | a face looks away from where its bones have turned it: it is inside out |

- **Volume** is the determinant of the mean matrix by which the vertex goes, by the smallest of its bones' own. Half and half between two bones at an angle θ it is cos²(θ/2): 0.75 at 60°, a half at 90°, a quarter at 120°, nothing at 180°. A third is reached at 109.5°, whatever the shape of the joint and whichever way it turns.
- **Inside out** depends on the shape. In a tube whose weights go over within r on both sides of a joint, the inside folds when tan(θ/2) reaches r divided by the tube's radius: at 90° when they are the same, and weights from the shape are about like that.
- They are looked for in every movement of the rig, at each key and halfway to the next, where the turn of a bone has its extremes. For poses that only a game makes there is `ayatsuri_check_pose`.
- There is one problem of a kind for each part, and for joints for each bone and movement, with the moment when it is worst. A joint is called after the later one of its two bones, as that is the one that hangs on the other.
- `check` of a model says what katachi finds, and then this. With `--json` those are two lines with an object each.

## Consequences

- **Positive** — The limits can be worked out on paper, and are tested on both sides: twisted by 109° and by 110°, bent by 92° and by 93°, a spine with bones of 0.75 and of 0.68 radii.
- **Positive** — An elbow that bends by 120° is told to need help, and with a half-turned bone in it, 60° and 60°, it isn't.
- **Negative** — A sleeve may be meant to crease. Then `bent_too_far` is wrong about it, and there is no way yet to say so.
- **Negative** — That two different parts of the surface go through each other, a hand through a hip, isn't looked for.

## Alternatives considered

- **How thick the joint still is**, measured across. That needs to know what is across in every shape.
- **A limit for the angle.** It says nothing about sizes, and nothing about how far the weights go.
- **Looking at even times.** A key can lie between them.
