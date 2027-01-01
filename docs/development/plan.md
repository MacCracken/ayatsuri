# ayatsuri: plan

> **ACCEPTED, 2026-12-28**: the maintainer took D1 to D11 (§2) as proposed ("Accept all"), the name and cyrius-mine-cart as first user among them.
> **M0 is done**: the repository exists, the decisions are [ADRs](../adr/README.md), and the four [probes](#probes-for-m0) are answered. They corrected this plan in five places, marked with **M0** below and
> listed in [§4](#what-the-probes-changed). The [roadmap](roadmap.md) has the phases up to 1.0.0, and says how far they are.
> R3 was decided the same day: katachi's writer carries numbers for every vertex, without knowing what they mean. R7 was decided on 2026-12-29: an animation that plays once ends ([§5](#5-requests-to-other-projects)).
> [katachi](https://github.com/MacCracken/katachi) and [hada](https://github.com/MacCracken/hada) are the library's models.

**In one sentence:** a Cyrius library that gives a model bones, bends its surface with them, and makes, mixes and exports its movements.

---

## 1. What it is

### 1.1 How it is used

A katachi model is a program. A rig is a few more lines in the same program, and so are its movements. A sketch, no code that exists:

```cyrius
fn rig(m, r, rider) {                                 # rider: the part of the model that is bent
    var hips = ayatsuri_bone(r, "hips", 0, 0.0, 1.12, 0.0);
    var chest = ayatsuri_bone(r, "chest", hips, 0.0, 1.60, 0.0);
    var head = ayatsuri_bone(r, "head", chest, 0.0, 2.16, 0.0);
    ayatsuri_bind(r, rider);                          # which bone moves which vertex, and how much

    var duck = ayatsuri_clip(r, "duck", 0.45);        # seconds
    ayatsuri_key_move(duck, hips, 0.10, 0.0, -0.52, 0.0);
    ayatsuri_key_turn(duck, chest, 0.10, KATACHI_X, 25.0);
    return 0;
}
```

```sh
./rider build rider.glb                    # the model with its bones and movements
./rider pose duck 0.10 ducked.glb          # one moment of one movement, as a plain model
./rider film duck --frames 6 film/         # several of them, for katachi-view
./rider check                              # vertices without a bone, joints bent too far
```

In a game the other half of the library runs: which movements play, how much of each, and the matrices to draw with.

### 1.2 What is there and what is missing

Checked in the sources of the local repositories on 2026-12-28.

| Step | There today | Missing |
|---|---|---|
| Bones, limits of joints, muscles | sharira 2.2.0 | — |
| A bent arm or leg from a target (IK) | sharira: two bones, and FABRIK for chains | bend directions for FABRIK, knees that only bend one way: its phase 2.3 |
| Steps of a walk, run, trot, canter, gallop | sharira: when and where each foot is down | feet that don't slide, except in the trot: its phase 2.4 |
| Skeletons for a body of a given mass | sharira: eight body plans | arms for the biped: it has two limbs. Names such as "knee"; they are `limb_0_lower` today |
| A model to bend | katachi 0.1.2 | bones (out of scope there until 1.0). It can be read from outside and a vertex can be moved since 0.1.2 (R1, R2) |
| **Which bone moves which vertex** | — | all |
| Playing a movement from a glTF file | soorat 2.1.0: steps, straight lines and curves between keys | only the first skeleton in a file |
| The matrices for drawing | soorat: up to 128 bones | — |
| **Drawing a bent model** | soorat has the shader | a pipeline that uses it. No version ever had one, Rust's included ([ADR 0002, row 78](https://github.com/MacCracken/soorat/blob/main/docs/adr/0002-port-api-divergences.md)) |
| **Reading which bone moves which vertex** | soorat checks these numbers | it doesn't hand them out |
| **Writing bones and movements to glTF** | — | all |
| **Mixing movements** | kiran's `AnimState` says which movement plays, and fades from one to the next | mixing by weight, parts of the body, movements added on top, the place where a movement leads |
| **From sharira's pose to soorat's bones** | — | all. It is short (§1.3) |

So the bones exist, and the player exists. What lies between is missing, and so is the end: **soorat can't draw a figure that bends today**, and so
neither can kiran.

**Since then** all of it is there: this library has what was missing in the middle, and soorat draws figures that bend since 2.1.2 (R4).

### 1.3 It fits together

Tried with a throwaway program on 2026-12-28, with hisab 3.6.0, katachi 0.1.0 (its bundle of today), sharira 2.2.0 and soorat 2.1.0 on cyrius
6.7.24. A tube of 1 m made by katachi got two bones in sharira, one turned by 90°. soorat made the matrices, the program bent the mesh with them, and
katachi wrote the file.

| Question | Answer |
|---|---|
| Do the four libraries fit into one program? | **Yes.** It compiles in 1.9 s and has 404 KB |
| Is the file the same on every target? | **Yes**, the same bytes on x86_64, aarch64 (qemu) and Windows (wine) |
| Do sharira and soorat agree on a pose? | **Yes, up to rounding.** 30 of 32 matrix entries are the same bits. The other two should be about 0: sharira says 6.0e-8, soorat 3.4e-8. So drawing takes soorat's matrices, and sharira's are used only to solve |
| Is the bent model whole? | `check` finds nothing, and `katachi-view` draws it |
| Does it look right? | As expected of this method: the tube gets thinner on the inside of the bend, and the whole tube loses 5.3 % of its volume (D6) |

The program had to use functions from the inside of katachi to move a vertex. That is request R2.

### 1.4 What it costs in a game

soorat's recorded benchmarks (2.0.1, one core of the reference machine): one movement for 64 bones takes 55 µs, the matrices for 64 bones 41 µs. A
character that fades between two movements takes both for each: about 0.15 ms. **About 100 such characters fill a frame of 1/60 s** on one core. soorat
2.1.0 needs 0.5 to 0.6 of that time, by its own measurement on a busy machine. Enough for the games that are planned; not for crowds.

### 1.5 Who owns what

| Area | Owner |
|---|---|
| **Rigs, weights, movements as programs, mixing, bones and movements in glTF** | **this library** |
| Bodies: joints and their limits, muscles, IK, steps | sharira |
| The shape | katachi |
| Playing keys, matrices, drawing | soorat |
| Falling limp (ragdoll), hits | impetus. In 3D it has no hinges yet, in 2D it has |
| Which movement a character makes, and when | the game, kiran |
| A window with a timeline | the frontend of katachi's plan, or salai |

---

## 2. Decisions

| # | Question | Accepted | Not chosen |
|---|---|---|---|
| **D1** | Home | **A repository of its own** | katachi: a game would load the modeler to move a figure. sharira: by its own words it says what a body is, and "other libraries decide what it does, how it moves, and how it looks". soorat: poses are needed without drawing, as in katachi's tables. kiran: its port comes first, and mine-cart runs without it |
| **D2** | Name | **ayatsuri** (操り, Japanese: working a puppet by its strings). Beside katachi, form, and hada, skin. Nothing of that name in the AUR, on PyPI, npm or crates.io, nor in the local repositories | karakuri (からくり, the clockwork puppets): the best known, but taken on PyPI, npm and crates.io. sugata (姿, figure, pose): free. kugutsu (傀儡, puppet): free, but also means a person who is someone's tool |
| **D3** | **First user** | **cyrius-mine-cart: its rider.** Today the table holds the rider twice, standing and ducked, 20 triangles each, and the picture jumps from one to the other. One rig gives both and what is between | kiran: its port comes first. cyrius-chellys-beach-dash (a running dog): a scaffold, and planned with flat pictures |
| **D4** | Form | Rigs and movements are part of the model's program, as in katachi. No command of its own | A file format for rigs: a second language to learn. The frontend has one since 0.5.0: a list of steps ([ADR 0026](../adr/0026-programs-and-lists.md)) |
| **D5** | Two bundles | `dist/ayatsuri.cyr` for games: poses, movements, mixing; it needs soorat's core and not katachi. `dist/ayatsuri-rig.cyr` for making: binding, checks, glTF; it needs katachi | One bundle: every game would compile a modeler |
| **D6** | How a surface bends | **Linear blending, four bones for a vertex at most.** glTF bends skins this way, and four is what every reader has to support, so every program shows the same. Its weakness is the thinner joint of §1.3; more bones, such as half-turned ones at an elbow, help against it. **M0:** weights that come by themselves need more than four in a trunk, and must fade out before they are dropped ([note 003](../architecture/003-cutting-to-four-tears.md)) | Dual quaternions: they keep the volume better, but a file can't ask for them, and other programs would draw it differently |
| **D7** | Bones and keys | **soorat's types, and its functions between two keys.** A pose has place, turn and size for each bone, as glTF has | Types of our own: a second player to prove right. sharira's pose: it has turns only |
| **D8** | IK and steps | Only sharira's. What is missing goes there as a request | Here: AGNOS would have two |
| **D9** | Accuracy | **Files:** computed in f64, rounded once, the same bytes on every target, as in katachi. **In a game:** within 1 ulp of the formula's exact value and the same bits on every target, as in kiran's port (its D1). Time never adds up errors | Best effort: no test could compare |
| **D10** | kiran's `AnimState` | **Is ported as planned** (kiran's phase 5.3), and later asks this library for the mixing | Taking it out of the port: that plan is accepted |
| **D11** | License, toolchain | GPL-3.0-only; cyrius 6.7.24, hisab 3.6.0, sharira 2.2.0, soorat 2.1.0, as the others use now | — |

---

## 3. Start gate

| # | Condition | Today |
|---|---|---|
| G1 | The maintainer accepts §2 | met, 2026-12-28 |
| G2 | One user agrees to use one real rig (D3) | met, 2026-12-28: cyrius-mine-cart's rider, with D3 |
| G3 | sharira, soorat and katachi are released in Cyrius | met: 2.2.0, 2.1.0, 0.1.0 |
| G4 | katachi can be read and moved from outside (R1, R2) | **released** on 2026-12-29 in katachi 0.1.2, its phase 4.1. Phases 1.2 and 1.3 use them |

**Priority.** The kiran port comes first, and before it raasta's audit and bridges. Nothing here blocks them. Until M7 nothing here waits for kiran.

---

## 4. Milestones

Each ends with its tests on x86_64, aarch64 and Windows, `cyrius audit`, benchmarks and the CHANGELOG. **M1 and M2 are the first release, 0.1.0.**

| | Work | Done when |
|---|---|---|
| **M0 Preparation** ✅ | Repository from `cyrius init`, the decisions as ADRs, the probes below | done, 2026-12-28 |
| **M1 A rig** | bones by name and place; binding whole parts to one bone, or by hand; a pose; a posed model as a plain katachi mesh | mine-cart's rider ducks in at least four pictures from one rig, within the game's budget of triangles, and `mine-cart --check` passes. **M0:** 24 pictures fit, and the budget doesn't change |
| **M2 Movements in a file** | keys with easing, `film`, bones and movements in the `.glb` | Khronos's validator accepts the file, soorat reads the same bones and keys from it, and another program (Blender) plays it |
| **M3 Soft skin** | weights from the shape by themselves, **and down to four without a tear (M0)**; `check`: vertices without a bone, more than four, joints that get too thin or bend too far | an arm with elbow and wrist bends to 120° without a weight set by hand, and `check` finds the four mistakes in four broken rigs |
| **M4 Movement by rules** | hands and feet that reach a point, through sharira; steps into a movement; sharira's bodies as rigs | a four-legged figure trots from sharira's trot, and its feet stay where they are put down **within 1 mm (M0)**. The other gaits follow sharira's 2.4 |
| **M5 Mixing** | several movements by weight, by part of the body, or added on top; once or in a loop; fades; movements of different length in step; where a movement leads; marks such as "the foot is down" | a figure walks, then runs, and waves meanwhile. Each result agrees with a second calculation |
| **M6 Ready for the frontend**, this library's half | a rig, a key and a weight changed by one call each, which can be taken back; a pose in memory within a frame; handles that move several bones | the frontend turns a bone with the mouse, and the surface follows |
| **M7 In the engine** | kiran's `AnimState` mixes through this library, soorat draws the result; after kiran's port, with R4 | a scene in kiran shows a figure that walks where it is told |
| **M8 Hair on a figure** (added 2026-12-30, by the maintainer) | roots that stay on the skin; a ponytail as a chain of bones that a rope of tawami leads; loose hair, combed by a list of steps | a figure with a ponytail and one with loose hair turn their heads and walk, and no hair is in the body ([roadmap](roadmap.md#070--hair-on-a-figure)) |
| 0.8.0, 0.9.0, 1.0.0 | hardening, the freeze of all names, and stable | two users: mine-cart, and kiran or the frontend |

**Releases:** 0.1.0 M1 and M2, 0.2.0 M3, 0.3.0 M4, 0.4.0 M5, 0.5.0 M6, 0.6.0 M7, 0.7.0 M8. 0.8.0 is hardening, and 0.9.0 the freeze. The [roadmap](roadmap.md) cuts them into phases, 0.1.0 among them.

### Probes for M0

Run on 2026-12-28 with cyrius 6.7.24, hisab 3.6.0, katachi 0.1.0, sharira 2.2.0 and soorat 2.1.0. The programs are in `scripts/probes/`, and the gate runs them again on x86_64, aarch64 (qemu) and Windows
(wine): **they find the same on all three, and write the same 11 files.** Times are of one core of a Ryzen 7 5800H with a load of about 4 on 16 threads.

| # | Question | Answer |
|---|---|---|
| P1 | How does katachi's writer take weights and bones from outside? | **It doesn't have to.** Every vertex of a finished file can be told by its face, for all of 11,602 vertices of five meshes ([note 001](../architecture/001-a-vertex-is-told-by-its-face.md)). The other way was tried as well: 38 more lines in the writer let it carry numbers whose meaning it doesn't know, and leave its other files as they are. Both ways give the same bent tube, within 2e-8 m of what geometry says. Khronos's validator has nothing to say about it, and soorat reads the same bones and keys, to the last bit |
| P2 | How many pictures of the rider does mine-cart's table hold? | **24.** All 126 poses tried have an order that is right from every place of the viewer, and so has the table with 24. A second program drew the tables and found no wrong pixel. At most 38 triangles face the viewer at once, as today. The rig gives the two riders that the game has now, to the last row ([note 006](../architecture/006-what-mine-carts-table-holds.md)) |
| P3 | How long do weights by themselves take for 10,000 vertices? | **0.16 s** for 9,980 vertices and 15 bones, all included, when the system is decomposed once for all bones. hisab's solvers would take 2.5 s and 7 s ([note 005](../architecture/005-weights-are-solved-at-once.md)). The weights are right within 8e-15 of a second calculation. **But cutting them to four bones tears the trunk** ([note 003](../architecture/003-cutting-to-four-tears.md)) |
| P4 | Is a two-bone leg on sharira's trot free of sliding feet? | **Within 0.41 mm, yes**, and that rest is a dead zone in sharira, not the method: at 3,960 of 3,980 moments the foot moves by 1e-11 m. It takes a time that doesn't grow, knees with limits for their own direction, and keys where feet are put down and lifted ([note 004](../architecture/004-what-keeps-a-foot-still.md)) |

### What the probes changed

| Was | Is |
|---|---|
| P1 said: the old numbers of the vertices are lost, so weights can't be added to a finished file with certainty (R3) | They can, and katachi can carry them without knowing what they are. The maintainer chose the second ([ADR 0010](../adr/0010-katachi-carries-the-numbers.md)). No second writer is needed |
| D6: four bones, and nothing more to say | Four bones, but weights by themselves have to fade before they are dropped. M3 gets a phase for it. An arm, which was to be M3's only test, never shows the tear, so a trunk is part of the test now |
| P3: hisab has the solvers | It has, but they are 15 and 40 times slower than a direct one. A direct one is written here, unless hisab gets one first (R8) |
| R6: sharira's 2.4 for all gaits but the trot | The trot wants something, too: the half-way form of `rotation_between`, on sharira's list for 2.3. Without it a foot is off by up to 1.41 mrad × the leg's length |
| 1.4: the rider gets three bones, and the chest goes down | The crown goes down 4 cm more than the chest, or mine-cart's own check of heights fails. And that check has room for five riders (R9) |

---

## 5. Requests to other projects

Nothing has been filed. Each is checked against the target's issues first.

| # | Where | Request | Needed by |
|---|---|---|---|
| R1 ✅ | katachi | **A public way to read a mesh**: its phase 4.1, written on 2026-12-29 (`katachi_part_vertices`, `katachi_vertex_place` and others) | 1.2, and all that follows it |
| R2 ✅ | katachi | **Move one vertex.** `katachi_move` moves whole parts. Written with R1 as `katachi_vertex_to`; its tests read every vertex of a model and put it back, and the file has the same bytes. Making the mesh anew from what was read isn't enough: the points where faces keep their own normals (`peak`) can't be set from outside | 1.3 |
| R3 ✅ | katachi | ~~Weights, bones and movements in its glTF writer~~ **Its writer carries numbers for every vertex, without knowing what they mean.** Decided and written on 2026-12-28, as `katachi_glb_with` in katachi 0.1.1. Animation stays out of its scope | 2.2 |
| R4 ✅ | soorat | **Draw bent models**: hand out the weights (`JOINTS_0`, `WEIGHTS_0`) of a glTF, and a pipeline for them. It has both since 2.1.2, in December 2026 (`SrGltfModel.skinned`, `SrModelPipeline`) | 7.2, where a figure bent on the card looks like the one bent here |
| R5 | soorat | **Movements for more than the first skeleton** of a file: on its roadmap already | nothing yet. Until then one skeleton for each file |
| R6 | sharira | **Feet that don't slide** (its 2.4), **knees that bend one way**, limits by swing and twist, and **a turn for angles under 1.41 mrad** (its 2.3): planned already | nothing any more: M4 found ways to ask that keep clear of both ([note 010](../architecture/010-how-sharira-is-asked.md), [ADR 0021](../adr/0021-feet-stay-in-every-gait.md)). They stay on sharira's list for its other users |
| R7 ✅ | kiran | **Answered: it ends**, and the next animation begins with its blend, by the maintainer's word of 2026-12-29 (kiran's ADR 012). What was asked: **`AnimNode::once` plays for ever.** `tick` never reads `looping` and doesn't pass it on, and soorat repeats every movement. While it fades, it also doesn't say at which time the next movement is. Both are in Rust 1.1.0 and not in the [port plan](https://github.com/MacCracken/kiran/blob/main/docs/development/kiran-port-plan.md)'s list of conflicts | kiran's phase 5.3, with or without this library |
| R8 | hisab | **A direct solver for sparse symmetric systems.** tawami asks for the same (its S6) and has one of its own by now, with blocks of three | nothing: 3.1 writes one of about 200 lines |
| R9 ✅ | cyrius-mine-cart | **Five riders, and a new revision for recorded rides.** Its check of heights (`tall` in `mc_cart_model_ok`) has room for five as it is. The change is [a patch](mine-cart-duck.md), tried in a copy | 1.4 |
| R10 | sharira | **Arms for the biped, legs on its pelvis, and a back that lies on four legs.** Its two-legged body has two limbs, in the middle of its back, and the back of a four-legged one goes straight up. Names, too: they are `limb_0` and on. Not on its roadmap | nothing: 4.3 puts it right and gives names. Arms, for figures that use them |
| R11 ✅ | soorat | **A read beyond the end** in its glTF loader: 16-bit and 8-bit indices were first read as 32-bit ones. Found on 2026-12-28 by katachi's fuzzer, repaired in soorat 2.1.1, released on 2026-12-29. The pin here is 2.1.0; the core that this library takes has no loader in it | — |
| R12 | soorat | **The exact part of the way between two keys for cubic tracks, too.** Its even tracks take it exactly, and give the nearest f32. For CUBICSPLINE it is rounded to an f32 first, which makes a result up to 1 ulp of the largest key wrong (`_sr_cubic_bracket`) | nothing: 1 ulp is what was promised |
| R13 ✅ | soorat | **Draw strands**: rows of points with a thickness, as ribbons that face the viewer, with the light of hair. tawami asked for the same (its S7). There since 2.3.0 (`SrHairPipeline`) | nothing here: a ponytail (8.2) is drawn as a figure is, and loose hair (8.3) is tested by its numbers |
| R14 ✅ | soorat | **The names of a skeleton's joints**: `SrSkeleton` has none, so bones of a file were "joint 7" here. There since 2.4.3, of 2026-12-31: `SrGltfModel.nodes` and `joint_nodes` | nothing. `ayatsuri_bone_names` takes them since 0.9.0 |
| R15 | kiran | **The bundle `kiran-movement`**, and one question of its stage. What exactly is [below](#r15-in-full) | 7.1 in a released game. Tried here with kiran 2.0.1 |
| R16 | soorat | **Matrices in time for bones that turn about one axis.** A bone beside the middle that turns about X takes 34 µs in place of 2, and a person who walks 1.1 ms in each frame. Filed on 2026-12-31 in soorat as `docs/development/issues/2026-12-31-bones-beside-the-middle-take-20-times-as-long.md` | nothing: the numbers are right. A game with ten such figures feels it |
| R17 | kiran | **Hair on figures**: a component that reads the hair of a model, moves it with tawami and draws it with soorat. What exactly is [below](#r17-in-full) | loose hair (8.3) in a game of kiran's. A ponytail (8.2) needs nothing |

Until R4, movements were checked as rows of plain models in `katachi-view`, which needs nothing new.

### R17 in full

**Hair on figures in kiran**, as a component beside `KiranModel`. Everything that it takes is there, and was tried with the releases of today, apart from drawing it in kiran:

1. **Where it comes from.** (kiran has let go of the file by the time a rig is made. So it would keep the hair's block alone, for which a call is to come: [F9](freeze.md).) `ayatsuri_hair_read(&h, &rig, bytes, len)` with the bytes of the same `.glb` (`AyatsuriHair`, [files](../guides/files.md)). Call it where `kiran_movement` makes the rig of a model for the first time, as it has both. The strands are the same for all figures of one model. `tests/others/src/hair.cyr` does it with soorat 2.4.1.
2. **What moves it.** A world of tawami for each figure that is near: `tawami_hair(&w, t.places, t.strands, t.links, &fibre, 0.006)` and the figure's capsules as bodies (`kiran_movement_capsules`). In each frame, after the pose: `ayatsuri_hair_roots_at(&h, i, &pose, 0, roots)`, `tawami_hair_lead_each`, `tawami_carry` with the way and the turn of the figure, and `tawami_frame`. In this way tawami 0.6.0 is enough for a figure whose trunk, arms and head keep their places to each other. With limbs that swing under the hair it takes bodies that can be led, which tawami has in its next release.
3. **What draws it.** `tawami_hair_sow` once, `tawami_hair_drawn` in each frame, and soorat's `SrHairPipeline`, which takes those rows.
4. **Far away**: fewer hairs for `tawami_hair_drawn`, whose first ones are spread as evenly as all. Or a figure with a ponytail, which is only bones, and plays with what kiran has now.

What to decide in kiran: whether hair is a component that a scene names, or comes by itself with a model that has some; and how many figures have it at the same time. By tawami's own measurements 300 strands of 16 links take 4.7 ms a frame with one thread and 1.3 with eight, with ten small steps (its ADR 0037). Combing is done before: a game only reads.

### R15 in full

Decided by the maintainer on 2026-12-31 ([ADR 0030](../adr/0030-in-kiran-one-call-moves-all-figures.md)): one call moves all figures, the game leads, and steps keep up.

1. **A file, [`movement.cyr`](../../tests/kiran/src/movement.cyr)**, as `src/movement.cyr`, and a bundle for it, `[lib.movement]`, that goes behind `kiran-models.cyr` and ayatsuri's `dist/ayatsuri.cyr`, with `[deps.ayatsuri]`, tag 0.9.0, optional. It is written in kiran's way and calls what is inside of the bundle for models: `_kiran_stage_model`, `_kiran_shelf_model`, `_kiran_floats_of`, `_kiran_f32_bits`, `_kiran_as`, the `_kiran_fail` family, and `KiranFigure.one` and `.places`.
2. **A field in `KiranStage`**, `mover`, 0 at first: the address of a function for whoever poses figures in kiran's place, as `KiranShelf.filter` is one for pictures. `kiran_movement_start` sets it to `&kiran_movement_show`.
3. **A question in `_kiran_stage_move`** (`src/stage.cyr`): when `mover` isn't 0, `callptr(s.mover, w, a.entity, a.figure)` comes before `kiran_figure_pose`. For 1 the figure has its pose already, and only its boxes and the number of the pose are made anew, as after `kiran_figure_pose`. For 0 all goes on as before. The function takes the stage for that as well. Without this, a game draws by [`shim.cyr`](../../tests/kiran/src/shim.cyr), which does the same from outside and then isn't needed any more.
4. **Tried**: [`scene.cyr`](../../tests/kiran/src/scene.cyr), 98 checks with kiran 2.0.1's bundles on x86_64, aarch64 and Windows, and [`screen.cyr`](../../tests/kiran/src/screen.cyr) on a graphics card. Both can go along as its tests.
5. **With kiran 2.0.1**, which is out since 2026-12-31, the file needs two changes, which its agent found by reading:
   - `_kiran_stage_model` takes the world first: `_kiran_stage_model(w, shelf, look, err)`. Without that it doesn't compile.
   - **A model that nobody shows can leave the shelf**, when that is full or by `kiran_stage_tidy`. A rig has addresses of the model's movements, and is found by the address of its file. So it could point into memory that was given back, and a new model at the same address would get the old one's rig. For now `model.kept = 1` once a rig was made for it keeps the model there. When the bundle is kiran's, the rig is to go with its model. Its test: show a figure, despawn it, `kiran_stage_tidy`, load another model with bones, and run.

   Both are done with 0.9.0, and tried with kiran 2.0.1. The second is worse than it read: the list also remembers files that no rig could be made of, and a figure at such an address would have stood still for no reason. So `kept` is set wherever the list gets an entry. The test is `levels` in `scene.cyr`. It needs memory that isn't poisoned: poisoned memory isn't given out again at once, and then all seems well. And the one private name of this library that the file used has given way to `ayatsuri_clip_lead`.

Two things that kiran may want to know, and that nobody waits for:

- `kiran_anim_add_once` with a length of 0: the bundle fills in the length of the clip, so `kiran_anim_is_over` works without one.
- "An animation that loops for days" (kiran's roadmap, 2.0.x) goes away for figures that move by the bundle, once they have changed over for the first time. Before that kiran shows them as it does now.

---

## 6. Testing

- **Exact answers.** A tube bent by a known angle has corners and a volume that can be worked out. Two movements mixed half and half have a known middle.
- **At rest nothing moves.** A rig in its rest pose gives katachi's mesh back, bit for bit.
- **Independent readers.** soorat, Khronos's validator, and Blender by eye.
- **Same bytes.** One digest for each sample, equal on three targets.
- **Long runs.** Fades and loops over 1,000,000 ticks, with even and with random times, as in kiran's port.
- **Checks that fail.** For each mistake that `check` names, a rig that has it and one that just passes.

---

## 7. Not planned

- **Falling limp.** Super Plumber Twins wants it, in 2D, where impetus has the hinges for it. In 3D it doesn't. The bridge belongs to kiran or the game.
- **Moving a rig's movement to another body** (retargeting): when there is a second figure that needs it. Between bodies of the same build it is small.
- **Faces by mixed shapes** (morph targets): soorat doesn't play them.
- **Recorded movement** (BVH, FBX), choosing movements from a large library (motion matching), and learned movement.
- **Cloth**, clothes on a figure among them: [tawami](https://github.com/MacCracken/tawami), its M7. How hair moves is tawami's as well, its M8; where it grows and how it is combed is M8 here, since 2026-12-30.
- **A window.** That is the frontend's.

---

## 8. Risks

| Risk | Handling |
|---|---|
| No user but the rider, which is 20 triangles | G2; M2's file is useful to any program that reads glTF. M3 starts only when a figure needs soft skin |
| Weights by themselves look wrong where limbs lie close together | by hand always works (1.2); `check` names the places |
| It takes time from the kiran port | the port has priority; M7 is the only step that needs it |
| It grows into a second sharira | D8 |
| ~~katachi doesn't want bones in its writer (R3)~~ | settled by P1: it doesn't need them |
| a vertex gets another one's bones | katachi promises which is which, and a test here finds every vertex a second time, by its face |
| Weights by themselves tear when they are cut to four | found by P3, and a phase of its own (3.2) |
| Nobody sees a moving figure until soorat draws one (R4) | films as rows of pictures; Blender |

---

## 9. Methods

To be cited in the code. Titles, authors and years were looked up on 2026-12-28; the papers themselves are read when their milestone begins. Read so far: section 4 of Baran and Popović, for P3.

| For | Source |
|---|---|
| Skins, weights, keys, curves | Khronos Group, *glTF 2.0 Specification*, [§3.7.3, §3.11 and appendix C](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html). A newer text in Khronos's repository asks for more in one place ([note 002](../architecture/002-small-numbers-need-a-stride.md)) |
| Weights from the shape (M3) | Baran and Popović, *Automatic Rigging and Animation of 3D Characters*, ACM Transactions on Graphics 26(3), 2007 ([PDF](https://people.csail.mit.edu/ibaran/papers/2007-SIGGRAPH-Pinocchio.pdf)) |
| The same for meshes with holes | Dionne and de Lasa, *Geodesic Voxel Binding for Production Character Meshes*, SCA 2013 ([record](https://diglib.eg.org/handle/10.2312/15001)) |
| Dual quaternions, not chosen (D6) | Kavan, Collins, Žára and O'Sullivan, *Geometric Skinning with Approximate Dual Quaternion Blending*, ACM Transactions on Graphics 27(4), 2008 ([page](https://users.cs.utah.edu/~ladislav/kavan08geometric/kavan08geometric.html)) |
| The middle of several turns (M5) | Markley, Cheng, Crassidis and Oshman, *Averaging Quaternions*, Journal of Guidance, Control, and Dynamics 30(4), 2007 ([record](https://ntrs.nasa.gov/citations/20070017872)) |
| Fades that need only one movement (M5) | Bollo, *Inertialization: High-Performance Animation Transitions in Gears of War*, GDC 2018 ([talk](https://gdcvault.com/play/1025165/Inertialization-High-Performance-Animation-Transitions)) |
| Another body, not planned (§7) | Gleicher, *Retargetting Motion to New Characters*, SIGGRAPH 1998 ([page](https://graphics.cs.wisc.edu/Papers/1998/Gle98/)) |
