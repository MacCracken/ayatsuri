# 0021 — Feet stay in every gait, and there are as many keys as that takes

**Status**: Accepted
**Date**: 2026-12-29

## Context

sharira knows when each foot is down in six gaits, and where. But a foot that is down goes back by half of the stride, while the body goes ahead by `down` × stride, the part of the cycle in which the foot is down. Only the trot has a half there. In the others a foot slides by up to a metre
([note 004](../architecture/004-what-keeps-a-foot-still.md)). sharira's 2.4 is to mend that, and 4.4, the other gaits, was to wait for it.

And between two keys the bones turn evenly, so that a foot strays from its place even when it is right at both.

## Decision

- **sharira is told 2 × `down` times the stride.** Half of that is `down` × stride, which is how far the body goes. Nothing else in its answer depends on the stride. So all six gaits are right with sharira 2.2.0, and 4.4 doesn't wait.
- **A movement gets as many keys as it takes** for the end of a limb to stay within a given distance of its place: for steps a two thousandth of the hips' height, 0.6 mm for a horse. The movement is asked how far the end strays, as soorat plays it, and only where that is too far does it
  get more keys. In the air a tenth of the foot's height comes on top, so that it saves keys there and still never goes into the ground.
- **The body moves first, and the limbs allow for it.** Whoever wants a trunk that bounces or nods writes that into the movement, and then lets it step. The same holds for a hand on a lever (`ayatsuri_hold`).
- **A movement of steps is one cycle on the spot**, and its end is its beginning, bit for bit. How fast the figure goes ahead is a number beside it (`ayatsuri_steps_speed`).
- **The body goes down as far as the caller says.** `ayatsuri_gait_low` works out how far that is for a knee that stays bent by some degrees. Straight legs reach only what is right under them.
- **A smaller figure takes shorter and quicker steps**: as long as its hips are high, and as quick as the root of that (Alexander and Jayes, 1983: animals of all sizes move alike when speed² / (g × hip height) is the same). sharira doesn't say for which height its gaits are. We take 1.2 m for four
  legs and 0.9 m for two. Its walk is then at 0.19 and its trot at 0.83, and horses change from one to the other at 0.35 (Griffin and others, 2004).

## Consequences

- **Positive** — In all six gaits a foot that is down is within 0.42 to 0.58 mm of where it was put, between keys and at them, also after ten hours. That takes 47 to 69 keys for each leg in a cycle. As many keys at even distances would be 190 to 270.
- **Positive** — The same call keeps a hand on a lever while the body leans.
- **Negative** — When sharira's 2.4 lets a foot go back by `down` × stride itself, ours has to be told less. `tests/step.tcyr` fails then for five gaits, so nobody will miss it.
- **Negative** — A foot is put down as sharira has it: at full speed and level. A heel that comes down first is not in it.
- **Neutral** — 0.6 mm are not to be seen, but a number in a file is a promise. `within` in the gait changes it.

## Alternatives considered

- **Wait for sharira's 2.4.** Its feet would be the same, as they have to stand still.
- **Say where a foot is ourselves.** Two libraries would know what a trot is ([ADR 0007](0007-reaching-and-steps-are-shariras.md)).
- **60 keys a second.** For the trot of the probe that gave 0.73 mm, but more where a knee is nearly straight, and too many everywhere else.
- **Soft keys.** The slopes of a glTF curve would save keys. Blender drops them ([note 009](../architecture/009-what-blender-leaves-out.md)), and then feet slide.
- **Lower the body by ourselves.** A figure that sinks without being told looks like a mistake.
