# Figures from files

A game loads a figure with its bones and movements from a glTF file, with [soorat](https://github.com/MacCracken/soorat). One call makes a rig of that, and then everything in [several movements in a game](mixing.md) goes for it as well. It is in the first bundle, `dist/ayatsuri.cyr`.

```cyrius
var model: SrGltfModel;
sr_load_gltf_model(bytes, len, al, &model);                           # soorat reads the file

var r: AyatsuriRig;                                                   # in the place of ayatsuri_init
ayatsuri_from_soorat(&r, model.skeletons, load64(model.above), model.clips, model.clip_count);
if (ayatsuri_error(&r) != AYATSURI_ERR_NONE) { return 1; }

var walk: *AyatsuriClip = ayatsuri_clip_find(&r, "walk");
ayatsuri_play(&f, &r);
ayatsuri_go(&f, walk, 0.0);
```

- **The file has to stay loaded as long as the rig.** Its bones are copied, its keys aren't.
- The movements of a file move its first skeleton, so that is the one to take. `above` is where the figure stands as a whole when it hangs on something that is no bone. Give 0 when nothing like that is known.
- A rig has 128 bones at most, as many as soorat draws. A file with more is refused, and so is a broken one: `ayatsuri_error_name` and `ayatsuri_error_clip` say which bone or which movement it is about.
- With one movement alone a figure plays as soorat plays it, to the last bit.

**To draw it** give soorat its joints:

```cyrius
ayatsuri_show(&f, &p);
ayatsuri_joints(&p, &joints);                                         # in the file's order, as its surface wants them
s.joints = &joints;
s.joint_count = ayatsuri_bones(&r);
SrSkeleton_compute_joint_matrices_above(&s, load64(model.above), &matrices);   # since soorat 2.1.2
```

## What a file doesn't say

glTF has no place for marks and for where a movement leads, so the game says it, once after loading:

```cyrius
ayatsuri_mark(walk, "left foot", 0.0);                                # the second in which that foot comes down
ayatsuri_mark(walk, "right foot", 0.52);
ayatsuri_lead(walk, 0.0, 0.0, 1.4, 0.0);                              # one cycle is 1.4 m ahead
```

**The names of bones** are in the file with its nodes, which soorat hands over since 2.4.3. One call gives them to the rig:

```cyrius
ayatsuri_bone_names(&r, model.nodes, model.node_count, load64(model.joint_nodes));
var head = ayatsuri_bone_find(&r, "head");
```

The names are copied. Without this call a bone is called after its place in the list `joints` of the file's skin: "joint 7". That list begins at 0, while the numbers of bones here begin at 1. So do these bones, whatever their file says:

| The file has for joint 7 | The bone is called |
|---|---|
| no name, or one that is no text | "joint 7" |
| a name that an earlier joint has | "joint 7" |
| no name, and calls another bone "joint 7" itself | "joint 7 (2)" |

When a node isn't there or memory is refused, the call gives an error code, all names stay as they were, and the rig goes on as before. `ayatsuri_bone_rename` gives a single bone another name.

**The names of movements** are those of the file. When two have the same, `ayatsuri_clip_find` finds the first. Movement `i` of the file, from 0, is `ayatsuri_clip_at(&r, i + 1)`.

## A movement of the game's own

A rig from a file takes new movements like any other ([movements](movements.md)). A key says what comes to rest: a nod that turns the head by 20 degrees, in the directions of what the head hangs on.

```cyrius
var nod: *AyatsuriClip = ayatsuri_clip(&r, "nod", 0.6);
ayatsuri_key_turn(nod, ayatsuri_bone_find(&r, "head"), 0.3, AYATSURI_X, 20.0);
```

Modelers turn bones along their limbs, so what is X for a head is a matter of its file. Look at the result.

## What doesn't work

The second bundle makes models, and needs bones that have the directions of the model. It refuses a rig from a file with `AYATSURI_ERR_LOADED`: nothing is bound to it, no limb of it reaches, and no window changes it. Its movements can't get other keys ([ADR 0029](../adr/0029-a-rig-from-a-file-keeps-its-numbers.md)).
