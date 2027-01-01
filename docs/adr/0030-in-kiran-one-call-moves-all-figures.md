# 0030 — In kiran one call moves all figures, and steps keep up with the game

**Status**: Accepted (the maintainer, 2026-12-31)
**Date**: 2026-12-31

## Context

kiran 2.0.0 is done, and its `KiranAnimState` says which animation somebody plays, when the next one begins and how long the blend takes ([ADR 0009](0009-kirans-animstate-is-ported-as-it-is.md)). kiran mixes both by itself then, part for part. Its figures are to go over as they do here ([ADR 0024](0024-a-fade-plays-one-movement.md)).

Two things had to be decided, and both are seen in games.

- **Who tells this library that time passes.** A game calls `kiran_anim_tick` for each figure, and kiran looks at the states when it draws. So kiran alone could fade by itself when it draws. But then a game hears of a footstep, and of where a movement leads, only after the picture.
- **Who decides how far a figure gets.** kiran's walkers move a figure along its path, around others. Here a movement can lead a figure.

## Decision

**A bundle of kiran's, `kiran-movement`, moves all figures with one call.** `kiran_movement_run(world, seconds, err)` takes the place of `kiran_anim_tick`, for everybody who has a `KiranAnimState`. A game that doesn't call it stays as it is. The bundle belongs to kiran and is handed over as [a file that is tried here](../../tests/kiran/src/movement.cyr) (R15 of the [plan](../development/plan.md#5-requests-to-other-projects)).

**The state says which, and the play says how.** An animation goes over into the next with `ayatsuri_go_from` in the tick in which its blend begins, within the seconds of the blend. Two that loop and have the same marks change over in step, with the foot that comes next. Time is counted here. Whatever a game changes in the state itself, or loads, is taken over in the next frame.

**As long as a figure plays one animation from its beginning, kiran poses it as before.** So nothing changes where nothing fades, bit for bit.

**The game leads, and steps keep up.** A movement that has been told how many metres a cycle is (`ayatsuri_lead`) goes as fast as the game has moved the figure in this frame. `kiran_movement_lead(world, entity, 1)` turns that around for a leap or a climb: then the figure goes where its movement leads it.

## Consequences

- **Positive** — Tried with kiran 2.0.0's released bundles: 800 pictures with four fades have the bones that this library gives by itself, bit for bit, and 1,800 with one movement those that kiran gave before.
- **Positive** — Sent along a path by kiran's walkers at 0.6, 1.0 and 1.4 m/s, a figure's feet slip by less than 0.2 mm while they are down.
- **Positive** — 300 m by its own steps are 300 m, as nearly as kiran's f32 can say it.
- **Negative** — A game that wants this changes a line, and says once for each walk how many metres a cycle is, as a glTF file has no place for that.
- **Negative** — While a figure turns on the spot, or fades from walking into standing, its feet slide as before.
- **Neutral** — Animations can go backwards in kiran. So movements can here as well, since this phase (`ayatsuri_speed` below 0).

## Alternatives considered

- **By itself when it is drawn.** No line of a game changes, but marks and leads come a frame late, and kiran has to note how much time has passed.
- **The steps lead always.** Feet stay best, but a figure misses the spot it was sent to, and cuts corners into walls.
- **The game leads always.** Then a leap that goes 3 m ahead has to be moved by the game itself.
- **The bundle here.** It calls what is inside of kiran's bundle for models, and kiran has its rules for what depends on what.
