# ayatsuri — Current State

> Refreshed every release. CLAUDE.md is preferences/process/procedures
> (durable); this file is **state** (volatile).

**Last updated**: 2026-12-29

## Version

`VERSION` says **0.1.0**, which is not released. It comes after M2 ([roadmap](roadmap.md)).

## Where it stands

- **M0 is done**: the repository, the decisions, the gate, and the probes' answers ([plan](plan.md#probes-for-m0)).
- **Phase 1.1 is done**: bones, poses, and soorat's joints from them ([guide](../guides/bones-and-a-pose.md)).
- **Phase 2.1 is done**: movements of keys, with easings, and a pose from them at any time ([guide](../guides/movements.md)). Its two commands, `pose` and `film`, need the bent model of phase 1.3 and are phase 2.1b.
- **Nothing more of 0.1.0 can be done without katachi.** What doesn't wait is 0.4.0, mixing. Its first phases need only what is there.
- **Held up from outside**: phase 1.2 and all that needs a mesh, until katachi can be read from outside (its phase 4.1). Phase 1.3 also needs a call that moves one vertex, which katachi's roadmap doesn't name yet.
- **Decided on 2026-12-28**: katachi's writer carries the numbers of bones and weights ([ADR 0010](../adr/0010-katachi-carries-the-numbers.md)). It is in katachi 0.1.1, released the same day. The pin here is still 0.1.0.
- **Open, for the maintainer**: does kiran's `AnimNode::once`, which plays for ever, go into its port plan as a conflict ([R7](plan.md#5-requests-to-other-projects))?

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Tests

- **Of the library**: seven suites with 171 checks, on x86_64, aarch64 (qemu) and Windows (wine), and with checked array bounds. What they measure, 15 numbers, is the same on all of them to the last digit
- a second calculation in 60 digits for poses and for movements, `tests/reference/`, whose tables of expected values the gate checks
- two fuzzers under poisoned memory: 4,000 random rigs, posed with numbers that sometimes are none, and drawn by soorat; and 600 random movements
- two examples with the output they must print
- **Of what the plan rests on**: four probes, on x86_64, aarch64 (qemu) and Windows (wine), with the same findings and the same 11 files on all three; three second calculations in Python; Khronos's validator and soorat on the files with bones.
- `bash scripts/gates.sh` runs all of it in about a minute. In CI a missing target or tool is a failure, not a skipped part. **CI has not run yet.**

## Speed

`cyrius bench tests` on one core of a Ryzen 7 5800H with a load of about 4 on 16 threads, 2026-12-29, for 64 bones: turned 18 µs, matrices in f64 17 µs, joints for soorat 10 µs, soorat's matrices 26 µs. With a load of 20, where those take 2.1 to 2.2 times as long, the pose of a movement in which all 64 bones turn takes 95 µs when it is
even and 30 µs when it is soft; joints take 18 µs there since phase 2.1. What was measured for later phases is in
the [notes](../architecture/README.md).

## Dependencies

- stdlib — see `cyrius.cyml`
- soorat 2.1.0, its core: joints and matrices ([ADR 0006](../adr/0006-soorats-bones-and-keys.md))
- From 1.2, for the second bundle: katachi 0.1.0 with hisab 3.6.0. From 0.3.0: sharira 2.2.0
- The probes have a manifest of their own with all four

## Users

None yet. cyrius-mine-cart is to be the first ([ADR 0002](../adr/0002-the-rider-first.md)).
