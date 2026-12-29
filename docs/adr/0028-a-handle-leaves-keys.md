# 0028 — A handle leaves keys, and nothing else

**Status**: Accepted
**Date**: 2026-12-29

## Context

In a window one pulls a hand and wants the arm to follow. Other tools have constraints for that: a rule in the rig, which is worked out again in every frame. Then a movement needs the rule to be played, and it has to be worked out into keys before a game can have it. What is played there isn't what was in the window.

## Decision

**A handle works when it is pulled, and what it leaves is keys**, one for each bone that it moved, at the time that is shown.

- It begins at what the movement shows at that time.
- The keys are ordinary steps of the list, with an axis and an angle. What the window shows afterwards is what these keys say, and not what the handle had worked out. So the window, a file and a game have the same bits.
- One pull is one step to take back.
- There are two kinds of handles: a limb, whose bend is sharira's ([ADR 0007](0007-reaching-and-steps-are-shariras.md), [ADR 0020](0020-a-joint-has-one-side.md)), and a row of bones that bends as one. A single bone needs none: `ayatsuri_edit_aim` turns it to where the mouse is.
- A handle is a step of the list, so it is saved, and there again when the list is read. A program that is written from the list doesn't have it.

## Consequences

- **Positive** — glTF, soorat and kiran need to know nothing about handles.
- **Positive** — A pulled hand is within 0.05 µm of the place it was pulled to, by keys alone.
- **Negative** — Between two keys the bones turn evenly, and a hand that is at two places at two times doesn't go straight from one to the other. Where it has to stay in one place, `ayatsuri_hold` puts as many keys as that takes ([ADR 0021](0021-feet-stay-in-every-gait.md)); a window has no step for that yet.
- **Negative** — When a bone gets another place later, the keys stay, and the hand is elsewhere. It has to be pulled again.

## Alternatives considered

- **Rules that are worked out in every frame.** They would have to go through soorat into every game.
- **Keys for the place of the hand**, from which the arm is worked out later: the same, for one kind of rule.
