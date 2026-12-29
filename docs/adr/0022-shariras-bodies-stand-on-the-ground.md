# 0022 — sharira's bodies stand on the ground, with names that people use

**Status**: Accepted
**Date**: 2026-12-29

## Context

sharira makes a skeleton for a body plan and a mass. As a rig for a model it can't be taken as it is (2.2.0):

- its bones are called `limb_0_upper`, and nobody knows which one that is;
- the back goes straight up, on four legs as well. The forelegs hang from its middle and end in the air above the hind ones;
- a body on two legs has its only two limbs in the middle of its back;
- it is large. All its lengths go with mass^0.33, and for a horse of 500 kg the hips are at 2.33 m, about twice as high as a horse's.

## Decision

- **`ayatsuri_body` takes the bones from sharira**, how many there are and how long, and changes only where they hang and what they are called.
- **On four legs the back lies**: what goes up in sharira goes ahead. **On two, the legs hang on the pelvis.**
- **It stands on the ground**, y = 0, with straight legs, in the middle between its feet. It looks along Z, as a glTF model does, and its left is where X is. sharira's first limb is the left one, as in its gaits.
- **The caller may say how high the hips are.** The proportions stay.
- **Names**: pelvis, spine 1 and on, head; left thigh, left shin, left foot; and on four legs left upper arm, left forearm, left forefoot and left hind foot. In front an elbow points back, and behind a knee points ahead.
- **Only two and four legs.** Of the other six plans, two have no limbs, and the rest have all but two of theirs in one place, on the pelvis.
- **The limbs for the steps come with it**, with feet that stay level and the range of sharira's human knee, 0° to 135°.

## Consequences

- **Positive** — A figure that walks takes one call for its bones and four for each gait. A cat, a horse and a person do all their gaits, and their feet stay (`tests/body.tcyr`).
- **Negative** — A person has no arms (R10), and a neck is the end of a straight back. Bones can be added to the rig as to any other.
- **Neutral** — When sharira lays its bodies down itself, or hangs legs on the pelvis, `tests/body.tcyr` says so.

## Alternatives considered

- **sharira's skeleton as it is.** It is right for its muscles and masses, for which it doesn't matter where the back goes.
- **Bodies of our own.** Then two libraries say what a cat is made of ([ADR 0007](0007-reaching-and-steps-are-shariras.md)).
- **A real horse's sizes** for its mass. There are tables, but it is sharira that would have to cite them.
