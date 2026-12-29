# ayatsuri — Current State

> Refreshed every release. CLAUDE.md is preferences/process/procedures
> (durable); this file is **state** (volatile).

**Last updated**: 2026-12-28

## Version

`VERSION` says **0.1.0**, which is not released. It comes after M2 ([roadmap](roadmap.md)).

## Where it stands

- **M0 is done**: the repository, the decisions, the gate, and the probes' answers ([plan](plan.md#probes-for-m0)).
- **The library is empty.** Next is phase 1.1, bones and a pose, which waits for nothing but **the maintainer's word**.
- **Held up from outside**: phase 1.2 and all that needs a mesh, until katachi can be read from outside (its phase 4.1). Phase 1.3 also needs a call that moves one vertex, which katachi's roadmap doesn't name yet.
- **Decided on 2026-12-28**: katachi's writer carries the numbers of bones and weights ([ADR 0010](../adr/0010-katachi-carries-the-numbers.md)). It is in katachi 0.1.1, released the same day. The pin here is still 0.1.0.
- **Open, for the maintainer**: does kiran's `AnimNode::once`, which plays for ever, go into its port plan as a conflict ([R7](plan.md#5-requests-to-other-projects))?

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Tests

- **Of the library: none yet.** One suite, one fuzzer and one benchmark from the scaffold hold the places.
- **Of what the plan rests on**: four probes, on x86_64, aarch64 (qemu) and Windows (wine), with the same findings and the same 11 files on all three; three second calculations in Python; Khronos's validator and soorat on the files with bones.
- `bash scripts/gates.sh` runs all of it in about a minute. In CI a missing target or tool is a failure, not a skipped part. **CI has not run yet.**

## Speed

Nothing of the library. What was measured for it is in the [notes](../architecture/README.md).

## Dependencies

- stdlib — see `cyrius.cyml`
- From 1.1: soorat 2.1.0, its core. From 1.2, for the second bundle: katachi 0.1.0 with hisab 3.6.0. From 0.3.0: sharira 2.2.0
- The probes have a manifest of their own with all four

## Users

None yet. cyrius-mine-cart is to be the first ([ADR 0002](../adr/0002-the-rider-first.md)).
