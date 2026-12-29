# A model with commands

A model with bones is a program with commands, as a [katachi](https://github.com/MacCracken/katachi) model is. It ends with

```cyrius
var r = ayatsuri_main("cart", &declare, &build);
sys_exit_group(r);
```

`declare(p)` declares its parameters and may be 0. `build(m, r, s, p)` makes the parts in the mesh `m`, [bones](bones-and-a-pose.md) and [movements](movements.md) in the rig `r`, and [binds](binding-and-bending.md) them with the skin `s`:

```cyrius
fn build(m: *KatachiMesh, r: *AyatsuriRig, s: *AyatsuriSkin, p: *KatachiParams) {
    var sleeve = katachi_cylinder(m, "sleeve", 0.05, 0.6, 12);        # first all parts,
    var arm = ayatsuri_bone(r, "arm", 0, 0.0, -0.3, 0.0);             # then the bones,
    ayatsuri_skin(s, r, m);                                           # and then the skin
    ayatsuri_bind(s, sleeve, arm);
    var wave: *AyatsuriClip = ayatsuri_clip(r, "wave", 1.0);
    ayatsuri_key_turn(wave, arm, 0.5, AYATSURI_Z, 40.0);
    return 0;
}
```

Errors needn't be looked at: the commands say what went wrong first, and where.

| Command | Writes |
|---|---|
| `build OUT.glb` | the model with its bones and movements ([files](files.md)) |
| `build OUT.glb --sampled 60` | the same for Blender, with 60 straight keys a second |
| `build OUT.glb --plain` | the model alone, as katachi writes it |
| `pose MOVEMENT SECONDS OUT.glb` | one moment of a movement, as a plain model |
| `film MOVEMENT PICTURES FOLDER` | several, evenly from its beginning to its end: `001.glb`, `002.glb` and on |
| `check` | what is wrong with the model, as katachi's own check says, and then with its bones, weights and movements ([what it looks for](soft-skin.md#is-it-right)) |
| `table OUT.cyr`, `params` | katachi's own, for the model at rest |

All take `--set NAME=VALUE` for a parameter, and all but `params` take `--images FOLDER`, as in katachi. The exit code is 0, 1 when the model or a file failed, and 2 when the command line is wrong.

To see a movement, let katachi's viewer draw the pictures:

```sh
build/cart film duck 6 film
for i in film/*.glb; do katachi-view "$i" "${i%.glb}.png" --view corner; done
```

`check` and `params` take `--json`. What `check --json` writes has two lines, each an object: katachi's, with `count` and `problems`, and the rig's, with `rig_count` and `rig_problems`. The exit code is 1 when there is a problem in either.

[arm.cyr](../examples/models/arm.cyr) is an arm in one skin that bends at elbow and wrist. [cart.cyr](../examples/models/cart.cyr) is a whole model: the mine cart of cyrius-mine-cart, whose rider ducks. With `--set pictures=5` its table has five riders, from standing to ducked, for a game without bones.
