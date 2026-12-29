# Binding and bending

A surface follows the bones of its [rig](bones-and-a-pose.md) once it is bound to them. Here a part is bound to one bone, or along a line from one to the next. A figure in one closed skin can find its weights [by itself](soft-skin.md). This is work for making a model, so it is in the second bundle, `dist/ayatsuri-rig.cyr`, which has all of the first in it as well. A program lists
hisab 3.6.0, katachi 0.1.2 and soorat 2.1.0 beside it, and doesn't take `dist/ayatsuri.cyr`.

## Which bones it follows

A skin says for each vertex of a finished [katachi](https://github.com/MacCracken/katachi) mesh which bones it follows, and how much of each.

```cyrius
var s: AyatsuriSkin;
ayatsuri_skin(&s, &r, &m);                                            # the rig and the mesh are finished; the mesh is at rest
ayatsuri_bind(&s, helmet, head);                                      # a part that doesn't bend follows one bone
ayatsuri_bind(&s, sleeve, upper);                                     # one that does begins with its first bone,
ayatsuri_bind_run(&s, sleeve, upper, fore, &before, &behind);         # and goes over to the next around the elbow
```

| Call | Does |
|---|---|
| `ayatsuri_bind(s, part, bone)` | all vertices of the part follow this bone and no other |
| `ayatsuri_bind_run(s, part, a, b, begin, end)` | what they follow of bone `a` is handed on to bone `b` along the line from `begin` to `end`: nothing before it, all of it beyond, and evenly more between |
| `ayatsuri_bind_vertex(s, part, vertex, n, bones, shares)` | one vertex follows these bones, each by its share: 1 and 1 are a half each |

`AYATSURI_ALL` stands for every part.

**A chain is bound from its first bone to its last**, one run after the other: upper arm to forearm around the elbow, then forearm to hand around the wrist. A run takes only from its own bone, so the second one leaves the upper arm alone
([ADR 0013](../adr/0013-a-run-hands-on-what-a-bone-has.md)). A longer line makes a softer bend, a short one a crease.

A vertex follows four bones at most, as in glTF. A run that would give one a fifth is refused with `AYATSURI_ERR_FOUR`. The weights of a vertex sum to 1, and the largest comes first.

The first error stays in the skin, as in a rig, and nothing is bound after it. `ayatsuri_skin_error`, `ayatsuri_skin_error_part` and `ayatsuri_skin_error_vertex` tell what it was and where.

## What was forgotten

A vertex that nobody bound stays behind when the figure moves.

```cyrius
if (ayatsuri_loose(&s, AYATSURI_ALL) > 0) {
    var part, vertex = ayatsuri_loose_next(&s, 1, -1);                # the first of them; go on with (&s, part, vertex)
    println(katachi_part_name(&m, part));
}
```

`ayatsuri_follows(s, part, vertex, bones, weights)` tells what a vertex follows.

## The model in a pose

```cyrius
ayatsuri_turn(&p, fore, AYATSURI_Z, 90.0);
ayatsuri_bend(&s, AYATSURI_ALL, &p);                                  # now the mesh is the figure in this pose
katachi_glb(&m, &out, 0);
ayatsuri_unbend(&s, AYATSURI_ALL);                                    # and back, bit for bit
```

`ayatsuri_bend` moves the vertices of the mesh and changes nothing else about it, so katachi writes, checks and draws it like any other. Each bend begins at rest, and never at the pose before it: six pictures of a movement are six calls.
In a pose at rest the mesh is what it was, to the last bit ([ADR 0014](../adr/0014-a-skin-bends-its-own-mesh.md)).

Two things to know:

- **A bend costs volume.** Where the surface goes from one bone to the next it gets thinner. A tube that bends by 90° over 30 cm of its metre loses 5.3 % of its volume. What helps an elbow is in [a soft skin](soft-skin.md#an-elbow-that-bends-far).
- **Not every pose can be written.** When a pose folds a face with many corners over itself, such as the lid of a cylinder, katachi refuses it, and the mesh keeps that error ([note 008](../architecture/008-a-folded-face-cant-be-written.md)). Bind a
  lid to one bone, and it can't happen.

[sleeve.cyr](../examples/sleeve.cyr) is a whole program. A surface of 10,000 vertices is bound in 0.4 ms, a run over all of it takes 4 ms, and a bend 2.4 ms.
