# ayatsuri

**ayatsuri** (操り, Japanese: working a puppet by its strings) is a [Cyrius](https://github.com/MacCracken/cyrius) library that gives a model bones, bends its surface with them, and makes, mixes and exports its movements.

> **Status: 0.9.0.** A rig with movements, bound to a [katachi](https://github.com/MacCracken/katachi) model part by part or [by its shape](docs/guides/soft-skin.md), as pictures, as a glTF file with bones, and for playing in a game. Hands [reach and feet step](docs/guides/steps.md), and movements [fade, go in step and lie over each other](docs/guides/mixing.md). A [window](docs/guides/in-a-window.md) can change all of it, take that back, and save it. Figures from [glTF files](docs/guides/figures-from-files.md) play the same way, in games of [kiran's](docs/guides/in-kiran.md) too, and [clothes lie on them](docs/guides/clothes-and-hits.md). They can have [hair](docs/guides/hair.md): a ponytail of bones, or loose strands that are combed by a few locks. What comes next is in the [roadmap](docs/development/roadmap.md).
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
tag = "0.9.0"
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
ayatsuri_bone_end(&s, hand, 0.86, 1.40, 0.0);                         # where a bone ends on which no other hangs
ayatsuri_bind_warm(&s, body);                                         # the body follows all bones, by its shape
ayatsuri_bind_like(&s, belt, body);                                   # the belt goes where the body under it goes
```

![A figure raises an arm and takes a step, with a belt and a helmet](docs/images/figure.png)

How that works, what helps an elbow that bends far, and what `check` says about a rig is in [a soft skin](docs/guides/soft-skin.md).

A figure walks by itself, and its feet stay where they are put down:

```cyrius
var pelvis = ayatsuri_body(&r, AYATSURI_FOUR_LEGS, 500.0, 1.3, &legs);         # a horse, its hips at 1.3 m
ayatsuri_gait(&g, AYATSURI_TROT, 1.3);
var trot: *AyatsuriClip = ayatsuri_clip(&r, "trot", g.seconds);
var low: f64 = ayatsuri_gait_low(&g, &legs, 4, 15.0);                          # how far it goes down for its steps
ayatsuri_key_move(trot, pelvis, 0.0, 0.0, -low, 0.0);
ayatsuri_key_move(trot, pelvis, g.seconds, 0.0, -low, 0.0);
ayatsuri_steps(trot, &g, &legs, 4);
```

![A horse from the side, eight moments each of walk, trot, canter and gallop](docs/images/horse.png)

In six gaits a foot that is down is never farther than 0.6 mm from where it was put. A hand stays on a lever the same way. See [reaching and steps](docs/guides/steps.md).

This half is for making, and has a [bundle of its own](docs/adr/0004-two-bundles.md), `dist/ayatsuri-rig.cyr`.

## In a window

A program makes a rig, and a window changes it. It keeps a list of steps for that, each a call with its numbers:

```cyrius
ayatsuri_edits(&e, &r, &s);                                           # on an empty rig, or one that a program made
ayatsuri_edit_bone_to(&e, fore, 0.28, 0.0, 0.0);                      # the elbow is put right
ayatsuri_edit_aim(&e, wave, fore, 0.5, &held, &mouse, AYATSURI_SOFT); # the mouse drags the forearm along
ayatsuri_edit_limb(&e, "hand", upper, hand, 0.0, 0.0, -1.0, 0.0, 150.0, 0);    # a handle for the arm, whose elbow points back,
ayatsuri_edit_pull(&e, "hand", wave, 1.0, 0.2, 0.3, 0.1, AYATSURI_SOFT);       # takes the whole arm along
ayatsuri_edit_back(&e);                                               # and it is as before, bit for bit
ayatsuri_edits_save(&e, "arm.cyml");                                  # or as a program, to go on with by hand
```

![An arm in five moments: the mouse drags its forearm up, and at last the hand is pulled in front of the shoulder](docs/images/window.png)

*What [window.cyr](docs/examples/models/window.cyr) does. The red ball is the mouse.*

A model's program takes what a window made with one call. See [changing a rig in a window](docs/guides/in-a-window.md).

## In a game

The other half runs there. It has a bundle of its own, `dist/ayatsuri.cyr`, without a modeler in it: which movement plays, how it goes over into the next, and where that takes the figure.

```cyrius
ayatsuri_play(&f, &r);                                                # once for every figure
ayatsuri_go(&f, walk, 0.0);                                           # it walks from now on
...
ayatsuri_ticks(&f, 1, 60);                                            # in every tick: a sixtieth of a second passes,
ayatsuri_show(&f, &p);                                                # this is the pose,
ayatsuri_led(&f, &place);                                             # and here the figure is
...
ayatsuri_go_in_step(&f, run, 0.4);                                    # it breaks into a run, with the foot that is next
ayatsuri_over(&p, &wave, arm, 1.0);                                   # and its arm waves meanwhile
```

![A person in twelve moments: walking, running, waving while running, and standing](docs/images/person.png)

A fade plays only the new movement, and goes on at first as the figure was moving. Marks tell when a foot comes down. After a million ticks the time is exact, and a million strides are a million strides. See [several movements in a game](docs/guides/mixing.md) and [stroll.cyr](docs/examples/stroll.cyr). A figure that the game loads from a glTF file goes the same way ([figures from files](docs/guides/figures-from-files.md)). For a cloth that lies on it and a ball that hits it, a figure is a capsule for each bone, measured by its surface ([clothes and hits](docs/guides/clothes-and-hits.md)).

## What it promises

- **The same bytes** for a file on x86_64, aarch64 and Windows, and the same bits for a pose in a game.
- **Right within 1 ulp** of each formula's exact value, for the numbers it gets ([note](docs/architecture/007-what-f32-joints-cost.md)). Time is a sum in 32 digits, so nothing drifts after an hour.
- **At rest nothing moves**: a rig in its rest pose gives the model back, bit for bit.
- **Files that others read**: glTF 2.0, tried with more than one reader.

The gate checks all four every time. In Blender 5.3 a movement plays as it was written when it is saved [for Blender](docs/guides/files.md#for-blender).

## Who does what

| Work | Project |
|---|---|
| Bodies: joints and their limits, muscles, reaching, steps | [sharira](https://github.com/MacCracken/sharira) |
| The shape, and what it looks like | [katachi](https://github.com/MacCracken/katachi), [hada](https://github.com/MacCracken/hada) |
| **Rigs, weights, movements as programs, mixing, bones and movements in glTF, where hair grows and how it is combed** | **ayatsuri** |
| Playing keys, matrices, drawing | [soorat](https://github.com/MacCracken/soorat) |
| Cloth, soft solids, and how hair moves | [tawami](https://github.com/MacCracken/tawami) |
| Falling limp, hits | [impetus](https://github.com/MacCracken/impetus) |
| Which movement a character makes, and when | the game, [kiran](https://github.com/MacCracken/kiran) |

## Documents

- [Plan](docs/development/plan.md): scope, design, decisions and measurements
- [Roadmap](docs/development/roadmap.md): the phases up to 1.0.0, and what each waits for
- [Decisions](docs/adr/README.md) and [notes](docs/architecture/README.md)
- [Getting started](docs/guides/getting-started.md) with the repository
- [What stays until 2.0.0](docs/adr/0036-what-is-frozen.md), with [the list of it](docs/frozen.txt), and [moving to 0.9](docs/guides/moving-to-0.9.md) for what was written before

## Build

```sh
cyrius deps --features rig
cyrius build programs/smoke.cyr build/ayatsuri-smoke
cyrius test
bash scripts/gates.sh       # everything CI runs, on three targets
```

## License

GPL-3.0-only, see [LICENSE](LICENSE).
