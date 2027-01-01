# 0029 — A rig from a file keeps the file's numbers

**Status**: Accepted (its name by the maintainer, 2026-12-31)
**Date**: 2026-12-31

## Context

A game loads its figures from glTF files, with soorat. Until now only movements that a program made itself could be mixed here. kiran needs the others, too (roadmap, 7.1).

The bones of a file aren't like those that are made here. Modelers turn each bone along its limb, Blender for one, so at rest a bone has a turn, and it can have a size. Bones come in any order, hang on something that is no bone, and the surface can have been bound to them in another pose than the one in which they rest. A rig that is made here has none of that: its bones have the directions of the model, and at rest nothing moves ([ADR 0011](0011-rest-is-exact.md)).

## Decision

**One call, `ayatsuri_from_soorat(r, skeleton, above, clips, n)`, makes a rig with its movements from soorat's records.** It is in the bundle for games, and soorat reads the file. The bones are copied. The keys stay where soorat has them, so the file has to stay as long as the rig.

**In such a rig a pose holds the whole way, turn and size of a bone, as the file has them**, and not what differs from rest. Every f32 of soorat's player goes through a pose as it is. What is at rest keeps its bits in soorat's joints.

**What a game adds comes to rest all the same**: its own keys, `ayatsuri_turn` and `ayatsuri_add`. Only these three ask what rest is.

**The second bundle refuses such a rig** (`AYATSURI_ERR_LOADED`). Binding, reaching and steps count on bones with the directions of the model. Nor can the bones and keys of a file be changed.

## Consequences

- **Positive** — One movement alone plays as soorat plays it, bit for bit: 3,000 moments of 250 random files. So a game that goes over to this library sees no change where nothing fades.
- **Positive** — It makes no difference how a file turns its bones. The same figure with bones turned in any way looks alike within a millionth of a metre, in fades, in step, and with one movement over another. That much its f32 numbers leave open.
- **Positive** — Marks, leads and movements of a game's own work on it as on any other rig.
- **Negative** — soorat doesn't tell the names of bones. They are called "joint 0" and so on, by the list in the file, until the game names them (`ayatsuri_bone_rename`). soorat is asked for the names (R14 of the [plan](../development/plan.md#5-requests-to-other-projects)).
- **Negative** — A hand of such a figure can't reach for anything yet.
- **Neutral** — A turn in a key that isn't as long as 1, which glTF forbids, is made so here. soorat plays it as it is.

## Alternatives considered

- **Bones with the directions of the model, as they are here**, and every key changed for them. All of this library would work on such a rig. But each key would be rounded once more, and a figure would no longer play as before.
- **A pose that holds what differs from rest**, as for rigs that are made here. Then every turn is multiplied twice on its way through, and small numbers lose their last bits.
- **A reader for files of our own.** soorat has one that knows every trick of the format, and a game has it already.
- **Another name**: `ayatsuri_load`. It reads no file, and `ayatsuri_edits_load` does.
