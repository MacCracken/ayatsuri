# ayatsuri — Current State

> Refreshed every release. CLAUDE.md is preferences/process/procedures
> (durable); this file is **state** (volatile).

## Version

**0.1.0** — scaffolded 2026-12-29 via `cyrius init`. No releases yet.

## Toolchain

- **Cyrius pin**: `6.7.24` (in `cyrius.cyml [package].cyrius`)

## Source

Initial scaffold only.

## Tests

- `tests/ayatsuri.tcyr` — primary suite (smoke + math; passes on `cyrius test`)
- `tests/ayatsuri.bcyr` — benchmark stub (no-op)
- `tests/ayatsuri.fcyr` — fuzz stub

## Dependencies

Direct (declared in `cyrius.cyml`):

- stdlib — string, fmt, alloc, io, vec, str, syscalls
- test stdlib (`[test] stdlib`, test / bench / fuzz builds only) — assert, bench

## Consumers

_None yet._

## Next

See [`roadmap.md`](roadmap.md).
