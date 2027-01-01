# ayatsuri — Roadmap

> The order of work up to 1.0.0. Each phase is one step: it ends with its tests on three targets, its documents, benchmarks and a CHANGELOG entry, and the gate passes. The
> [plan](plan.md) has the reasons, the decisions and the measurements; [`state.md`](state.md) says where it stands.

**The goal**: a model gets bones and movements in the same few lines in which it gets its shape, and a game plays and mixes them, with results that are right and the same everywhere. The kiran port keeps priority over all of
this, and nothing here blocks it.

| Release | Theme | Milestone | State |
|---|---|---|---|
| — | Preparation | M0 | done 2026-12-28 |
| **0.1.0** | A rig, and movements in a file | M1 and M2 | released 2026-12-29 |
| **0.2.0** | Soft skin | M3 | released 2026-12-29 |
| **0.3.0** | Movement by rules | M4 | released 2026-12-29 |
| **0.4.0** | Mixing | M5 | released 2026-12-29 |
| **0.5.0** | Ready for the frontend | M6, ayatsuri's half | released 2026-12-29 |
| **0.6.0** | In the engine | M7 | released 2026-12-31 |
| **0.7.0** | Hair on a figure | M8 | released 2026-12-31 |
| **0.8.0** | Hardening | | released 2026-12-31 |
| **0.9.0** | The freeze: names and calls are settled | | cut 2026-12-31 |
| **1.0.0** | Stable | | |

## Gates in other projects

What a phase waits for that isn't in our hands. None of it is worked on from here; the [plan](plan.md#5-requests-to-other-projects) has the requests.

| Gate | Where | Holds up | Today |
|---|---|---|---|
| **W1** ✅ A public way to read a mesh (R1) | katachi, its phase 4.1 | — | open since 2026-12-29: katachi 0.1.2 has it, and the second bundle takes that |
| **W2** ✅ Move one vertex (R2) | katachi, its phase 4.1 | — | open since 2026-12-29, with W1: `katachi_vertex_to` |
| **W3** The bend for angles under 1.41 mrad, and knees that bend one way (R6) | sharira, its 2.3 | nothing any more: 4.1 found a way to ask that keeps clear of it | planned there |
| **W4** Feet that don't slide in every gait (R6) | sharira, its 2.4 | nothing any more: 4.2 found out what to tell it | planned there |
| **W5** ✅ Is a model from the window a program, a list of edits, or both? | katachi, its phase 7.2, and hada, its 7.4 | — | both, since 2026-12-29, for all three: what is written is a program, and what the window makes is a list of steps ([ADR 0026](../adr/0026-programs-and-lists.md)) |
| **W6** The frontend's first window | a repository of its own | nothing here: a program without a window stands in for it | not begun |
| **W7** ✅ kiran in Cyrius | kiran's port | — | open since 2026-12-31: kiran 2.0.0 |
| **W8** ✅ Draw a bent model (R4) | soorat | — | open since 2.1.2, which has `SrModelPipeline` |
| **W10** ✅ Strands that move | tawami | — | open since 2026-12-30: its 0.6.0 has them (`tawami_hair`) |
| **W11** ✅ Draw strands (R13) | soorat | — | open since 2.3.0 (`SrHairPipeline`) |
| **W9** ✅ A writer that carries numbers for each vertex (R3) | katachi 0.1.1 | — | open since 2026-12-29: katachi 0.1.2 has it, too |

**What needs what here.** All gates are open that 0.6.0 waited for. What is still asked of others is in the plan, and nothing waits for it.

## 0.1.0 — A rig, and movements in a file

*Done when* the rider of cyrius-mine-cart ducks in at least four pictures from one rig, and a movement written to a `.glb` is accepted by Khronos's validator, read back by soorat to the last bit, and played by Blender.

- [x] **M0 Preparation** (2026-12-28) — repository, decisions, probes, and the gate on three targets.
- [x] **1.1 Bones and a pose** (2026-12-29). Bones with names, parents and places; turning, moving and sizing a bone; soorat's joints and matrices from it ([guide](../guides/bones-and-a-pose.md)). The first bundle. A chain of up to 128 bones ends
      where the formula says, within 1 ulp; poses agree with a second calculation in 60 digits within 7e-16; and at rest soorat's matrices are the identity to the last bit ([ADR 0011](../adr/0011-rest-is-exact.md)). The gate compares what the
      suites measure on every target.
- [x] **1.2 Binding by hand** (2026-12-29). A part to a bone; a run from one bone to the next along a line; a single vertex ([guide](../guides/binding-and-bending.md), [ADR 0013](../adr/0013-a-run-hands-on-what-a-bone-has.md)). The second bundle. Every vertex of the sample models has
      at most four bones, the largest first; their weights sum to 1 within 2.2e-16, and within 4.1e-8 in f32, where glTF's validator allows 2e-7 for each. Weights are within 3.4e-16 of exact fractions. A vertex without a bone is counted and named.
- [x] **1.3 A posed model** (2026-12-29). The mesh bent in f64, as a plain katachi mesh ([ADR 0014](../adr/0014-a-skin-bends-its-own-mesh.md)). At rest nine parts of every kind give the same file, byte for byte. The tube, bent by 90°, has every corner within 1.2e-16 m of its
      formula and 341/360 of its volume, which was worked out by hand; katachi's `check` finds nothing, and the file is the same on three targets.
- [x] **1.4 The rider** (2026-12-29). The cart of cyrius-mine-cart as a [model](../examples/models/cart.cyr) with four bones and one movement. Its two ends give the table that the game has, byte for byte; with five riders it has 128 rows, of which 38 face the viewer at once at most.
      In a copy of the game `mine-cart --check` passes, and 168 beams hit at the same ticks as before. The change to the game is [a patch](mine-cart-duck.md), which the maintainer applied the same day.
- [x] **2.1 Keys and easing** (2026-12-29, ahead of 1.2). Movements of keys, with five easings that glTF can hold ([guide](../guides/movements.md), [ADR 0012](../adr/0012-a-movement-is-what-gltf-can-hold.md)). At a key a movement gives the key, bit for bit.
      Between them even and held tracks give the nearest f32 of the specification's formulas, and soft ones are within 1 ulp of the largest key, by a second calculation in 60 digits. soorat's own player gives the same joints, bit for bit.
- [x] **2.1b Pictures of a movement** (2026-12-29). `pose` and `film` as commands of a model, and `build` with its bones ([guide](../guides/a-model-with-commands.md)). Six pictures of the rider's duck, as plain models, have the same bytes on three targets, and the first and
      the last are the model itself.
- [x] **2.2 Bones and movements in glTF** (2026-12-29). katachi's writer carries each vertex's bones and weights into the file ([ADR 0010](../adr/0010-katachi-carries-the-numbers.md)); bones, a skin and movements are added to the file that it has
      finished ([guide](../guides/files.md), [ADR 0015](../adr/0015-bones-are-added-to-a-finished-file.md)). For 15 models with 3,637 vertices Khronos's validator finds no error and no warning, and every vertex has the bones and weights of its vertex in the mesh, found a
      second time by its face. Two lips that touch in one part open by the chord of their angle. Weights that don't sum to 1, bones that don't exist and vertices without a bone are refused, and no file is written. What katachi wrote is in the file unchanged; a model
      without a rig is written by katachi alone.
- [x] **2.3 Read back by others** (2026-12-29). soorat reads the bones, the weights of all 3,637 vertices and all 339 keys of 15 models back to the last bit (`tests/soorat`, in the gate). A reader written from the specification alone puts every vertex where 1.3 does. How near that is
      was to be 1e-7 m; the tube of a metre is within 3.1e-8. For larger models it can't be a fixed number, as the steps of an f32 grow with the size, so the gate now works out for each vertex how much rounding to f32 can cost there, and no vertex is farther off than 0.17 of it.
      **Blender 5.3** plays held and even movements right and drops the slopes of soft keys ([note 009](../architecture/009-what-blender-leaves-out.md)). So there is a second way to save, with straight keys ([ADR 0016](../adr/0016-straight-keys-for-those-who-need-them.md)), and saved
      that way the rider is within 0.6 µm there. The maintainer has pictures from Blender of both.
- [x] **Release 0.1.0** (2026-12-29)

## 0.2.0 — Soft skin

It starts when a figure needs soft skin: the rider's 20 triangles don't.

*Done when* an arm with elbow and wrist bends to 120° and a figure raises it by 80°, without a weight set by hand and without a tear, and `check` finds the four mistakes in four broken rigs.

- [x] **3.1 Weights from the shape** (2026-12-29). By the warmth of the bones, solved directly ([note 005](../architecture/005-weights-are-solved-at-once.md)). On a tube they are within 2e-5 of the formula at rings 5 mm apart, and four times better at every halving, with triangles and
      with quads. A second program works them out again for four surfaces, a figure with 15 bones among them, and differs by less than 1e-14. 10,000 vertices take 0.37 s. The weights have the same bits on three targets.
- [x] **3.2 Down to four without a tear** (2026-12-29, [ADR 0017](../adr/0017-less-the-fifth-and-the-rest-by-squares.md)). The fifth weight is taken off, and what is missing goes to the four by squares. On the figure of the probe no edge gets longer than 1.60 times what it gets with all bones when an arm
      is raised by 80°, and 1.19 times with a leg forward by 60°. With three times as many vertices it is 1.45 and 1.18.
- [x] **3.3 What the warmth can't reach** (2026-12-29, [ADR 0018](../adr/0018-what-lies-on-a-body-is-bound-like-it.md)). A belt takes the weights of the body under it; in five poses its distance, 5.4 mm, changes by 2.0 mm at most, and it is never nearer than 4.7 mm. A helmet follows the head alone and never touches it. A skin with a hole works as it
      is. A piece that no bone sees is named by its part and first vertex, and nothing is bound.
- [x] **3.4 `check` for rigs** (2026-12-29, [ADR 0019](../adr/0019-what-is-wrong-with-a-rig.md)). A vertex without a bone, more than four bones, a joint that keeps less than a third of its volume, and one that bends until faces turn inside out. Each has a rig that fails it and one that just passes, and the message
      names bone, part, movement and moment. The gate has a sleeve with each of them, on three targets.
- [x] **3.5 The arm and the figure** (2026-12-29, [guide](../guides/soft-skin.md)). An [arm](../examples/models/arm.cyr) in one skin bends by 120° at elbow and wrist, and `check` finds nothing; without its two half-turned bones it finds four problems. The elbow loses as much volume as 0.70 radii of the arm have, and 1.13
      without help, which is what a formula says. The figure of the probe, with belt and helmet, raises an arm by 80° and takes a step, as a file that soorat reads and Khronos's validator accepts. **It still has a mesher of its own in the tests**: a whole figure in one closed skin takes katachi's bridges (its phase 4.3) or
      joined solids (its M6).
- [x] **Release 0.2.0** (2026-12-29)

## 0.3.0 — Movement by rules

*Done when* a four-legged figure trots, and no foot moves by more than 1 mm while it is down.

- [x] **4.1 Reaching** (2026-12-29, [ADR 0020](../adr/0020-a-joint-has-one-side.md)). A hand or a foot at a point, with the side to which the elbow or knee bends; the angle comes from sharira. At 20,000 random places the end is no farther from its place than 2.4e-14 of the limb's length,
      by a second formula. That is without W3: how sharira is asked keeps clear of its gap ([note 010](../architecture/010-how-sharira-is-asked.md)). Joints keep to a range of their own, forwards and backwards, and a point out of reach is an error. A limb may have a half-turned bone in its joint.
- [x] **4.2 Steps into a movement** (2026-12-29, [ADR 0021](../adr/0021-feet-stay-in-every-gait.md)). Keys where each foot is put down and lifted, and as many between them as it takes ([note 004](../architecture/004-what-keeps-a-foot-still.md)): 55 for each leg in a trot of 0.8 s, and a foot is never
      farther than 0.54 mm from where it was put down. The end is the beginning, bit for bit, and after ten hours it is the same. What the body does in the meantime, the legs allow for. A hand stays on a lever by the same way.
- [x] **4.3 sharira's bodies as rigs** (2026-12-29, [ADR 0022](../adr/0022-shariras-bodies-stand-on-the-ground.md), [guide](../guides/steps.md)). A skeleton for two or four legs and a mass, every bone named. A cat, a horse and a person stand on the ground and do all their gaits, within a millimetre. sharira has the back of a
      four-legged body upright and the legs of a two-legged one in the middle of its back; both are put right here. Two-legged figures have no arms until sharira gives them some (R10). The sample is a [horse](../examples/models/horse.cyr), whose finished file a reader plays that knows only the specification.
- [x] **4.4 The other gaits** (2026-12-29, with 4.2): walk, canter and gallop, and a person's walk and run. All six keep the limit of 4.2, with 0.42 to 0.58 mm. W4 wasn't needed: sharira is told a stride with which its feet stay.
- [x] **Release 0.3.0** (2026-12-29)

## 0.4.0 — Mixing

For games, so all of it is in the first bundle, which has no katachi in it.

*Done when* a figure walks, then runs, and waves meanwhile, and each result agrees with a second calculation in more digits.

- [x] **5.1 Several movements by weight** (2026-12-29, [ADR 0023](../adr/0023-the-middle-of-turns-is-even.md)). The middle of up to eight poses. For turns it is the even one, as between two keys: about one axis the mean of the angles. Places and sizes are exact in f64, and turns off by 1.1e-16 at most, against a second calculation in 45 digits. The order
      in which the poses are named doesn't matter, to the last bit.
- [x] **5.2 Time** (2026-12-29, [ADR 0025](../adr/0025-time-is-a-long-sum-and-steps-lie-between-marks.md), [guide](../guides/mixing.md)). Once or in a loop, faster and slower, and marks such as "the left foot". After a million ticks, even ones and random ones, the time is the nearest f64 to the exact sum. A movement that plays once stops at its last key and says so, in
      the tick that gets there, whether a game counts its ticks or measures them in f64 or f32. Every mark comes by once in each cycle, also when a tick takes several.
- [x] **5.3 In step** (2026-12-29, ADR 0025). Movements are divided by the marks that they share. At 21 weights between a walk of 1.0 s and a run of 0.7 s both are at each mark in the same tick, and so are a walk on four legs, a trot and a canter, whose feet come at other parts of the cycle. A gallop's come in another order, and that is an error.
- [x] **5.4 Fades** (2026-12-29, [ADR 0024](../adr/0024-a-fade-plays-one-movement.md)). Only the new movement plays, and what the old pose was away from it dies out. The first picture is the old pose and the last the new movement, bit for bit, on the tick that the length says. Between them a pose is within 2e-15 of its formula in 45 digits. One within another begins with
      what was shown last.
- [x] **5.5 Parts of the body, and movements on top** (2026-12-29). `ayatsuri_over` and `ayatsuri_add`. Bones outside of the part keep their bits, nothing of it changes nothing, and what is put on top and taken away again leaves the same joints.
- [x] **5.6 Where a movement leads** (2026-12-29, ADR 0025). A million strides of 1.4 m are 1,400,000 m, to the last bit, and a million around a curve are within 1e-14 m of their circle. A fade between walk and run covers half of the one way and half of the other. A foot that is down stays within 0.56 mm of its place in the world.
- [x] **A person who walks, runs and waves** (2026-12-29), the goal of this release. A second player in Python reads the three movements from the finished file and plays them by these rules in 45 digits: 72 poses agree within 1.3e-7, and all 13 feet come down in the same ticks.
- [x] **5.7 What it costs** (2026-12-29, `tests/go.bcyr`). A figure of 64 bones takes 54 µs in a tick with one movement, soorat's joints included, and 72 µs in a fade. soorat's part alone, one movement and the matrices for drawing, takes 72 µs beside it. A hundred figures that all fade take 7.2 ms, and with matrices about 10, of a frame's 16.7. Nothing is
      allocated from tick to tick, nor when a fade begins.
- [x] **Release 0.4.0** (2026-12-29)

## 0.5.0 — Ready for the frontend

The window is the first step of the frontend, in a repository of its own. katachi and hada have their halves of the same release. This is ayatsuri's.

*Done when* the frontend turns a bone with the mouse, and the surface follows. The frontend isn't begun (**W6**). Until it is, a program without a window stands in for it, as in hada: it gets what a mouse would tell it.

- [x] **6.1 A decision: rigs as data?** (2026-12-29, [ADR 0026](../adr/0026-programs-and-lists.md)) What is written is a program, and what is made in the window is a list of steps, saved as CYML or TOML. That is hada's answer, too, and katachi's.
- [x] **6.2 One change, one call, and back** (2026-12-29, [ADR 0027](../adr/0027-taking-back-is-putting-back.md), [guide](../guides/in-a-window.md)). Bones, movements, keys, marks and weights, each changed by one call that does nothing when it is refused; also taking out, another name, and a bone hung on another. 10,000 random changes, all taken back
      one after the other, done again and taken back once more: after each the rig is the one that was there, byte for byte. A changed rig is the same as one that is made like that from the beginning. The weights of a vertex sum to 1 after a stroke of the brush.
- [x] **6.3 A pose in memory within a frame** (2026-12-29). One move of the mouse on a figure with 10,000 vertices and 15 bones takes 7.7 ms on one core, at a load of 30: the step before taken back, the bone aimed at the mouse, the pose from the movement, and the surface bent. The pose and the surface are most of it. The bits are those of 1.3, as it is the same call.
- [x] **6.4 Handles** (2026-12-29, [ADR 0028](../adr/0028-a-handle-leaves-keys.md)). A hand that takes its arm along, a back that bends as one, and a point of the surface that the mouse holds. A pulled hand is within 0.05 µm of its place, by a second look at the bones. All that is left are keys: without a handle and without the list they make the same movement, bit for bit.
- [x] **6.5 The list as a file** (2026-12-29): CYML or TOML, and a program. 1,200 random changes make the same rig from each of the three, bit for bit, and the files are the same on three targets. 200,000 numbers of every size are read as they were written. Of 3,000 files with bytes changed, cut and doubled, about two in seven can still be read; the others are
      refused, with the line, and change nothing.
- [x] **Release 0.5.0** (2026-12-29). After it ayatsuri waits for kiran's port, by the maintainer's word of the same day.

## 0.6.0 — In the engine

It waited for **W7**, kiran's port. kiran 2.0.0 is out since 2026-12-31, and the maintainer gave the word the same day.

*Done when* a scene in kiran shows a figure that walks where it is told.

- [x] **7.0 A rig from a file that soorat has loaded** (2026-12-31, [ADR 0029](../adr/0029-a-rig-from-a-file-keeps-its-numbers.md), [guide](../guides/figures-from-files.md)), in the bundle for games. What soorat's own player makes of 250 random files comes out of it bit for bit. Files turn their bones as their modeler likes: the same figure with its bones turned in any way looks alike within
      a millionth of a metre, in fades, in step, and with one movement over another. Broken files are refused, each with the bone or the movement it is about.
- [x] **7.1 kiran's `AnimState` mixes through this library** (2026-12-31, [ADR 0030](../adr/0030-in-kiran-one-call-moves-all-figures.md), [guide](../guides/in-kiran.md)). In a world of kiran 2.0.0, by its released bundles, 800 pictures with four fades have the bones that 5.4 gives, bit for bit, and a figure with one movement has those that it had before, also faster and backwards. Movements go backwards here since this phase, as they
      can there.
      **The goal of this release**: sent along a path by kiran's walkers, at 0.6, 1.0 and 1.4 m/s, a figure walks there, its feet slip by less than 0.2 mm while they are down, and it stands still where it was told to go.
  - The bundle for it belongs to kiran and is handed over as a file that is tried here (R15). Until a release of kiran has it, a game takes that file.
- [x] **7.2 On the screen** (2026-12-31). kiran draws the figure, bent by its bones on the graphics card, and beside it the mesh that 1.3 has bent, as a plain model: an arm at 120°, a horse in its gallop and the cart's rider. 0 of 10,000 pixels differ, where 25 were allowed. The arm a tenth of a second earlier differs in 376. `scripts/gates.sh screen` draws them again, on a machine with a card.
- [x] **7.3 What a figure is for others** (2026-12-31, [ADR 0031](../adr/0031-a-figure-is-capsules-for-others.md), [guide](../guides/clothes-and-hits.md)). A capsule for each bone, with its place, its turn, its speed and its spin in every tick: measured by the surface, whose vertices all lie in it, or told by hand. For tawami's phase 7.3 and for hits in impetus.
      A person walks and runs for 10.8 m in a cape of tawami's, and in 360 frames no thread and no face of it is in the figure, by tawami's own measure and by a second one. With capsules that don't go along it would be 8 mm deep. As bodies of impetus, led by speed and spin alone, they are where the figure is within 1e-17 m, and a ball in the way flies off.
  - tawami has bodies that move since its 0.7.0, which isn't released yet, so that was tried with its working copy (`scripts/gates.sh clothes`). It joins the gate with that release.
- [x] **Release 0.6.0** (2026-12-31)

## 0.7.0 — Hair on a figure

Asked for by the maintainer on 2026-12-30, for games. How hair **moves** is tawami's (its 0.6.0, phases 8.1 to 8.5, released on 2026-12-30), and drawing it is soorat's (R13, since its 2.3.0). Here is what hair has to do with a figure: where it grows, how it is combed, and what it must not go
through.

*Done when* a figure with a ponytail and one with loose hair turn their heads and walk: every root stays on the skin, no hair is in the head, neck or shoulders by tawami's own count, and the ponytail is in a `.glb` that soorat plays today.

- [x] **8.1 Where it grows** (2026-12-31). A root is a place on the surface: a face, and where on it. It goes along with its triangle in every pose, and so does the way in which the hair leaves the skin, for all roots in one call and without memory from tick to tick (`ayatsuri_roots`, `ayatsuri_root`, `ayatsuri_root_on`, `ayatsuri_roots_at`). What comes out is what
      tawami takes (`tawami_hair_lead_each`). On the figure of 3.5, which raises an arm, turns its head and steps, 300 roots are within 4e-16 m of the mesh that 1.3 bends, and on 120 random figures from files within 2e-15 for each metre of their triangles. 300 on a head take 0.064 ms.
- [x] **8.2 A ponytail, a braid, a fringe: hair as bones** (2026-12-31). `ayatsuri_along` lays a row of bones along points, those of a rope of tawami or any others, in rigs made by a program and in those from a file. So hair is drawn as any figure is, and can be written into a movement and a `.glb`. **This is hair for games that needs no new drawing**, and what a far figure gets later, too.
  - The figure of `tests/hair/` has a ponytail of eight bones. It hangs on the back, is 11.5 cm behind when the head stops after a turn by 70°, and swings on by 20 cm. In 482 pictures, also of a walk, it was never in the figure, by this library's count and by tawami's. soorat reads its file to the last bit, and by the specification alone no vertex is farther than 5.2e-7 m from where the model has it. The file is the same on all three targets, to the last byte.
- [x] **8.3 Loose hair, combed** (2026-12-31). Some hundreds of leading strands that lie between a few locks drawn by hand, with length, parting and waves. Each of these is a call and a step in the list of a window ([ADR 0035](../adr/0035-hair-is-combed-by-a-few-locks.md)). The `.glb` has the strands in a chunk of its own, which a game reads with one call ([ADR 0034](../adr/0034-hair-is-a-chunk-of-its-own.md)), and in every tick their roots go to tawami.
  - The head of `tests/hair/` is combed with 16 locks. From a program, a CYML file and a TOML file it is the same, bit for bit, and so is the whole file on all three targets. A second calculation in Python has every place of its 300 strands within 6e-8 m.
  - It looks around, and it walks off and looks back: in 482 pictures no strand is in the head, the neck, the shoulders or the back by tawami's own count, and every root lies on the skin, within the rounding of the file (1.4e-7 m).
- [x] **Release 0.7.0** (2026-12-31)

Left out on purpose: fur all over a body, hair that is cut or combed while a game runs, and strands that other programs show, for which glTF has no words.

## 0.8.0 — Hardening

The maintainer's word of 2026-12-31: first everything that is there is made sound, and then its names are frozen. No name and no call changes here.

- [x] **8.4 The hardening pass** (2026-12-31): [its report](../audit/2026-12-31-hardening.md). Five helpers fewer, the same bytes in every sample file, every public call run by a suite, and recording a movement four times as fast. Of the requests that were worked around one is answered (R14), and the others have their reasons.
- [x] **8.5 Security audit** (2026-12-31): [its report](../audit/2026-12-31-security.md). Five findings, all of them repaired: memory and time that a stranger's file could ask for, and hair that nobody could read again. A tenth fuzzer makes every call that the others don't, and the gate demands that from now on.
- [x] **8.6 Documents** (2026-12-31): all 57 examples of the README and the guides are compiled and run by the gate, word for word (`scripts/guides.py`, `tests/guides/`). Four of them were wrong.
- [x] **Release 0.8.0** (2026-12-31)

## 0.9.0 — The freeze

- [x] **9.1 Names and shapes of the calls are settled** (2026-12-31). What there was to decide was gathered during 0.8.0, kiran's agent was asked, and the maintainer took [all eleven points](freeze.md). There is a [guide](../guides/moving-to-0.9.md) and a script for rigs written before.
  - *Done when* the list of public calls is written down, and the gate fails when it changes: [`docs/frozen.txt`](../frozen.txt), 413 names and numbers ([ADR 0036](../adr/0036-what-is-frozen.md)).
- [ ] **Release 0.9.0**, then only repairs.

## 1.0.0 — Stable

- [ ] Every public function documented and tested. The suites run 80 % of the functions or more, by `cyrius coverage --exec`
- [ ] The same bytes for every sample file on three targets, and the same bits for every pose, in CI
- [ ] In the first bundle, every result within 1 ulp of its formula, against a second calculation in more digits
- [ ] A rig at rest gives the mesh back, bit for bit, for every sample
- [ ] Every sample file accepted by Khronos's validator and read by soorat, in CI
- [ ] Every mistake that `check` names has a rig that has it and one that just passes
- [ ] Fades, loops and marks over 1,000,000 ticks, with even and with random times
- [ ] Hostile input fuzzed; the security audit has no open finding
- [ ] Benchmarks recorded for every release
- [ ] Two users: cyrius-mine-cart, and kiran or the frontend
- [ ] From here on a call doesn't change its meaning without 2.0.0. The bytes of a file may, when a formula is repaired, but never without a line in the CHANGELOG

## For every release

- **The pins stay**: cyrius and the libraries keep their versions until the maintainer moves them, for all projects together. No phase moves one by itself. So a gate above is open when the maintainer has moved the pin to the release that has it. A dependency that a phase is the first to need is added at the release that was made for it.
- It is tried from a fresh project through a tag in a clone before it is tagged, and from GitHub afterwards.
- The probes of M0 stay in the gate until a suite of the library says the same, and go then.

## When somebody asks for it

- **A movement for another body** (retargeting), when a second figure needs it
- **More than one skeleton in a file** (R5, soorat)
- **Eight bones for a vertex**, which would lose 0.003 of a weight where four lose 0.19

## Out of scope for 1.0

- Falling limp: kiran or the game, with impetus
- Faces by mixed shapes: soorat doesn't play them
- Recorded movement, choosing from large libraries of it, and learned movement
- Cloth, and how hair moves: [tawami](https://github.com/MacCracken/tawami). Hair on a figure is 0.7.0
- A window with a timeline: the frontend, or salai
