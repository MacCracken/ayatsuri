# ayatsuri

**ayatsuri** (操り, Japanese: working a puppet by its strings) is a [Cyrius](https://github.com/MacCracken/cyrius) library that gives a model bones, bends its surface with them, and makes, mixes and exports its movements.

> **Status: on the way to 0.1.0.** Bones and poses work ([guide](docs/guides/bones-and-a-pose.md)), and so do movements ([guide](docs/guides/movements.md)), and a surface that follows the bones ([guide](docs/guides/binding-and-bending.md)). All of it goes into a glTF file ([guide](docs/guides/files.md)). Pictures of a movement and the first game come next ([roadmap](docs/development/roadmap.md)). Nothing is released, and names may change.

![Five blocky figures in a row, standing on the right and ducked on the left](docs/images/riders.png)

*Five riders from one rig of three bones, by a throwaway program, drawn by [katachi](https://github.com/MacCracken/katachi)'s viewer. The outermost two are those that cyrius-mine-cart has in its table today, to the last row. In the first
release the game gets the ones in between.*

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
cyrius deps
cyrius build programs/smoke.cyr build/ayatsuri-smoke
cyrius test
bash scripts/gates.sh       # everything CI runs, on three targets
```

## License

GPL-3.0-only, see [LICENSE](LICENSE).
