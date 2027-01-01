# A soft skin

A figure in one closed skin follows its [bones](bones-and-a-pose.md) by its shape. Nobody has to set a weight by hand. This is for making a model, so it is in the second bundle, as is [binding part by part](binding-and-bending.md).

![A figure raises an arm and takes a step, with a belt and a helmet](../images/figure.png)

```cyrius
var s: AyatsuriSkin;
ayatsuri_skin(&s, &r, &m);                       # the rig and the mesh are finished; the mesh is at rest
ayatsuri_bone_end(&s, hand, 0.86, 1.40, 0.0);    # where the bones end on which no other hangs
ayatsuri_bone_end(&s, head, 0.0, 1.70, 0.0);
ayatsuri_bind_warm(&s, body);                    # the body follows them all,
ayatsuri_bind_like(&s, belt, body);              # the belt goes where the body under it goes,
ayatsuri_bind(&s, helmet, head);                 # and the helmet, which is hard, goes with the head alone
```

| Call | Does |
|---|---|
| `ayatsuri_bone_end(s, bone, x, y, z)` | says where a bone ends. One on which others hang goes to each of them and needs no end. One at the end of a limb does, or the binding stops with `AYATSURI_ERR_END`, and `ayatsuri_skin_error_bone` tells which |
| `ayatsuri_bone_cold(s, bone)` | says that a bone gets nothing of the skin, such as one on the ground that carries the others |
| `ayatsuri_bind_warm(s, part)` | the part follows all bones by its shape |
| `ayatsuri_bind_like(s, part, body)` | the part follows what the surface of `body` follows where it is nearest |

## How it finds the weights

Every bone in turn is hot, and the others are cold. How warm the skin gets at a place is how much it follows that bone there. The warmth goes along the skin, and from a bone only to what can be seen from it inside ([note 005](../architecture/005-weights-are-solved-at-once.md)). So an arm that hangs down beside the hips doesn't take them along.

- **The bones lie inside the skin**, about in its middle. That is what decides how good the weights are.
- **The skin has room to bend**: around a joint it has several rings of vertices, half of the limb's radius apart or less.
- **A vertex follows four bones at most.** In the trunk of a figure more would have a weight. They fade out before others take their place, so nothing tears ([ADR 0017](../adr/0017-less-the-fifth-and-the-rest-by-squares.md)).
- **It takes** a quarter to half a second for 10,000 vertices and 15 bones, and 0.2 s for a belt of 4,000 vertices on them.

A run (`ayatsuri_bind_run`) or single vertices can be changed afterwards. What was bound like the body has to be bound again when the body is.

## What isn't one piece

- **Something soft on the body**, such as a belt, is a part of its own and is bound like the body. It keeps its distance: in five poses that of a belt 5.4 mm away changed by 2.0 mm at most, and it was never nearer than 4.7 mm. Bound by its own shape it was 7 mm inside the thigh ([ADR 0018](../adr/0018-what-lies-on-a-body-is-bound-like-it.md)).
- **Something hard** follows one bone. The helmet keeps its shape, and the head moves in it by up to 14 mm, as it follows the arms a little.
- **A piece that sees no bone** stops the binding with `AYATSURI_ERR_COLD`, for example a button in the same part as the body. `ayatsuri_skin_error_part` and `ayatsuri_skin_error_vertex` tell which piece. Make it a part of its own.
- **Holes** in the skin do no harm.

## An elbow that bends far

A joint of two bones gets thinner the farther it bends, and its inside folds at a little more than 90°. A third bone helps: it lies in the joint, is about as long as the limb is thick, and takes half of the turn.

![An arm bent by 110 degrees at elbow and wrist, on the left without help and on the right with it](../images/arm.png)

```cyrius
var upper = ayatsuri_bone(&r, "upper arm", 0, 0.0, 0.0, 0.0);
var elbow = ayatsuri_bone(&r, "elbow", upper, 0.24, 0.0, 0.0);     # one radius before the joint, which is at 0.28,
var fore = ayatsuri_bone(&r, "forearm", elbow, 0.32, 0.0, 0.0);    # to one radius behind it
...
ayatsuri_key_turn(c, elbow, 1.0, AYATSURI_Z, 60.0);                # 120 degrees, half and half
ayatsuri_key_turn(c, fore, 1.0, AYATSURI_Z, 60.0);
```

How much volume a round tube loses in its joint, as the length of tube that has as much, in radii (`tests/elbow.tcyr`):

| Bent by | Two bones | With a half-turned bone as long as the tube is thick |
|---|---|---|
| 60° | 0.38 | |
| 90° | 0.75 | 0.40 |
| 120° | 1.13, and folded | **0.70** |
| 140° | folded | 0.94 |

An elbow with a radius of 4 cm that bends by 120° so loses as much as 4.5 cm of the arm have, and with help 2.8 cm. For two bones there is a formula: ¾ · radius · (1 − cos of the angle). The third bone has to be at least three quarters of a radius long for 120°, and beyond two radii it helps no more.

[arm.cyr](../examples/models/arm.cyr) is a whole model with such an elbow and such a wrist. Both bend by 120°, and `check` finds nothing.

## Is it right?

```sh
build/arm check
build/arm check --set help=0
```

`check` says what [katachi](https://github.com/MacCracken/katachi) finds, and then what is wrong with the rig: in every movement, at each key and halfway between them.

```text
thin_joint at bone 'forearm' in part 'arm', 1.5 s into 'bend', at (0.284, 0.000, -0.041): the joint keeps less than a third of its volume (vertices: 64, what is left: 0.26)
```

| Name | What it means | What helps |
|---|---|---|
| `loose_vertex` | a vertex follows no bone | bind its part |
| `too_many_bones` | a vertex lost more than a quarter of its weight, as it may follow only four bones | longer bones there: at least three quarters of the limb's radius |
| `thin_joint` | the joint keeps less than a third of its volume, as at 110° between two bones | a half-turned bone |
| `bent_too_far` | faces on the inside of the joint turn inside out | a half-turned bone, or a longer way from one bone to the other |
| `refused` | the rig or the skin has an error | the text says which |

The place is that of the worst vertex at rest. In a program it is `ayatsuri_check(s, report)`. `ayatsuri_check_pose(s, p, report)` adds a pose that no movement has, such as one that a game may make ([ADR 0019](../adr/0019-what-is-wrong-with-a-rig.md)).

A joint that folds has another sign: `pose` can't write the model, because katachi refuses a face that crosses itself.
