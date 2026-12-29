# ayatsuri — Claude Code Instructions

> **Core rule**: this file is **preferences, process, and procedures** —
> durable rules that change rarely. Volatile state (current version,
> module line counts, supported backends, test counts, dep-gap status,
> consumers) lives in [`docs/development/state.md`](docs/development/state.md).
> Do not inline state here.

## Project Identity

**ayatsuri** (操り, Japanese: working a puppet by its strings) — bones for models, and movements that are programs

- **Type**: Library
- **License**: GPL-3.0-only
- **Language**: Cyrius (toolchain pinned in `cyrius.cyml [package].cyrius`)
- **Version**: `VERSION` at the project root is the source of truth — do not inline the number here
- **Standards**: [First-Party Standards](https://github.com/MacCracken/agnosticos/blob/main/docs/development/first-party/first-party-standards.md) · [First-Party Documentation](https://github.com/MacCracken/agnosticos/blob/main/docs/development/first-party/first-party-documentation.md)

## Goal

Own what lies between a shape and its movement, for AGNOS: rigs, weights, movements as programs, mixing, and bones and movements in glTF.
Bodies, reaching and steps belong to sharira, shapes to katachi, playing keys and drawing to soorat, cloth to tawami, falling limp to impetus, and which movement plays to the game.

## Current State

> Volatile state lives in [`docs/development/state.md`](docs/development/state.md) —
> current version, surface area, in-flight work, consumers, dep gaps.
> Refreshed every release.

This file (`CLAUDE.md`) is durable rules.

## Scaffolding

Project was scaffolded with `cyrius init` (greenfield) or `cyrius port` (Rust → Cyrius migration). **Do not manually create project structure** — use the tools. If a tool is missing something, fix the tool.

## Quick Start

```sh
cyrius deps                          # resolve sibling deps
cyrius build programs/smoke.cyr build/ayatsuri-smoke
cyrius test                          # run [test] files + tests/*.tcyr
bash scripts/gates.sh                # everything CI runs, on three targets
cyrius distlib --all --features rig                 # refresh dist/ after a change in src/
```

## Key Principles

- **Correctness over cleverness** — if it's wrong, the bugs own you
- Test after every change, not after the feature is "done"
- ONE change at a time — never bundle unrelated changes
- Research before implementation — check vidya / existing patterns
- Build with `cyrius build`, not raw `cat file | cycc` — the manifest auto-resolves deps and prepends includes
- Source files only need project includes — stdlib / external deps auto-resolve from `cyrius.cyml`
- **The same input gives the same bits on every target** — compute in f64, round once, and use only ganita's `_cr` functions for angles and the like ([ADR 0008](docs/adr/0008-same-bytes-and-one-ulp.md))
- **In a game every result is within 1 ulp of its formula, and time is counted, never summed**
- **Expected values come from a formula, a cited source or a second calculation**, never from a run of ayatsuri
- **One reader isn't enough** to say that a file is right ([note 002](docs/architecture/002-small-numbers-need-a-stride.md))
- **The probes stay in the gate** until a suite of the library says the same
- Pointer steps on a `*f64` or `*i64` count elements, on an untyped address bytes: say the type
- Every buffer declaration is a contract: `var buf[N]` = N **bytes**, not N entries
- `&&` / `||` short-circuit; mixed expressions require explicit parens

## Rules (Hard Constraints)

- **Do not commit or push** — the user handles all git operations
- **Never use `gh` CLI** — use `curl` to the GitHub API if needed
- Do not skip tests before claiming changes work
- Do not use `sys_system()` with unsanitized input — command injection
- Do not trust external data (file / network / args) without validation
- Do not modify `lib/` files (vendored stdlib / dep symlinks)
- Do not move the pins of cyrius or of a dependency — the user does that, for all projects together
- Do not add a solver for reaching or steps — that is sharira's ([ADR 0007](docs/adr/0007-reaching-and-steps-are-shariras.md)); what is missing is a request in the [plan](docs/development/plan.md#5-requests-to-other-projects)
- Do not hardcode toolchain versions in CI YAML — `cyrius = "X.Y.Z"` in `cyrius.cyml` is the source of truth

## Documentation

- [`docs/adr/`](docs/adr/) — Architecture Decision Records (*why X over Y?*)
- [`docs/architecture/`](docs/architecture/) — Non-obvious constraints (*what's true about the code?*)
- [`docs/guides/`](docs/guides/) — Task-oriented how-tos
- [`docs/examples/`](docs/examples/) — Runnable examples
- [`docs/development/state.md`](docs/development/state.md) — Live state snapshot
- [`docs/development/plan.md`](docs/development/plan.md) — Scope, design and measurements
- [`docs/development/roadmap.md`](docs/development/roadmap.md) — Phases through v1.0
- [`docs/sources.md`](docs/sources.md) — Where the methods come from

## Process

1. **Work phase** — features, roadmap items, bug fixes
2. **Build check** — `cyrius build`
3. **Test + benchmark additions** for new code
4. **Internal review** — performance, memory, correctness, edge cases
5. **Documentation** — update CHANGELOG, `docs/development/state.md`, any ADR the change earned
6. **Version sync** — `VERSION`, `cyrius.cyml`, CHANGELOG header

