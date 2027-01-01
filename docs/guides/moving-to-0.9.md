# Moving to 0.9

With 0.9.0 all names and calls are settled, and stay until 2.0.0 ([what is frozen](../adr/0036-what-is-frozen.md)). A few changed for the last time. This script does most of it, and names the places that it can't do:

```sh
python3 scripts/rename.py FOLDER                 # says what it would change
python3 scripts/rename.py FOLDER --write         # changes it
```

**Lists of steps** (`.cyml`, `.toml`) and models in `.glb` need nothing. **Programs that were written out from a list** have the old names in them: let the script change them, or write them out again.

## Other names

| Until 0.8 | From 0.9 on |
|---|---|
| `ayatsuri_find` | `ayatsuri_bone_find` |
| `ayatsuri_end` | `ayatsuri_bone_end` |
| `ayatsuri_cold` | `ayatsuri_bone_cold` |
| `ayatsuri_hair_grow` | `ayatsuri_hair_comb` |
| `ayatsuri_edit_run`, `_vertex`, `_weights`, `_warm`, `_like` | `ayatsuri_edit_bind_run`, `_bind_vertex`, `_bind_weights`, `_bind_warm`, `_bind_like` |
| `ayatsuri_edit_key` | `ayatsuri_edit_key_set` |

So a step of a window is now always called as the call that it stands for, with `edit` in front.

## Two calls that take other numbers

- **`ayatsuri_problem(&report, i)` counts from 1**, as everything else here does, and 0 is none. A loop goes from 1 to `ayatsuri_problems(&report, AYATSURI_ALL)`, that one included.
- **`ayatsuri_root(&h, vertices, n, a, b, c, u, v)` takes the number of vertices** behind `vertices`. A triangle with a corner that isn't there gives `AYATSURI_ERR_VERTEX`. It was read before, wherever that was.

`ayatsuri_problem_name` and `ayatsuri_problem_text` say `"unknown"` and `"unknown problem"` for a number that is no kind of problem. They said that the rig was refused.

## New

- **Bones of a file have their names**: `ayatsuri_bone_names`, with soorat 2.4.3 or later ([figures from files](figures-from-files.md#what-a-file-doesnt-say)). Without it they are "joint 7", as before.
- **`ayatsuri_clip_lead`** says where a movement leads.
- What was made for a rig can be dropped after the rig, and several threads can move figures of one rig ([several threads](mixing.md#several-threads)).
