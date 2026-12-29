# ayatsuri

**ayatsuri** (操り, Japanese: working a puppet by its strings) is a [Cyrius](https://github.com/MacCracken/cyrius) library that gives a model bones, bends its surface with them, and makes, mixes and exports its movements.

> **Status: 0.2.0.** A rig with movements, bound to a [katachi](https://github.com/MacCracken/katachi) model part by part or [by its shape](docs/guides/soft-skin.md), as pictures, as a glTF file with bones, and for playing in a game. Reaching, steps and mixing are to come ([roadmap](docs/development/roadmap.md)).
> Until 1.0.0 names may change.

![Five blocky figures in a row, standing on the right and ducked on the left](docs/images/riders.png)

*Five moments of one movement: a rider who ducks, drawn by katachi's viewer. The outermost two are the riders that cyrius-mine-cart had in its table before, to the last row. The [model](docs/examples/models/cart.cyr) also makes the ones in between.*

## Getting it

A game that plays movements takes the first bundle and soorat's core. In `cyrius.cyml`, then `cyrius deps`:

```toml
[deps.soorat]
git = "https://github.com/MacCracken/soorat.git"
tag = "2.1.0"
modules = ["dist/soorat.cyr"]

[deps.ayatsuri]
git = "https://github.com/MacCracken/ayatsuri.git"
tag = "0.2.0"
modules = ["dist/ayatsuri.cyr"]
```

A program that makes models takes `dist/ayatsuri-rig.cyr` in place of `dist/ayatsuri.cyr`, and in front of it hisab 3.6.0 (`dist/hisab.cyr`), katachi 0.1.2 (`dist/katachi.cyr`) and sharira 2.2.0 (`dist/sharira-f64.cyr`). [Getting started](docs/guides/getting-started.md#in-a-project) has both manifests whole.

## An arm

```cyrius
var r: AyatsuriRig;
ayatsuri_init(&r);
var upper = ayatsuri_bone(&r, "upper arm", 0, 0.2, 1.4, 0.0);         # the places are the model's, in metres
var fore = ayatsuri_bone(&r, "forearm", upper, 0.5, 1.4, 0.0);
var hand = ayatsuri_bone(&r, "hand", fore, 0.75, 1.4, 0.0);

var p: AyatsuriPose;
ayatsuri_pose(&p, &r);
ayatsuri_turn(&p, upper, AYATSURI_Z, 30.0);
ayatsuri_turn(&p, fore, AYATSURI_Z, 60.0);
ayatsuri_follow(&p, hand, 0.93, 1.4, 0.0, &tip);                      # where the tip of the hand goes
```

A movement is a name, a length and some keys. This one goes down and comes up again:

```cyrius
var duck: *AyatsuriClip = ayatsuri_clip(&r, "duck", 0.45);            # seconds
ayatsuri_ease(duck, AYATSURI_SOFT);
ayatsuri_key_move(duck, chest, 0.15, 0.0, -0.5, 0.0);
ayatsuri_at(duck, 0.1, &p);                                           # the pose after a tenth of a second
```

The [whole program](docs/examples/arm.cyr) of the arm also has [soorat](https://github.com/MacCracken/soorat) make the matrices for drawing.

## Its surface

A [katachi](https://github.com/MacCracken/katachi) model is a program, and so is what binds it to its bones:

```cyrius
ayatsuri_skin(&s, &r, &m);                                            # a rig and a mesh
ayatsuri_bind(&s, sleeve, upper);                                     # the sleeve follows the upper arm,
ayatsuri_bind_run(&s, sleeve, upper, fore, &before, &behind);         # and beyond the elbow the forearm
ayatsuri_bend(&s, AYATSURI_ALL, &p);                                  # the mesh in this pose, for katachi to write or draw
ayatsuri_save(&s, "arm.glb");                                         # the model with its bones and all its movements
```

A figure in one closed skin finds its weights by itself, and what lies on it goes with it:

```cyrius
ayatsuri_end(&s, hand, 0.86, 1.40, 0.0);                              # where a bone ends on which no other hangs
ayatsuri_bind_warm(&s, body);                                         # the body follows all bones, by its shape
ayatsuri_bind_like(&s, belt, body);                                   # the belt goes where the body under it goes
```

![A figure raises an arm and takes a step, with a belt and a helmet](docs/images/figure.png)

How that works, what helps an elbow that bends far, and what `check` says about a rig is in [a soft skin](docs/guides/soft-skin.md).

This half is for making, and has a [bundle of its own](docs/adr/0004-two-bundles.md), `dist/ayatsuri-rig.cyr`.

## What it is to be

In a game the other half runs: which movements play, how much of each,
and the matrices to draw with. It has a bundle of its own, without a modeler in it.

## What it promises

- **The same bytes** for a file on x86_64, aarch64 and Windows, and the same bits for a pose in a game.
- **Right within 1 ulp** of each formula's exact value, for the numbers it gets ([note](docs/architecture/007-what-f32-joints-cost.md)). Time will be counted and never summed up, so nothing drifts after an hour.
- **At rest nothing moves**: a rig in its rest pose gives the model back, bit for bit.
- **Files that others read**: glTF 2.0, tried with more than one reader.

The gate checks all four every time. In Blender 5.3 a movement plays as it was written when it is saved [for Blender](docs/guides/files.md#for-blender).

## Who does what

| Work | Project |
|---|---|
| Bodies: joints and their limits, muscles, reaching, steps | [sharira](https://github.com/MacCracken/sharira) |
| The shape, and what it looks like | [katachi](https://github.com/MacCracken/katachi), [hada](https://github.com/MacCracken/hada) |
| **Rigs, weights, movements as programs, mixing, bones and movements in glTF** | **ayatsuri** |
| Playing keys, matrices, drawing | [soorat](https://github.com/MacCracken/soorat) |
| Cloth and soft solids | [tawami](https://github.com/MacCracken/tawami) |
| Falling limp, hits | [impetus](https://github.com/MacCracken/impetus) |
| Which movement a character makes, and when | the game, [kiran](https://github.com/MacCracken/kiran) |

## Documents

- [Plan](docs/development/plan.md): scope, design, decisions and measurements
- [Roadmap](docs/development/roadmap.md): the phases up to 1.0.0, and what each waits for
- [Decisions](docs/adr/README.md) and [notes](docs/architecture/README.md)
- [Getting started](docs/guides/getting-started.md) with the repository

## Build

```sh
cyrius deps --features rig
cyrius build programs/smoke.cyr build/ayatsuri-smoke
cyrius test
bash scripts/gates.sh       # everything CI runs, on three targets
```

## License

GPL-3.0-only, see [LICENSE](LICENSE).
