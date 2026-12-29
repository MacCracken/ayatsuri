# ayatsuri — Current State

> Refreshed every release. CLAUDE.md is preferences/process/procedures
> (durable); this file is **state** (volatile).

**Last updated**: 2026-12-29

## Version

`VERSION` says **0.1.0**, which is not released. It comes after M2 ([roadmap](roadmap.md)).

## Where it stands

- **M0 is done**: the repository, the decisions, the gate, and the probes' answers ([plan](plan.md#probes-for-m0)).
- **Phase 1.1 is done**: bones, poses, and soorat's joints from them ([guide](../guides/bones-and-a-pose.md)).
- **Phase 2.1 is done**: movements of keys, with easings, and a pose from them at any time ([guide](../guides/movements.md)). Its two commands, `pose` and `film`, are phase 2.1b.
- **Phases 1.2 and 1.3 are done**: a surface is bound to its bones, and the mesh bends with them ([guide](../guides/binding-and-bending.md)). They are the second bundle, `dist/ayatsuri-rig.cyr`, with katachi 0.1.2.
- **Phase 2.2 is done**: the model with its bones and movements as a glTF file ([guide](../guides/files.md)).
- **Next**: the file read back by others (2.3), and `pose` and `film` as commands (2.1b). Both have all they need, but for a look in Blender. The rider (1.4) also needs work in katachi's example and in cyrius-mine-cart, which are the maintainer's to open.
- **Decided on 2026-12-28**: katachi's writer carries the numbers of bones and weights ([ADR 0010](../adr/0010-katachi-carries-the-numbers.md)). It is in katachi since 0.1.1, and so in the 0.1.2 that the second bundle takes.
- **Open, for the maintainer**: does kiran's `AnimNode::once`, which plays for ever, go into its port plan as a conflict ([R7](plan.md#5-requests-to-other-projects))?

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Tests

- **Of the library**: ten suites with 300 checks, on x86_64, aarch64 (qemu) and Windows (wine), and with checked array bounds. What they measure, 24 numbers, the bytes of three models among them, is the same on all of them to the last digit
- a second calculation in 60 digits for poses and for movements, and in exact fractions for weights, `tests/reference/`, whose tables of expected values the gate checks
- three fuzzers under poisoned memory: 4,000 random rigs, posed with numbers that sometimes are none, and drawn by soorat; 600 random movements; and 500 random surfaces, bound, bent and written
- 15 models with bones and movements as files: the same bytes on all three targets, no error and no warning from Khronos's validator, and read by a program of 258 lines that knows only the specification
- three examples with the output they must print
- **Of what the plan rests on**: four probes, on x86_64, aarch64 (qemu) and Windows (wine), with the same findings and the same 11 files on all three; three second calculations in Python; Khronos's validator and soorat on the files with bones.
- `bash scripts/gates.sh` runs all of it in about a minute, or in two when the machine is busy. In CI a missing target or tool is a failure, not a skipped part. CI has passed on every push so far, the last on 2026-12-29 for phase 2.1

## Speed

`cyrius bench tests` on one core of a Ryzen 7 5800H with a load of about 4 on 16 threads, 2026-12-29, for 64 bones: turned 18 µs, matrices in f64 17 µs, joints for soorat 10 µs, soorat's matrices 26 µs. With a load of 20, where those take 2.1 to 2.2 times as long, the pose of a movement in which all 64 bones turn takes 95 µs when it is
even and 30 µs when it is soft; joints take 18 µs there since phase 2.1. A surface of 10,000 vertices, with a load of about 4: bound to a
bone in 0.4 ms, a run over all of it 4.2 ms, a bend 2.4 ms. Its file takes katachi 0.46 s, as straight as it is, and bones add nothing that can be measured. What was measured for later phases is in
the [notes](../architecture/README.md).

## Dependencies

- stdlib — see `cyrius.cyml`
- soorat 2.1.0, its core: joints and matrices ([ADR 0006](../adr/0006-soorats-bones-and-keys.md))
- For the second bundle only: katachi 0.1.2 with hisab 3.6.0, behind the feature `rig`. From 0.3.0: sharira 2.2.0
- The probes have a manifest of their own with all four, and katachi 0.1.0 in it

## Users

None yet. cyrius-mine-cart is to be the first ([ADR 0002](../adr/0002-the-rider-first.md)).
