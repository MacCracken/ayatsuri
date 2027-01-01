# Changing a rig in a window

A program makes a rig from its first bone to its last key. A window comes back to it: a bone is put right, a weight painted, a key dragged along, and half of it taken back again. For that there is a list of steps ([ADR 0026](../adr/0026-programs-and-lists.md)). It is in the second bundle, `dist/ayatsuri-rig.cyr`.

[window.cyr](../examples/models/window.cyr) does everything on this page without a window: the places of the mouse are written down in it.

## The list

```cyrius
var e: AyatsuriEdits;
ayatsuri_edits(&e, &r, &s);                      # for a rig and its skin; 0 when there is no surface yet

ayatsuri_edit_bone(&e, "forearm", upper, 0.28, 0.0, 0.0);
ayatsuri_edit_bone_end(&e, hand, 0.7, 0.0, 0.0);
ayatsuri_edit_bind_warm(&e, skin);               # the skin follows its bones by its shape

ayatsuri_edit_back(&e);                          # it doesn't any more
ayatsuri_edit_again(&e);                         # and does
```

The rig may be empty, or one that a program has made. The list goes on from there, so a program can put the shoulders where the model's parameters want them, and a window does the rest.

- **A step is one call with its numbers**, and does what a public function without `edit` in its name does.
- **What is refused changes nothing**, and leaves no error in the rig. The call gives the code, `ayatsuri_edits_why(&e)` the text, and `ayatsuri_edits_about(&e)` the name of the bone, the movement or the part that it is about, or 0.
- **What is taken back leaves the rig that was there, bit for bit**: bones, keys, marks and weights. It can be done again until something new is done.
- **Nothing else may change the rig** while a list is on it. When the list is dropped, the rig stays.

| What | Steps |
|---|---|
| Bones | `ayatsuri_edit_bone`, `_bone_to`, `_bone_rename`, `_bone_hang`, `_bone_remove`, `_bone_end`, `_bone_cold` |
| Movements | `ayatsuri_edit_clip`, `_clip_rename`, `_clip_lasts`, `_clip_remove`, `_mark`, `_mark_remove`, `_lead` |
| Keys | `ayatsuri_edit_key_set`, `_key_when`, `_key_ease`, `_key_remove` |
| What the surface follows | `ayatsuri_edit_bind`, `_bind_run`, `_bind_vertex`, `_bind_weights`, `_bind_warm`, `_bind_like` |
| Hair | `ayatsuri_edit_hair`, `_lock`, `_lock_to`, `_lock_remove`, `_hair_length`, `_hair_parting`, `_hair_waves` ([hair](hair.md)) |
| Handles | `ayatsuri_edit_limb`, `_chain`, `_handle_remove` |
| What the mouse does | `ayatsuri_edit_aim`, `_pull`, `_bend`, `_turn`, `_shift` |

A bone that is taken out leaves its children to its parent, and what followed it as well. After that, and after hanging a bone on another, bones may have other numbers: find them by their names. A pose or a player ([mixing](mixing.md)) that was made before is to be made anew. A movement keeps its address, even when it is taken out and put back.

`ayatsuri_keys` and `ayatsuri_key_get` read the keys, for a line of time with a mark for each.

For a menu or a history: `ayatsuri_edits_done` is how many steps are done, `ayatsuri_edits_kept` how many there are with those that can be done again, and `ayatsuri_edits_kind` and `ayatsuri_edits_name` say what each does and to what. `ayatsuri_step_word` has a word for the kind. `ayatsuri_edits_drop` frees the list.

## The mouse

The mouse takes hold of the forearm at a point of the surface, and moves. Each time, the step before is taken back and done again with the new place. So a drag is one step in the end, however long it was:

```cyrius
if (dragging == 1) { ayatsuri_edit_back(&e); }
ayatsuri_edit_aim(&e, c, forearm, seconds, &held, &mouse, AYATSURI_SOFT);
dragging = 1;

ayatsuri_at(c, seconds, &p);                     # what the movement shows now
ayatsuri_bend(&s, AYATSURI_ALL, &p);             # and the mesh is the figure in that pose
```

With 10,000 vertices and 15 bones that takes 7.7 ms on one core of a busy machine, of a frame's 16.7. Nothing is written to a disk.

`held` is where the mouse took hold, in the model as it stood at that time, and `mouse` where it is now, as far away from the eye. The bone turns by the smallest turn that brings the one into the line to the other.

To let several steps be one, put them between `ayatsuri_edits_begin(&e)` and `ayatsuri_edits_end(&e)`.

## Handles

A handle is one thing to pull that moves several bones ([ADR 0028](../adr/0028-a-handle-leaves-keys.md)).

```cyrius
ayatsuri_edit_limb(&e, "left hand", upper, hand, 0.0, 0.0, -1.0, 0.0, 150.0, 0);     # its elbow points back
ayatsuri_edit_pull(&e, "left hand", c, seconds, 0.2, 0.3, 0.1, AYATSURI_SOFT);       # the hand is there now

ayatsuri_edit_chain(&e, "back", low, chest);
ayatsuri_edit_bend(&e, "back", c, seconds, 1.0, 0.0, 0.0, 30.0, AYATSURI_SOFT);      # each bone by its share
```

- **A limb** is a thigh and a shin, or an upper arm and a forearm ([steps](steps.md)). Its joint bends to the side that was named, and as far as the two numbers after it allow, in degrees. A 1 at the end keeps a foot level. A place out of reach is refused.
- **A row** bends as one: a back, a neck, a tail.
- **What is left are keys**, for the turn of each bone at that time. A movement never needs a handle to be played.
- A handle is a step, too, so it is saved with the others. It keeps to its bones when they get other names. `ayatsuri_handle_name(&e, i)` goes through them, and `ayatsuri_handle` tells the bones, to draw each where its last bone is.

## Weights by hand

```cyrius
ayatsuri_edit_bind_weights(&e, part, bone, n, &vertices, &weights);  # one stroke of a brush
```

Each vertex follows the bone by the weight that is given, from 0 to 1. Its other bones share the rest as they shared it before, so that all of them sum to 1. A vertex follows four bones at most: for a fifth, the least of the four goes. When there is no other bone to take the rest, the bone keeps all of it.

## Undo for the whole window

A window has one undo for shapes, surfaces and bones, for example with [muharrir](https://github.com/MacCracken/muharrir)'s commands. One that stands for a step of this list needs no more than the two calls:

```cyrius
fn rig_again(e, target): i64 { return ayatsuri_edit_again(e); }
fn rig_back(e, target): i64 { return ayatsuri_edit_back(e); }
```

`apply` is the first and `reverse` the second, `data` is the address of the list, and the command is pushed after the step is done (`muharrir_command_history_push`).

## The file

```cyrius
ayatsuri_edits_save(&e, "arm.cyml");
ayatsuri_edits_read(&e, "arm.cyml");             # into a new list, on the same beginning
```

It is CYML, or TOML when the name ends with `.toml`, and holds the steps that are done:

```cyml
ayatsuri = 1

[[entries]]
kind = "bone"
name = "forearm"
parent = "upper arm"
at = [0.28, 0.0, 0.0]

[[entries]]
kind = "key"
movement = "wave"
bone = "forearm"
time = 0.5
turn = [0.0, 0.0, 1.0, 60.0]
ease = "soft"
---
A note, which nobody but people reads.
```

- `turn` is an axis and an angle in degrees, as in a program.
- A list that is read makes the rig that was saved, to the last bit.
- The note of a step stands below its `---`; `ayatsuri_edits_note` sets it. In TOML it is the key `note`. Comments with `#` are read over, and gone when the list is saved again.
- A key that a step doesn't have is an error, and so is a step that can't be done. Then nothing of the file is done. `ayatsuri_edits_line` and `ayatsuri_edits_entry` say where, and `ayatsuri_edits_why` what.

The kinds and their keys:

| `kind` | Keys |
|---|---|
| `bone` | `name`, `parent` (without it: none), `at` |
| `bone-to`, `bone-end` | `bone`, `at` |
| `bone-name` | `bone`, `name` |
| `bone-parent` | `bone`, `parent` (without it: none) |
| `bone-remove`, `bone-cold` | `bone` |
| `movement` | `name`, `seconds` |
| `movement-name` | `movement`, `name` |
| `movement-lasts` | `movement`, `seconds` |
| `movement-remove` | `movement` |
| `key` | `movement`, `bone`, `time`, one of `move`, `turn` and `size`, `ease` (without it: `even`) |
| `key-when` | `movement`, `bone`, `time`, `of` (`move`, `turn` or `size`), `then` |
| `key-ease` | `movement`, `bone`, `time`, `of`, `ease` |
| `key-remove` | `movement`, `bone`, `time`, `of` |
| `mark`, `mark-remove` | `movement`, `name`, `time` |
| `lead` | `movement`, `way`, `degrees` |
| `bind` | `part` (without it: all), `bone` |
| `run` | `part` (without it: all), `bone`, `to`, `begin`, `end` |
| `vertex` | `part`, `vertex`, `bones`, `shares` |
| `weights` | `part`, `bone`, `vertices`, `weights` |
| `warm` | `part` |
| `like` | `part`, `body` |
| `limb` | `name`, `first`, `last`, `side`, `bends` (without it: 0 to 180), `level` (without it: `false`) |
| `chain` | `name`, `first`, `last` |
| `handle-remove` | `name` |
| `hair` | `part`, `name`, `faces`, `strands`, `links` |
| `lock` | `hair`, `face`, `on` (two parts of its edges), `points` (three numbers for each place) |
| `lock-to` | `hair`, `lock` (from 1), `points` |
| `lock-remove` | `hair`, `lock` |
| `hair-length` | `hair`, `length` |
| `hair-parting` | `hair`, `begin`, `end` |
| `hair-waves` | `hair`, `wide`, `long` |

Every step can have `together = true`: it is taken back with the one before it. A part of the mesh is called by its name, or by its number when another part before it has the same.

## Without a list

A program that comes back to a rig without wanting anything taken back calls the functions themselves. They keep their errors in the rig and the skin, as all others do:

- `ayatsuri_bone_to`, `_bone_rename`, `_bone_hang`, `_bone_remove`
- `ayatsuri_clip_rename`, `_clip_lasts`, `_clip_remove`, `ayatsuri_mark_remove`
- `ayatsuri_key_set`, `_key_when`, `_key_ease`, `_key_remove`. `ayatsuri_key_set` says what a key is, where `ayatsuri_key_turn` and its like add to what is there
- `ayatsuri_bind_weight` for one vertex

## In a game's build

A model's program takes what the window made with one call, after its parts and its own bones:

```cyrius
ayatsuri_skin(s, r, m);
ayatsuri_edits_load(r, s, "arm.cyml");           # an error stays in the rig, as that of any other call
```

Or the list becomes a program, to go on with by hand. There is no way back from that:

```cyrius
ayatsuri_edits_program(&e, "arm_rig.cyr", "arm_rig");
```

The file has a function `arm_rig(r, s)`, whose calls are the steps, with the same numbers. The model includes it and calls it in the same place. The rig is the same to the last bit.
