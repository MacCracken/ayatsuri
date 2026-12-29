# Bones and a pose

A rig is a few lines in a program: bones with names, each hanging on another, at the places where they begin.

```cyrius
var r: AyatsuriRig;
ayatsuri_init(&r);
var upper = ayatsuri_bone(&r, "upper arm", 0, 0.2, 1.4, 0.0);         # 0: it hangs on none
var fore = ayatsuri_bone(&r, "forearm", upper, 0.5, 1.4, 0.0);
var hand = ayatsuri_bone(&r, "hand", fore, 0.75, 1.4, 0.0);
```

Places are the model's own, in metres, with y up. They are not counted from the parent. A bone begins at its joint: the forearm at the elbow. Where it ends is up to what hangs on it.

The first error stays in the rig, and nothing is added after it. So one look at the end is enough:

```cyrius
if (ayatsuri_error(&r) != AYATSURI_ERR_NONE) {
    println(ayatsuri_error_text(ayatsuri_error(&r)));
    println(ayatsuri_error_name(&r));                                 # the bone that it is about
}
```

## Posing

```cyrius
var p: AyatsuriPose;
ayatsuri_pose(&p, &r);                                                # at rest. The rig is finished by now
ayatsuri_turn(&p, upper, AYATSURI_Z, 30.0);                           # degrees, about the joint
ayatsuri_turn(&p, fore, AYATSURI_Z, 60.0);
```

| Call | Does |
|---|---|
| `ayatsuri_turn(p, bone, axis, degrees)` | turns it about `AYATSURI_X`, `_Y` or `_Z`, counter-clockwise for someone the axis points at |
| `ayatsuri_turn_about(p, bone, x, y, z, degrees)` | the same about any axis, of any length |
| `ayatsuri_move(p, bone, x, y, z)` | moves it, in metres |
| `ayatsuri_size(p, bone, x, y, z)` | makes it so many times as large |
| `ayatsuri_rest(p)` | puts all of them back, and forgets the error |

Each call adds to what is there. The directions are those of the parent, and what hangs on a bone goes along: with the upper arm raised by 30° and the forearm by 60°, the forearm stands upright. A bone is first sized, then turned,
then moved, in whatever order the calls come. Right angles are exact.

A call that is refused returns its error and leaves the pose as it was. The pose goes on, unlike the rig, so that one bad number doesn't freeze a figure in a game. `ayatsuri_pose_error` has the first error since it was at rest.

## What comes of it

| Call | Gives |
|---|---|
| `ayatsuri_where(p, bone, out)` | where the bone begins now |
| `ayatsuri_follow(p, bone, x, y, z, out)` | where a point of the model goes when it follows the bone: the tip of a finger |
| `ayatsuri_matrix(p, bone, out)` | the same for every point, as 3 rows of 4 numbers |
| `ayatsuri_matrices(p, out)` | those of all bones |
| `ayatsuri_joints(p, out)` | the pose as soorat's joints, for drawing |

At rest all of them change nothing, to the last bit ([ADR 0011](../adr/0011-rest-is-exact.md)). [arm.cyr](../examples/arm.cyr) is the whole program, with soorat's matrices at the end.

For a game: a pose takes memory once, when it is made. Turning, moving and asking take none. 64 bones are turned in 18 µs, and become matrices in f64 in 17 µs, or soorat's joints in 10 µs and its matrices in 26 µs.
