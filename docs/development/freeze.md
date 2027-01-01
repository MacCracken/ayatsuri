# Questions for the freeze

**All of it is decided**: the maintainer took the eleven recommendations as they stand here, on 2026-12-31, and they are in 0.9.0. What is frozen since then, and what isn't, is [ADR 0036](../adr/0036-what-is-frozen.md). F9 waits until kiran begins with hair.

This is what the hardening came across in names and calls, and what [kiran](https://github.com/MacCracken/kiran) said to it, whose agent was asked the same day. There were 225 public calls then: 89 in the bundle for games, and 136 more for making models. No other project called one that changed. How many places changed here, is in the last column.

## Names and calls that change

| # | What is uneven | Recommended | kiran | Places |
|---|---|---|---|---|
| F1 | **Three calls about bones don't say so**: `ayatsuri_end`, `ayatsuri_cold`, `ayatsuri_find`. Movements and hair have `ayatsuri_clip_find` and `ayatsuri_hair_find` | `ayatsuri_bone_end`, `ayatsuri_bone_cold`, **`ayatsuri_bone_find`** | yes, and the third is its addition. With names from files (F5) it becomes the call about bones that games use most | 33 and 68 |
| F2 | **Problems of a report are counted from 0**, and everything else of ours from 1 | from 1, and 0 is none | no objection: one rule within a library is worth more than being like kiran, which counts from 0 | 15 |
| F3 | **An unknown kind of problem is called "refused"**, which is the name of a real one | **`"unknown"`**. It was to be 0 | not 0: whoever prints the answer would read address 0. kiran says "Unknown" and hada "unknown". katachi says "refused" as well, and is frozen | 15 |
| F4 | **A root on a triangle of a file can't be checked**, as the call doesn't say how many vertices there are | `ayatsuri_root(&h, vertices, n, a, b, c, u, v)`, **in the order of `ayatsuri_capsules_fit`** | yes. It has the number for each piece of a model. For a badge or an arrow on the skin | 13 |
| F6 | **Six steps of a list are called otherwise than the calls that they stand for**: `ayatsuri_edit_run` for `ayatsuri_bind_run` | `edit` in front of the name of the call, without exception: `ayatsuri_edit_bind_run`, `_bind_warm`, `_bind_like`, `_bind_vertex`, `_bind_weights`, `_key_set` | yes. It calls none of them | 28 |
| F7 | **The preview of hair** is called after growing, and what it does is combing | `ayatsuri_hair_comb` for `ayatsuri_hair_grow` | yes. It calls it not | 8 |

Lists that windows have saved stay as they are: the words in them don't change. **Programs that were written out from a list** (`ayatsuri_edits_program`) call `ayatsuri_find`, and some `ayatsuri_end` and `ayatsuri_cold`. They have to be written out again, or these names replaced ([moving to 0.9](../guides/moving-to-0.9.md)).

## Calls that are added

| # | What is missing | Recommended | kiran |
|---|---|---|---|
| F5 | **Bones of a file are "joint 7"**, though soorat 2.4.3 knows their names | **A second call**: `ayatsuri_bone_names(&r, nodes, node_count, joint_nodes)`. It was to be two more arguments for `ayatsuri_from_soorat`, which now stays as it is | for the second call: names can fail by themselves, and two zeros in a call say nothing. With the count, for the reason of F4. It would keep these three of a model for its 2.4.0 anyway |
| F8 | **How far a movement leads can't be asked.** The bundle for kiran reads it by a private name | `ayatsuri_clip_lead(&c, out)`: four numbers, as `ayatsuri_lead` takes them | needs it before the freeze |
| F9 | **A game that keeps a file's hair has to keep the whole file**, as `ayatsuri_hair_read` wants all of it | a call that says where the hair's block lies in a file, **when kiran begins with hair**. An addition is no change, so it can come after the freeze | agrees that it can wait |

What `ayatsuri_bone_names` does where a file is unclear, as recommended together with kiran:

- A bone without a name, or whose name has a zero byte within, stays "joint 7". The 7 counts from 0, as soorat's joints do, while the numbers of bones count from 1. That is said in the comment and in the guide.
- Of two bones with one name the one with the lower joint number has it, and the other stays "joint 9".
- A name from the file goes before one that is made up. When a file calls a bone "joint 7" and bone 7 has no name, that one is "joint 7 (2)".
- All names or none: when it fails, they are as before, and the rig has no error from it.
- The names are copied, so the file can go.
- The bundle for games stands on soorat's core, which doesn't know these nodes. Their layout is written down here, and a test compares it with soorat's.

## Promises that are written into the comments

| # | What | Did it hold already? |
|---|---|---|
| F10 | `ayatsuri_play_drop`, `_pose_drop`, `_capsules_drop`, `_roots_drop` and `_hair_drop` may come **after the rig is gone**. kiran relies on it when a model leaves | yes: they only free what is their own. A test under poisoned memory would hold it |
| F11 | **Several threads** may tick, show and ask different plays and poses of one rig at the same time, as long as nobody changes the rig. kiran wants it for its 2.0.3 | **with one exception**: a movement that a program made is got ready at its first use, which writes into it. So `ayatsuri_go` or `ayatsuri_at` has to have met each such movement once before. Those from files are ready. The promise would say so, and a test with threads would hold it |

kiran finds the rest right as it is: f64 beside its f32, error codes, 0 for none, and who frees what.

## What it takes besides

Two projects under `tests/` take newer releases, by the maintainer's word. The library's own pins stay.

- `tests/others`: **soorat 2.4.3** in place of 2.4.1, for the names of bones (F5)
- `tests/kiran`: **kiran 2.0.1** in place of 2.0.0, with what that is released with. The bundle that is handed over had to change for it ([R15](plan.md#r15-in-full))
