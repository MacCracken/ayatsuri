# Getting started with ayatsuri

How to use the library is in [bones and a pose](bones-and-a-pose.md), [movements](movements.md), [binding and bending](binding-and-bending.md), [a soft skin](soft-skin.md), [reaching and steps](steps.md), [several movements in a game](mixing.md), [figures from files](figures-from-files.md), [figures in kiran](in-kiran.md), [clothes and hits](clothes-and-hits.md), [hair](hair.md), [changing a rig in a window](in-a-window.md), [files](files.md) and [a model with commands](a-model-with-commands.md). This is for work on ayatsuri itself.

```sh
cyrius deps --features rig                             # resolve the dependencies, with katachi and sharira for the second bundle
cyrius test                                            # the suites on this machine
bash scripts/gates.sh                                  # everything, on three targets, in about two minutes
bash scripts/gates.sh sources x86_64                   # some sections of it: also checked, aarch64, windows and same
bash scripts/gates.sh hygiene suites                   # some parts
bash scripts/gates.sh screen                           # what a graphics card shows, by hand: it needs one, gcc, and mabda beside this repository
bash scripts/gates.sh clothes                          # a cape on a person who walks, by hand: it needs tawami with bodies that move, beside this repository
bash scripts/probes/run.sh                             # what the plan rests on, on this machine
blender -b --factory-startup -P scripts/blender.py -- build/gates/files/elf        # what Blender makes of the files, by hand
```

The gate runs on x86_64, aarch64 (qemu-aarch64, or as it is on such a machine) and Windows (wine). It needs python3 with numpy, and Khronos's [glTF validator](https://github.com/KhronosGroup/glTF-Validator/releases) on the PATH or in `$GLTF_VALIDATOR`. At home what
is missing is skipped by name; in CI it is a failure.

**On GitHub** each section has a machine of its own, and all of them run at the same time: `sources`, `x86_64`, `checked` for array bounds and fuzzers, `aarch64` on a real one, and `windows`. What each of them measured and wrote goes to a last job, `same`, which compares it to the last digit. A release looks first whether the version is the
tag's, and whether CI has passed the commit on main. If it has, nothing is tested a second time.

## In a project

A game, `cyrius.cyml`:

```toml
[deps]
stdlib = ["string", "fmt", "alloc", "io", "vec", "str", "syscalls", "math", "ganita", "freelist", "sakshi", "fnptr", "result", "tagged"]

[deps.soorat]
git = "https://github.com/MacCracken/soorat.git"
tag = "2.1.0"
modules = ["dist/soorat.cyr"]

[deps.ayatsuri]
git = "https://github.com/MacCracken/ayatsuri.git"
tag = "0.8.0"
modules = ["dist/ayatsuri.cyr"]
```

A model with bones takes the second bundle, which has all of the first in it, and hisab, katachi and sharira in front of it:

```toml
[deps]
stdlib = ["string", "fmt", "alloc", "io", "vec", "str", "syscalls", "math", "ganita", "freelist", "sakshi", "fnptr", "result", "tagged",
    "float_text", "args", "sort", "bayan"]

[deps.soorat]
git = "https://github.com/MacCracken/soorat.git"
tag = "2.1.0"
modules = ["dist/soorat.cyr"]

[deps.hisab]
git = "https://github.com/MacCracken/hisab.git"
tag = "3.6.0"
modules = ["dist/hisab.cyr"]

[deps.katachi]
git = "https://github.com/MacCracken/katachi.git"
tag = "0.1.2"
modules = ["dist/katachi.cyr"]

[deps.sharira]
git = "https://github.com/MacCracken/sharira.git"
tag = "2.2.0"
modules = ["dist/sharira-f64.cyr"]

[deps.ayatsuri]
git = "https://github.com/MacCracken/ayatsuri.git"
tag = "0.8.0"
modules = ["dist/ayatsuri-rig.cyr"]
```

## Layout

- `src/` — the library. `src/lib.cyr` names the modules of the first bundle in the order of `[lib]` in `cyrius.cyml`, and `src/rig.cyr` those of the second in the order of `[lib.rig]`; the gate checks that they agree
- `programs/smoke.cyr` — proves that the library compiles from end to end
- `tests/` — the suites (`*.tcyr`), fuzzers (`*.fcyr`) and benchmarks (`*.bcyr`). `tests/tell.cyr` has what they share: `told(what, x)` prints a measured number, and the gate compares those between the targets. `tests/model.cyr` has the models for the second bundle, `tests/figure.cyr` the figure for soft skin, `tests/broken.cyr` a rig with each mistake that `check` names, and `tests/files.cyr` writes those that the gate compares, validates and judges, with what each has to say beside it (`tests/written.cyr`). `tests/state.cyr` has all that a rig says as bytes, and random changes to it, and `tests/lists.cyr` writes what a window saves. `tests/loaded.cyr` makes files at random, as soorat's loader hands them out. `tests/soorat/` has the reader with soorat, a program with a manifest of its own, and so are `tests/kiran/`, a small game with kiran's released bundles and what it takes to draw it, and `tests/others/`, where the sample person wears a cape of tawami's and runs into a ball of impetus's. `tests/hair/` has a figure with a ponytail and one with loose hair, which tawami swings. `tests/guides/` has a program for each guide, into which `scripts/guides.py` puts its examples word for word
- `tests/reference/` — the second calculations, in Python, and the tables of expected values that they write. `warm.py` works out again what `tests/warmth.cyr` writes, and `steps.py` looks whether the feet of the sample horse stand still in its file, `play.py` plays the person of `tests/play.cyr` a second time, and `hair.py` combs the loose hair of `tests/hair/` once more
- `docs/examples/` — programs that use the bundle, each with the output it must print
- `scripts/probes/` — the [programs that answered M0's questions](../../scripts/probes/README.md). They have a manifest of their own and are no part of the library
- `dist/ayatsuri.cyr` — the library for games in one file, and `dist/ayatsuri-rig.cyr`, all of it and what is needed for making ([ADR 0004](../adr/0004-two-bundles.md)). `cyrius distlib --all --features rig` makes both

## A change

1. Write the test first. Its expected value comes from a formula, a source or a second calculation, never from a run of ayatsuri.
2. Change `src/`, then run `cyrius distlib --all --features rig`.
3. Run `bash scripts/gates.sh`.
4. Add a CHANGELOG entry, and an [ADR](../adr/template.md) when a choice deserves one.
