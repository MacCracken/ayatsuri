# ayatsuri

**ayatsuri** (操り, Japanese: working a puppet by its strings) is a [Cyrius](https://github.com/MacCracken/cyrius) library that gives a model bones, bends its surface with them, and makes, mixes and exports its movements.

> **Status: nothing to use yet.** The decisions are made, the questions of M0 are answered with measurements, and the [roadmap](docs/development/roadmap.md) goes to 1.0.0. The first code comes with phase 1.1.

![Five blocky figures in a row, standing on the right and ducked on the left](docs/images/riders.png)

*Five riders from one rig of three bones, by a throwaway program, drawn by [katachi](https://github.com/MacCracken/katachi)'s viewer. The outermost two are those that cyrius-mine-cart has in its table today, to the last row. In the first
release the game gets the ones in between.*

## What it is to be

A katachi model is a program. A rig will be a few more lines in the same program, and so will its movements. A sketch, no code that exists:

```cyrius
var hips = ayatsuri_bone(r, "hips", 0, 0.0, 1.12, 0.0);
var chest = ayatsuri_bone(r, "chest", hips, 0.0, 1.60, 0.0);
ayatsuri_bind(r, rider);                          # which bone moves which vertex, and how much

var duck = ayatsuri_clip(r, "duck", 0.45);        # seconds
ayatsuri_key_move(duck, chest, 0.10, 0.0, -0.52, 0.0);
```

In a game the other half runs: which movements play, how much of each, and the matrices to draw with. It has a bundle of its own, without a modeler in it.

## What it will promise

- **The same bytes** for a file on x86_64, aarch64 and Windows, and the same bits for a pose in a game.
- **Right within 1 ulp** of each formula's exact value in a game. Time is counted and never summed up, so nothing drifts after an hour.
- **At rest nothing moves**: a rig in its rest pose gives the model back, bit for bit.
- **Files that others read**: glTF 2.0, tried with more than one reader.

The probes hold to the first of these already: they find the same on all three, and the gate runs them every time.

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
