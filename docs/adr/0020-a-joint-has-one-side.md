# 0020 — A joint has one side, and a place out of reach is an error

**Status**: Accepted
**Date**: 2026-12-29

## Context

A hand is to be at a lever, or a foot on the ground. For a limb of two bones the lengths decide how far its joint bends. Two things are left open: to which side the joint points, and how the upper bone turns about itself. sharira's solver takes a point towards which the
joint goes, and turns each bone the shortest way. Then a kneecap points to where the shortest way takes it, and a shin may bend about any axis. sharira's 2.3 is to mend that (a hinge with an axis).

## Decision

- **A limb is made once** (`ayatsuri_limb`), with the side to which its joint points at rest. From then on it bends to that side and to no other, by 0° to 180° or the range it is given (`ayatsuri_limb_range`).
- **The upper bone turns so that its own side points to where the joint goes.** The lower one turns about the axis across both. So there is one answer for each place, and no jumps between neighbours.
- **The side goes along with what the limb hangs on.** Whoever wants another one says so at each call (`ayatsuri_reach_side`): an elbow that is held out.
- **A place out of reach is an error**, too far (`AYATSURI_ERR_FAR`) or too near (`AYATSURI_ERR_FOLD`), and the pose stays as it was. No bone gets longer.
- **The turns come from here, the angle from sharira** ([ADR 0007](0007-reaching-and-steps-are-shariras.md)). It is asked for one corner of a triangle, in a way that keeps clear of two of its gaps ([note 010](../architecture/010-how-sharira-is-asked.md)).
- **A bone in the joint that takes half of the bend** ([soft skins](../guides/soft-skin.md#an-elbow-that-bends-far)) belongs to the limb. The lines of the two long bones meet beyond it, at the same distance from both its ends, so the limb is one of two bones that are longer by
  that. For a given distance between the ends there is a formula for the bend. Such a limb is straight at rest.

## Consequences

- **Positive** — The end is within 2.4e-14 of the limb's length of its place, at 20,000 random ones, and within 8e-12 for a limb with a bone in its joint that is stretched to its last bit. The plan allowed 1.41 mrad until sharira's 2.3. Nothing of 4.1 waits for it any more.
- **Positive** — A soft arm with a bone in its elbow reaches as any other does.
- **Negative** — A hand that follows a target has to be asked whether it got there. A game that wants "as near as it can" moves the target itself.
- **Negative** — A thigh or a bone in the knee may grow, but only in all directions alike. Grown in one, it would bend what hangs on it.
- **Neutral** — When sharira gets its hinge, what is written here can go, if the results are the same.

## Alternatives considered

- **sharira's turns as they are.** At 20 of 3,980 moments of a trot a bone would not move at all, a foot would be 0.4 mm off, and a kneecap would point anywhere.
- **As near as it can, without an error.** A foot in the air looks like a mistake in the model, and nobody would say where it is.
- **A chain of any number of bones** (FABRIK). sharira has it, without a side for its joints. Nobody has asked for it; a tail or a tentacle will.
