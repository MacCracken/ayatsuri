# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.9.0] - 2026-12-31

The freeze: names, calls, numbers and the words in files stay as they are now until 2.0.0 ([what is frozen](docs/adr/0036-what-is-frozen.md)). A few changed for the last time. The guide [moving to 0.9](docs/guides/moving-to-0.9.md) has them all, and `scripts/rename.py` does most of it.

### Changed
- **Other names**: `ayatsuri_find`, `ayatsuri_end` and `ayatsuri_cold` are `ayatsuri_bone_find`, `ayatsuri_bone_end` and `ayatsuri_bone_cold`, and `ayatsuri_hair_grow` is `ayatsuri_hair_comb`. A step of a window is called as its call, with `edit` in front: `ayatsuri_edit_bind_run`, `_bind_vertex`, `_bind_weights`, `_bind_warm`, `_bind_like` and `_key_set`. The words in saved lists are the same as before.
- **`ayatsuri_problem` counts from 1**, as everything else does.
- **`ayatsuri_root` takes the number of vertices**, and refuses a corner that isn't there (`AYATSURI_ERR_VERTEX`).
- A number that is no kind of problem is called `"unknown"`, and no longer like a rig that was refused.
- `tests/kiran/src/movement.cyr` is for kiran 2.0.1, and no longer for 2.0.0.

### Added
- **Bones of a file have their names**: `ayatsuri_bone_names`, from what soorat 2.4.3 hands out.
- **`ayatsuri_clip_lead`** says where a movement leads.
- **Two promises**, each with a test: what was made for a rig can be dropped after the rig, and several threads can move figures of one rig.
- [`docs/frozen.txt`](docs/frozen.txt) has a line for everything that is frozen, and the gate compares it with the code.

### Fixed
- In a game of kiran 2.0.1, a figure could get the movements of a model that kiran had already let go, after a change of level. Its model stays now.

## [0.8.0] - 2026-12-31

Hardening: what is there is made sound ([report](docs/audit/2026-12-31-hardening.md), [security audit](docs/audit/2026-12-31-security.md)). No name and no call has changed.

### Changed
- **A strand of hair follows its sixteen nearest locks**, not all of them. Hair with up to sixteen locks is the same, to the last bit. With more, strands move a little: a lock that is far away no longer pulls at all. The most hair that a list can ask for is combed in 3 s, which took minutes.
- A head of hair has 1,024 locks at most (`AYATSURI_ERR_LOCKS`).

### Added
- A tenth fuzzer, a suite for the calls that none made, and benchmarks for recorded movements.
- A person in a cape walks and runs in every gate, with tawami 0.7.0. Until now that took a working copy of tawami.
- The gate compiles and runs every example of the README and the guides, and demands that a fuzzer makes every public call.

### Fixed
- Two examples that were refused when somebody copied them: a handle in the README that was never made, and a world of kiran without its navigation. Two others made the compiler warn.
- A hair block that claims more heads than it can hold no longer takes memory for them: 1.3 GB for a file of 60 MB.
- A list that names a face of hair again and again no longer takes memory for each time.
- Keys of a movement are found by halving: recording one is four times as fast. 100,000 keys in one row took time by the square of their number.
- Reading a CYML list takes a third of the memory and half the time.
- Hair whose strands end farther away than a place may be (a billion metres) is refused when it is combed. It was written, and then nobody could read it.

## [0.7.0] - 2026-12-31

Hair on a figure.

### Added
- **Places on the skin** (`ayatsuri_roots`, `ayatsuri_root`, `ayatsuri_root_on`, `ayatsuri_roots_at`): where hair grows, or a button sits. They go along with their triangles in every pose, all in one call, each with its turn, as tawami takes them ([ADR 0032](docs/adr/0032-a-root-goes-along-with-its-triangle.md)).
- **A row of bones along points** (`ayatsuri_along`): a rope of tawami swings a ponytail, a braid or a chain, which any player of glTF files shows ([ADR 0033](docs/adr/0033-a-tail-is-a-row-of-bones.md)). `tests/hair/` has a figure that looks around and walks off with a ponytail of eight bones.
- **Loose hair that is combed**: `ayatsuri_hair` on some faces, a few locks that are drawn by hand (`ayatsuri_lock`, `ayatsuri_lock_to`, `ayatsuri_lock_remove`), `ayatsuri_hair_length`, `ayatsuri_hair_parting` and `ayatsuri_hair_waves`. The strands between the locks follow ([ADR 0035](docs/adr/0035-hair-is-combed-by-a-few-locks.md)). `ayatsuri_faces_within` and `ayatsuri_face_at` find faces.
- The same as **steps of a window**, `ayatsuri_edit_hair` and so on, in CYML, in TOML and as a program. `ayatsuri_hair_grow` combs for the preview.
- **Hair in the `.glb`**, as a chunk of its own, and `ayatsuri_hair_read`, with which a game takes it ([ADR 0034](docs/adr/0034-hair-is-a-chunk-of-its-own.md)). Khronos's validator mentions the chunk in a warning.
- A guide to [hair](docs/guides/hair.md).
- New errors: `AYATSURI_ERR_FACE`, `_ROW`, `_HAIR`, `_LOCK`, `_STRANDS`, `_BALD` and `_BLOCK`.

## [0.6.0] - 2026-12-31

In the engine: figures from files, in a world of kiran, on the screen, and for others to touch. A game changes nothing in its manifest but the tag.

### Added
- **Figures from files** (`ayatsuri_from_soorat`): a rig with its movements from what soorat has loaded of a glTF file, for playing, fading and mixing in a game, also when its bones are turned at rest and in any order. One movement alone plays as soorat plays it, to the last bit ([guide](docs/guides/figures-from-files.md), [ADR 0029](docs/adr/0029-a-rig-from-a-file-keeps-its-numbers.md)).
- `ayatsuri_bone_rename` is in the bundle for games as well.
- **Backwards** (`ayatsuri_speed` below 0): a door that closes is one that opens. Marks come by in the other order, and the figure is led back.
- **From any second** (`ayatsuri_go_from`), at any speed, and `ayatsuri_seek`, which puts what plays to a second at once ([guide](docs/guides/mixing.md)).
- **Figures in kiran**: what kiran's `AnimState` says is played by this library, with its fades, its marks, and steps that keep up with where the game moves a figure. It is a bundle for kiran, [tried here](tests/kiran/src/movement.cyr) with kiran 2.0.0 and handed over to it ([guide](docs/guides/in-kiran.md), [ADR 0030](docs/adr/0030-in-kiran-one-call-moves-all-figures.md)). On a graphics card a figure that is bent by its bones looks like the one that is bent here: 0 of 10,000 pixels differ, for an arm, a horse and a cart.

- **Capsules** (`ayatsuri_capsules`, `ayatsuri_capsules_fit`, `ayatsuri_capsule`, `ayatsuri_capsules_tick`): what a figure is for others, a rod with round ends for each bone, measured by its surface or told by hand, with its place, its turn, its speed and its spin in every tick. A cloth of tawami's hangs on a person who walks and runs and stays outside of them, and a ball of impetus's flies off when they run into it ([guide](docs/guides/clothes-and-hits.md), [ADR 0031](docs/adr/0031-a-figure-is-capsules-for-others.md)).

### Fixed
- A movement that plays once told the mark at its beginning a second time when it came to its end.

## [0.5.0] - 2026-12-29

Ready for a window: whoever sits at one can change a rig, take that back, and save it. Whoever takes the second bundle adds `bayan` to `stdlib` in `cyrius.cyml`.

### Added
- **A rig as a list of steps** (`ayatsuri_edits`, `ayatsuri_edit_…`): bones, movements, keys, marks and weights, each changed by one call that does nothing when it is refused. `ayatsuri_edit_back` takes the last one back, bit for bit, and `ayatsuri_edit_again` does it once more ([guide](docs/guides/in-a-window.md), [ADR 0026](docs/adr/0026-programs-and-lists.md), [ADR 0027](docs/adr/0027-taking-back-is-putting-back.md)).
- **What the mouse does**: a bone turns to where the mouse is (`ayatsuri_edit_aim`), turns about an axis of the model (`_turn`) or moves (`_shift`). With 10,000 vertices that takes 7.7 ms, the bent surface included.
- **Handles** that move several bones and leave nothing but keys: a hand that takes its arm along (`ayatsuri_edit_limb`, `_pull`) and a back that bends as one (`ayatsuri_edit_chain`, `_bend`) ([ADR 0028](docs/adr/0028-a-handle-leaves-keys.md)).
- **The list as a file** in CYML or TOML (`ayatsuri_edits_save`, `ayatsuri_edits_read`), which makes the same rig again to the last bit. A model's program takes it with one call (`ayatsuri_edits_load`). It can be written out as a program (`ayatsuri_edits_program`).
- **Changes to a rig without a list**: `ayatsuri_bone_to`, `_bone_rename`, `_bone_hang`, `_bone_remove`, `ayatsuri_clip_rename`, `_clip_lasts`, `_clip_remove`, `ayatsuri_mark_remove`, `ayatsuri_key_set`, `_key_when`, `_key_ease`, `_key_remove`, and `ayatsuri_bind_weight` for one vertex. `ayatsuri_keys` and `ayatsuri_key_get` read the keys of a bone.
- **A sample** that does what a window does ([window.cyr](docs/examples/models/window.cyr)).

### Changed
- **Breaking** for the second bundle, `dist/ayatsuri-rig.cyr`: it needs `bayan` of the stdlib. The bundle for games is as it was.
- CI has a job for each platform, and they run at the same time. aarch64 is a real one and no longer qemu. A last job compares what each measured and wrote, to the last bit. A release checks its version first, and tests nothing again that CI has passed.
- `scripts/gates.sh` runs in sections: `sources`, `x86_64`, `checked`, `aarch64`, `windows` and `same`.

## [0.4.0] - 2026-12-29

### Added
- **Mixing** (`ayatsuri_mix`): one pose of up to eight, by weight, in any order. The middle of turns is the even one ([ADR 0023](docs/adr/0023-the-middle-of-turns-is-even.md)).
- **Parts of the body** (`ayatsuri_over`): a pose over another in one bone and all that hang on it, as a waving arm. **On top** (`ayatsuri_add`): a movement that comes to another, as breath, by any weight, and can be taken away again.
- **Playing** (`ayatsuri_play`, `ayatsuri_go`, `ayatsuri_go_once`, `ayatsuri_tick`, `ayatsuri_ticks`, `ayatsuri_show`): what a figure does in a game, tick by tick. Time doesn't drift, and nothing is allocated from tick to tick. A figure of 64 bones takes 54 µs in a tick, and 72 µs in a fade ([guide](docs/guides/mixing.md)).
- **Fades** from one movement to the next that play only the new one, go on at first as the figure was moving, and may begin within each other ([ADR 0024](docs/adr/0024-a-fade-plays-one-movement.md)).
- **Marks** (`ayatsuri_mark`, `ayatsuri_passed`), such as a foot that comes down, each told once a cycle. Movements with the same marks go in step (`ayatsuri_go_together`, `ayatsuri_go_in_step`, `ayatsuri_weigh`) ([ADR 0025](docs/adr/0025-time-is-a-long-sum-and-steps-lie-between-marks.md)).
- **Where a movement leads** (`ayatsuri_lead`, `ayatsuri_led`, `ayatsuri_stand`), straight ahead or around a curve.
- **Two samples**: [stroll.cyr](docs/examples/stroll.cyr), a game's side of it, and [person.cyr](docs/examples/models/person.cyr), who walks, runs and waves.

### Changed
- `ayatsuri_steps` gives the movement a mark for every foot and says how far it leads.

## [0.3.0] - 2026-12-29

### Added
- **Reaching** (`ayatsuri_limb`, `ayatsuri_reach`, `ayatsuri_reach_side`): a limb of two bones bends so that its end is at a place, its joint to one side only and within a range (`ayatsuri_limb_range`). A place out of reach is an error ([ADR 0020](docs/adr/0020-a-joint-has-one-side.md)). A
  half-turned bone in the joint belongs to it. A foot stays level (`ayatsuri_limb_level`, `ayatsuri_level`).
- **Steps** (`ayatsuri_gait`, `ayatsuri_steps`): walk and run on two legs, and walk, trot, canter and gallop on four, for figures of any size. A foot that is down is within 0.6 mm of where it was put, and the movement gets as many keys as that takes
  ([ADR 0021](docs/adr/0021-feet-stay-in-every-gait.md)). How far the body has to go down for it (`ayatsuri_gait_low`), and how fast the figure goes (`ayatsuri_steps_speed`).
- **Bodies** (`ayatsuri_body`): the skeleton of a mammal on two or four legs for a mass, from sharira, with names, on the ground and as tall as it is told, and with the limbs for its steps ([ADR 0022](docs/adr/0022-shariras-bodies-stand-on-the-ground.md)).
- **A horse as a sample** ([horse.cyr](docs/examples/models/horse.cyr)) that walks, trots, canters and gallops, and a [guide](docs/guides/steps.md).
- **A hand that stays where it is** while the body moves (`ayatsuri_hold`), within a distance that is asked for.

### Changed
- **Breaking:** the second bundle, `dist/ayatsuri-rig.cyr`, takes sharira 2.2.0 (`dist/sharira-f64.cyr`) as well. A program that makes models adds it to its manifest, in front of ayatsuri ([getting started](docs/guides/getting-started.md#in-a-project)). The first bundle, for games, is as it was.

## [0.2.0] - 2026-12-29

### Added
- **What lies on a body** (`ayatsuri_bind_like`), such as a belt, follows the bones that the surface under it follows, and so keeps its distance in every pose ([ADR 0018](docs/adr/0018-what-lies-on-a-body-is-bound-like-it.md)).
- **What is wrong with a rig** (`ayatsuri_check`, `ayatsuri_check_pose`): a vertex without a bone, more than four bones, a joint that gets too thin, a joint that bends too far, each with its bone, its part, the movement and the moment ([ADR 0019](docs/adr/0019-what-is-wrong-with-a-rig.md)).
- **A piece that no bone warms is named**, by its part and its first vertex, and nothing is guessed.
- **An arm as a sample** ([arm.cyr](docs/examples/models/arm.cyr)): one skin that bends by 120° at elbow and wrist, with a half-turned bone in each. A joint of two bones loses as much volume as 1.13 radii of the arm have, and with that bone 0.70. The [guide](docs/guides/soft-skin.md) says how to build it.
- **Where a bone ends** (`ayatsuri_end`), for bones on which no other hangs, and bones that warm nothing (`ayatsuri_cold`).
- **A soft skin** (`ayatsuri_bind_warm`): a part follows its bones by its shape, without a weight set by hand. The weights are the warmth of the bones, solved directly. 10,000 vertices with 15 bones take 0.24 s, or up to 0.5 s on a busy machine.
- **Four bones without a tear**: in the trunk of a figure, where more than four have a weight, they fade out before others take their place ([ADR 0017](docs/adr/0017-less-the-fifth-and-the-rest-by-squares.md)).

### Changed
- `check` of a model with bones says what is wrong with them, too, behind what katachi says. With `--json` that is a second line with an object of its own.
- A run or a vertex that would need a fifth bone says which one it was (`ayatsuri_skin_error_bone`).

## [0.1.0] - 2026-12-29

### Added
- **Bones** (`ayatsuri_bone`): names, parents and places, up to 128. The first error stays in the rig and names the bone.
- **Poses** (`ayatsuri_pose`, `ayatsuri_turn`, `ayatsuri_turn_about`, `ayatsuri_move`, `ayatsuri_size`): in f64, with exact right angles. Where a bone or a point goes (`ayatsuri_where`, `ayatsuri_follow`), and the matrices (`ayatsuri_matrix`,
  `ayatsuri_matrices`). At rest nothing moves, to the last bit ([ADR 0011](docs/adr/0011-rest-is-exact.md)).
- **soorat's joints** (`ayatsuri_joints`), from which it makes the matrices for drawing.
- **Movements** (`ayatsuri_clip`, `ayatsuri_key_move`, `ayatsuri_key_turn`, `ayatsuri_key_turn_about`, `ayatsuri_key_size`, `ayatsuri_key_pose`): keys with five easings (`ayatsuri_ease`), and the pose at any moment (`ayatsuri_at`). A movement is what a glTF file
  can hold, so a preview and a file don't differ ([ADR 0012](docs/adr/0012-a-movement-is-what-gltf-can-hold.md)). `ayatsuri_clip_for_soorat` hands it to soorat's player, which gives the same joints, bit for bit.
- **A second bundle for making**, `dist/ayatsuri-rig.cyr`, with all of the first in it. It takes katachi 0.1.2; a game that takes `dist/ayatsuri.cyr` doesn't ([ADR 0004](docs/adr/0004-two-bundles.md)).
- **Binding** (`ayatsuri_skin`, `ayatsuri_bind`, `ayatsuri_bind_run`, `ayatsuri_bind_vertex`): which bones each vertex of a katachi mesh follows, four at most, whose weights sum to 1 ([ADR 0013](docs/adr/0013-a-run-hands-on-what-a-bone-has.md)). What a vertex
  follows (`ayatsuri_follows`), and which ones nobody bound (`ayatsuri_loose`, `ayatsuri_loose_next`).
- **A model in a pose** (`ayatsuri_bend`, `ayatsuri_unbend`): the mesh itself is bent, and at rest it is katachi's, bit for bit ([ADR 0014](docs/adr/0014-a-skin-bends-its-own-mesh.md)).
- **Files** (`ayatsuri_glb`, `ayatsuri_save`): the model with its bones and all movements as glTF 2.0, the same bytes on every target ([ADR 0015](docs/adr/0015-bones-are-added-to-a-finished-file.md)). A vertex that follows no bone is refused and named.
- **Files for Blender** (`ayatsuri_glb_sampled`, `ayatsuri_save_sampled`): the same with straight keys only, for programs that leave out how a soft key is reached and left ([ADR 0016](docs/adr/0016-straight-keys-for-those-who-need-them.md), [note 009](docs/architecture/009-what-blender-leaves-out.md)).
- **Commands for a model** (`ayatsuri_main`): `build`, `pose` for one moment of a movement and `film` for several, beside katachi's `check`, `table` and `params` ([guide](docs/guides/a-model-with-commands.md)).
- A [model of cyrius-mine-cart's cart](docs/examples/models/cart.cyr) whose rider ducks. The two ends of the movement are the two riders that the game has, to the last row. The [change to the game](docs/development/mine-cart-duck.md) is a patch.
- Guides on [bones and poses](docs/guides/bones-and-a-pose.md), on [movements](docs/guides/movements.md), on [binding and bending](docs/guides/binding-and-bending.md) and on [files](docs/guides/files.md), and three examples: an [arm](docs/examples/arm.cyr), a rider who [ducks](docs/examples/duck.cyr), and
  a [sleeve](docs/examples/sleeve.cyr) whose elbow bends, and that waves in a file.
- The repository, from `cyrius init`, on cyrius 6.7.24.
- The [plan](docs/development/plan.md), moved here from kiran and corrected in five places by what the probes found, and the [roadmap](docs/development/roadmap.md) to 1.0.0, with what each phase waits for in other projects.
- Sixteen [decisions](docs/adr/README.md) and nine [notes](docs/architecture/README.md) on what the code has to respect.
- `scripts/probes`: the programs that answered the four questions of M0, with three second calculations. They are no part of the library.
- `scripts/gates.sh`: every check, on three targets. CI runs it.
