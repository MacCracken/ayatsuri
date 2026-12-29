# Getting started with ayatsuri

The library is empty until phase 1.1 of the [roadmap](../development/roadmap.md). What there is to run are the gate and the probes.

```sh
cyrius deps                                            # resolve the dependencies
cyrius test                                            # the suites on this machine
bash scripts/gates.sh                                  # everything, on three targets, in about a minute
bash scripts/gates.sh hygiene probes                   # some parts of it
bash scripts/probes/run.sh                             # what the plan rests on, on this machine
```

The gate runs on x86_64, aarch64 (qemu-aarch64) and Windows (wine). It needs python3 with numpy, and Khronos's [glTF validator](https://github.com/KhronosGroup/glTF-Validator/releases) on the PATH or in `$GLTF_VALIDATOR`. At home what
is missing is skipped by name; in CI it is a failure.

## Layout

- `src/` — the library. `src/main.cyr` is its only file so far
- `programs/smoke.cyr` — proves that the library compiles from end to end
- `tests/` — the suites (`*.tcyr`), fuzzers (`*.fcyr`) and benchmarks (`*.bcyr`)
- `scripts/probes/` — the [programs that answered M0's questions](../../scripts/probes/README.md). They have a manifest of their own and are no part of the library
- `dist/ayatsuri.cyr` — the library in one file, made by `cyrius distlib`

## A change

1. Write the test first. Its expected value comes from a formula, a source or a second calculation, never from a run of ayatsuri.
2. Change `src/`, then run `cyrius distlib --all`.
3. Run `bash scripts/gates.sh`.
4. Add a CHANGELOG entry, and an [ADR](../adr/template.md) when a choice deserves one.
