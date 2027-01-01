# ayatsuri — Current State

> Refreshed every release. CLAUDE.md is preferences/process/procedures
> (durable); this file is **state** (volatile).

**Last updated**: 2026-12-31

## Version

**0.9.0**, cut on 2026-12-31. Its tag is the maintainer's to set. 0.8.0 is the last one on GitHub until then.

## Where it stands

- **M0 is done**: the repository, the decisions, the gate, and the probes' answers ([plan](plan.md#probes-for-m0)).
- **Phase 1.1 is done**: bones, poses, and soorat's joints from them ([guide](../guides/bones-and-a-pose.md)).
- **Phase 2.1 is done**: movements of keys, with easings, and a pose from them at any time ([guide](../guides/movements.md)).
- **Phases 1.2 and 1.3 are done**: a surface is bound to its bones, and the mesh bends with them ([guide](../guides/binding-and-bending.md)). They are the second bundle, `dist/ayatsuri-rig.cyr`, with katachi 0.1.2.
- **Phase 2.2 is done**: the model with its bones and movements as a glTF file ([guide](../guides/files.md)).
- **Phase 2.3 is done**: soorat reads the files back to the last bit, and Blender plays them. It drops the slopes of soft keys, so there is a way to save for it ([ADR 0016](../adr/0016-straight-keys-for-those-who-need-them.md)).
- **Phase 2.1b is done**: `build`, `pose` and `film` as commands of a model ([guide](../guides/a-model-with-commands.md)).
- **Phase 1.4 is done** here: the [cart](../examples/models/cart.cyr) whose rider ducks, and its table for cyrius-mine-cart. The change to the game is [a patch](mine-cart-duck.md), and it is in the game since 2026-12-29 (its `bf609f7`).
- **0.1.0 is released.** It was tried from GitHub in two fresh projects, a game and a model.
- **0.2.0, soft skin, is released** ([guide](../guides/soft-skin.md)). It was tried from GitHub in two fresh projects, a game and a model, on all three targets. A surface follows its bones by its shape ([note 005](../architecture/005-weights-are-solved-at-once.md)), and four of them at most, without a tear ([ADR 0017](../adr/0017-less-the-fifth-and-the-rest-by-squares.md)). What lies on it follows the same bones ([ADR 0018](../adr/0018-what-lies-on-a-body-is-bound-like-it.md)). `check` names four mistakes of a rig ([ADR 0019](../adr/0019-what-is-wrong-with-a-rig.md)). An arm in one skin bends by 120° at elbow and wrist. A whole figure can't be made with katachi yet; the tests have one of their own.
- **0.3.0, movement by rules, is released** ([guide](../guides/steps.md)). It was tried from GitHub in two fresh projects, a game and a model, on all three targets. A hand or a foot goes to a place, and its joint bends to one side ([ADR 0020](../adr/0020-a-joint-has-one-side.md)). Feet stay where they are put down in all six gaits, and a hand stays on a lever ([ADR 0021](../adr/0021-feet-stay-in-every-gait.md)).
  sharira's bodies stand as rigs ([ADR 0022](../adr/0022-shariras-bodies-stand-on-the-ground.md)). It was to wait for sharira's 2.3 and 2.4 in part, and doesn't: how sharira 2.2.0 is asked makes up for both.
- **0.4.0, mixing, is released** ([guide](../guides/mixing.md)). It was tried from GitHub in two fresh projects, a game and a model, on all three targets. Several movements by weight, over a part of the body and on top ([ADR 0023](../adr/0023-the-middle-of-turns-is-even.md)); fades that play only the new movement ([ADR 0024](../adr/0024-a-fade-plays-one-movement.md)); time that doesn't drift, marks, movements in step, and where a figure is led
  ([ADR 0025](../adr/0025-time-is-a-long-sum-and-steps-lie-between-marks.md)). All of it is in the bundle for games.
- **0.5.0, ready for the frontend, is released** ([guide](../guides/in-a-window.md)). It was tried from GitHub in two fresh projects, a game and a model, on all three targets. A window changes a rig by a list of steps, takes them back bit for bit, and saves them as CYML, as TOML or as a program ([ADR 0026](../adr/0026-programs-and-lists.md), [ADR 0027](../adr/0027-taking-back-is-putting-back.md)); handles move several bones and leave keys
  ([ADR 0028](../adr/0028-a-handle-leaves-keys.md)). There is no window yet: [a program](../examples/models/window.cyr) stands in for it. It is all in the second bundle, which needs `bayan` of the stdlib now.
- **Decided on 2026-12-29**: what is written is a program, and what a window makes is a list of steps. That is hada's answer as well, and it goes for katachi's models, too (W5).
- **0.6.0, in the engine, is released**. kiran 2.0.0 is out since 2026-12-31, and the maintainer gave the word the same day. It was tried from GitHub in three fresh projects on all three targets: a game, a model, and a game of kiran's.
  - A rig with its movements from a file that soorat has loaded ([guide](../guides/figures-from-files.md), [ADR 0029](../adr/0029-a-rig-from-a-file-keeps-its-numbers.md)).
  - kiran's figures move through this library ([guide](../guides/in-kiran.md), [ADR 0030](../adr/0030-in-kiran-one-call-moves-all-figures.md)). The bundle for that is kiran's and is handed over: `tests/kiran/src/movement.cyr` and [R15](plan.md#r15-in-full). Until kiran has it, a game takes that file and the shim beside it.
  - On a graphics card, 0 of 10,000 pixels differ between what the card bends and what is bent here.
  - Capsules, for clothes and hits ([guide](../guides/clothes-and-hits.md), [ADR 0031](../adr/0031-a-figure-is-capsules-for-others.md)).
- **0.7.0, hair on a figure, is released** ([guide](../guides/hair.md)). It was tried from GitHub in five fresh projects on all three targets: a game, a model, a game of kiran's, a model with loose hair, and a game that reads that.
  - A root goes along with its triangle of the skin ([ADR 0032](../adr/0032-a-root-goes-along-with-its-triangle.md)).
  - A row of bones lies along points: a ponytail that a rope of tawami swings, which any player of glTF shows ([ADR 0033](../adr/0033-a-tail-is-a-row-of-bones.md)).
  - Loose hair is combed by a few locks, in a program or in a window ([ADR 0035](../adr/0035-hair-is-combed-by-a-few-locks.md)), and lies in the `.glb` as a chunk of its own ([ADR 0034](../adr/0034-hair-is-a-chunk-of-its-own.md)). What kiran has to do to show it is [R17](plan.md#r17-in-full).
- **0.8.0, hardening, is released**: a [hardening pass](../audit/2026-12-31-hardening.md) and a [security audit](../audit/2026-12-31-security.md), with nothing open. What a stranger's file can ask for has limits, every public call is fuzzed and run by a suite, and every example of the guides is compiled and run. It was tried from GitHub in five fresh projects on all three targets.
- **0.9.0, the freeze, is done**: [eleven points](freeze.md) about names, calls and promises are decided, and what stays until 2.0.0 is written down ([ADR 0036](../adr/0036-what-is-frozen.md), [the list](../frozen.txt)). The gate compares it with the code. For rigs written before there are a [guide](../guides/moving-to-0.9.md) and a script.
- **Next** is 1.0.0 ([roadmap](roadmap.md#100--stable)). Until then there are only repairs.
- **Known limits since 0.7.0**
  - Loose hair was never drawn by soorat here, only measured, and painted by a script: the component for that is kiran's (R17).
  - Hair was moved with tawami 0.6.0, whose bodies stand still in their world. That is right for a trunk that carries all of it and a head that turns. Arms that swing under long hair take bodies that can be led. tawami 0.7.0 has them, and the cape lies on such, but hair wasn't tried with them yet.
  - Strands are kept out of the part that they grow on, and of no other. Where one meets a shoulder head-on, a link can turn by more than 40°: 4 of 300 on the sample head.
  - Blender drops the hair when it writes the file again.
- **Known limits since 0.6.0**
  - Hands and feet of a figure from a file don't reach for anything: that is in the second bundle, which refuses such a rig.
  - soorat takes about 1 ms for the matrices of a person who walks straight on, where ayatsuri takes 0.02 ms: a bone that turns about one axis, beside the middle, goes a long way there (R16). It costs a game with ten such figures 10 ms a frame, with kiran alone as well.
- **Decided on 2026-12-28**: katachi's writer carries the numbers of bones and weights ([ADR 0010](../adr/0010-katachi-carries-the-numbers.md)). It is in katachi since 0.1.1, and so in the 0.1.2 that the second bundle takes.
- **Open, for the maintainer**: nothing.

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Tests

- **Of the library**: thirty-eight suites with 1,722 checks, on x86_64, aarch64 and Windows (wine), and with checked array bounds. What they measure, 190 numbers, the bytes of four files among them, is the same on all of them to the last digit
- a second calculation in 60 digits for poses and for movements, and in exact fractions for weights, `tests/reference/`, whose tables of expected values the gate checks
- a second calculation in 60 digits for limbs that reach, which finds their bend by halving and turns nothing by quaternions
- a second calculation in 45 digits for poses that are mixed and for poses in a fade, which has turns as matrices and no polynomials that are given
- a person who walks, runs, does half of each, stands still and waves, played a second time from its file in exact fractions and 45 digits: 72 poses within 1.3e-7, and 13 feet in the same ticks
- a second calculation for weights by the shape, down to four bones, and of what lies on a surface, for five models: within 1e-12
- seven fuzzers under poisoned memory. The first six: 4,000 random rigs, posed with numbers that sometimes are none, and drawn by soorat; 600 random movements; 500 random surfaces, bound, bent, checked and written; and 400 random surfaces and heaps of faces that follow random bones by their shape. Once 16,000 of the last. And 10,600 places that random limbs reach for, 127 hands that hold and 42 gaits; once twenty times as many, which found a stretched limb that missed its end by a ten-millionth. And 150 figures that do 4,850 things in 30,000 ticks of a game; once forty times as many
- 16 models with bones and movements as files, a figure with belt and helmet among them: the same bytes on all three targets, no error and no warning from Khronos's validator, read back by soorat to the last bit, and played by a program that knows only the specification. The same models with straight keys, for Blender. What Blender 5.3.1 makes of all of them is looked at by hand, with `scripts/blender.py`. That was done for 0.1.0 and not again since, as the code that writes files is the same to the last letter
- the commands of a model, by way of the cart: its files are the same on all three targets, 21 wrong command lines are refused, what `check` says of a sleeve with each of five mistakes is what it has to say, and a second program draws five riders from 20 places without a wrong pixel
- four examples, the arm, a horse, a person and what stands in for a window, with the output they must print. The horse's file is played by a program that knows only the specification, and its feet stand still there within 0.52 mm, in four gaits
- 10,000 random changes to a rig by way of the list, taken back, done again and taken back once more, with every byte of the rig compared after each; every direct change against a rig that was made like that from the beginning; handles by where the bones are afterwards; and 29 files that are wrong, with what is said about each
- 1,200 random changes that make the same rig from a CYML file, a TOML file and a written program, whose bytes are the same on all three targets
- rigs from 250 random files, as soorat's loader hands them out: bones in any order, turned, sized and mirrored at rest. At 3,000 moments the joints are those of soorat's own player, bit for bit. And 40 figures that are made here, each from a file as well, with its bones turned in any way: 16,000 ticks of a game in which both look alike within 1.2e-6
- time that goes back and forth at any speed for 300,000 ticks: the nearest f64 to the exact sum
- **in a world of kiran 2.0.1**, by its released bundles, on all three targets (`tests/kiran`, `tests/others`): one movement as kiran has shown it before, and four fades as this library gives them by itself, both bit for bit; a person who is sent along a path at three speeds, whose feet slip by less than 0.2 mm; one whom its steps lead, for 300 m and around a circle; one that is loaded in the middle of a fade; six changes of level, after which each plays what is in their own file; and one that runs into a ball of impetus's
- a person who walks and runs in a cape of tawami 0.7.0, in no moment of which any place of the cloth is in the figure
- all 58 examples of the README and the guides, word for word, in programs that look whether they do what the text says (`tests/guides`)
- **by hand**, as it needs more than a machine of CI has: `scripts/gates.sh screen` draws an arm, a horse and the cart on a graphics card
- capsules measured for 400 heaps of vertices: each holds all of its own, and takes at most 3 % more room than what the vertices were laid on
- an eighth fuzzer: 6,000 files, half of them spoiled, and capsules of any numbers; once 200,000
- **hair**, in `tests/hair` with tawami 0.6.0, on all three targets with the same bytes: a ponytail of eight bones through two movements, in the figure at no moment by two counts, and 5.2e-7 m from it in another reader at most; 300 loose strands, the same from a program, CYML and TOML, combed a second time in Python within 6e-8 m, read by a game with soorat 2.4.3, whose roots are where the model has them within 2e-15 m; and, on x86_64, swinging through both movements without a strand in the figure by tawami's count
- the names of 46 bones of two files, by way of soorat 2.4.3 and by a second reader; and eight threads that move figures of one rig, each to the same bits as alone, on all three targets
- a tenth fuzzer: 90,000 calls in any order, of every public call that the other nine don't make; the gate fails when there is one that none of them makes
- a ninth fuzzer: 400 models with random hair, combed while memory is refused at times, and 8,000 files of it that are torn
- a seventh fuzzer: 60 windows with 9,600 changes and pulls while memory is refused at times, and 3,000 lists with bytes changed, cut and doubled; once forty times as many
- **Of what the plan rests on**: four probes, on x86_64, aarch64 and Windows (wine), with the same findings and the same 11 files on all three; three second calculations in Python; Khronos's validator and soorat on the files with bones.
- `bash scripts/gates.sh` runs all of it in about two minutes, most of which is qemu. On a machine that others work on too, `TOGETHER=3 CORES=4` before it takes ten. In CI a missing target or tool is a failure, not a skipped part. CI passes: for 0.8.0 on GitHub, in four minutes, with a real aarch64. The release after it took 38 seconds
- **On a real aarch64**: until 2026-12-29 that target was qemu alone. Then the whole section `aarch64` ran on a Raspberry Pi with the toolchain for it: 1,117 checks, and all 150 numbers and 106 files as on x86_64, to the last bit. Since then CI has a machine of that kind

## Speed

`cyrius bench tests` on one core of a Ryzen 7 5800H with a load of about 4 on 16 threads, 2026-12-29, for 64 bones: turned 18 µs, matrices in f64 17 µs, joints for soorat 10 µs, soorat's matrices 26 µs. With a load of 20 to 25, on 2026-12-31: a rig of 64 bones from a file 0.18 ms, the names of its bones 0.06 ms (with a load of 40), its tick in a fade 138 µs, where the same rig made here takes 152; its capsules 0.12 ms in a tick, and 0.12 s, once, to measure them by 10,000 vertices. With a load of 20, where those take 2.1 to 2.2 times as long, the pose of a movement in which all 64 bones turn takes 95 µs when it is
even and 30 µs when it is soft; joints take 18 µs there since phase 2.1. A surface of 10,000 vertices, with a load of about 4: bound to a
bone in 0.4 ms, a run over all of it 4.2 ms, a bend 2.4 ms. Its file takes katachi 0.46 s, as straight as it is, and bones add nothing that can be measured. With a load of 7 to 8, a figure of 10,000 vertices and 15 bones finds its weights in 0.24 s (0.37 to 0.49 s with a load of 15 to 20), a belt of 4,000 vertices takes those of the figure in 0.19 s, and `check` looks at one pose of both in 23 ms. A limb reaches for a place in 6 µs, and a horse gets its trot in 9 ms. In a game a figure of 64 bones takes 54 µs in a tick with one movement and 72 µs in a fade, with soorat's joints; a fade begins in 0.21 ms, two movements in step take 0.14 ms, and a hundred figures in fades 7.2 ms (load 16, `tests/go.bcyr`). In a window (load 30, `tests/list.bcyr`), on a surface of 10,000 vertices with 15 bones: one move of the mouse 7.7 ms with the bent surface, a key taken back 1.2 µs, a stroke over 200 vertices 2.2 ms, a bone taken out and put back 2.8 ms; a list of 1,000 keys is read in 16 ms. What was measured for later phases is in
the [notes](../architecture/README.md).

Hair, on 2026-12-31: with a load of 5, 300 places on a head 0.064 ms in a tick, with three bones at each 0.14 ms, and a ponytail of eight bones along points 0.013 ms. With a load of 13, 300 strands of 16 links combed on a figure of 7,000 faces 0.19 s, and 2,000 of them 1.45 s.

## Dependencies

- stdlib — see `cyrius.cyml`
- soorat 2.1.0, its core: joints and matrices ([ADR 0006](../adr/0006-soorats-bones-and-keys.md)). 0.6.0 needs no newer one, and is tried with 2.4.2 as well, which kiran 2.0.1 has, and with 2.4.3
- For the second bundle only, behind the feature `rig`: katachi 0.1.2 with hisab 3.6.0, and sharira 2.2.0 in f64 for reaching and steps
- `tests/hair` has a manifest of its own, with the versions above and tawami 0.6.0, and `tests/others` has tawami 0.7.0
- `tests/kiran` and `tests/others` have manifests of their own, with kiran 2.0.1 and what it is released with: soorat 2.4.2 (`tests/others` has 2.4.3, which tells the names of bones), hisab 3.6.2, raasta 2.1.1, impetus 2.1.1, chitra 1.5.0, sankoch 2.10.2, and mabda 4.5.4 for the graphics card
- The probes have a manifest of their own with all four, and katachi 0.1.0 in it

## Users

cyrius-mine-cart, since its [patch](mine-cart-duck.md) is in ([ADR 0002](../adr/0002-the-rider-first.md)). It holds the written table and doesn't depend on ayatsuri.
