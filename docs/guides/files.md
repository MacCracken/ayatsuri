# A file with bones and movements

A [bound](binding-and-bending.md) model becomes a glTF 2.0 file, in which any viewer or engine that knows glTF plays its [movements](movements.md).

```cyrius
if (ayatsuri_save(&s, "rider.glb") != AYATSURI_ERR_NONE) {            # s: the skin, with its mesh and its rig
    println(ayatsuri_error_text(ayatsuri_skin_error(&s)));
}
```

`ayatsuri_glb(&s, &out)` writes the same into a `KatachiBuf`. Both are in `dist/ayatsuri-rig.cyr`.

The file has

- the mesh as [katachi](https://github.com/MacCracken/katachi) writes it, **at rest**, also when it is bent at the moment, with the bones and weights of each vertex;
- a node for every bone, with its name, and one skin that all parts share;
- every movement of the rig, by its name, with the very numbers that a preview plays;
- [combed hair](hair.md), if there is any, as a chunk of its own.

The same model gives the same bytes on x86_64, aarch64 and Windows.

## For Blender

Blender doesn't play all that glTF can say: it drops how a soft key is reached and left. For Blender, and for other programs that only know straight ways from key to key, save it like this:

```cyrius
ayatsuri_save_sampled(&s, "rider-blender.glb", 60);                   # 60 keys a second, besides its own
```

![A blocky figure that ducks, seven moments in each of two rows](../images/blender.png)

*The same movement in Blender 5.3. Above from `ayatsuri_save`: it goes down too slowly and comes up too early. Below from `ayatsuri_save_sampled`, as it was written ([note 009](../architecture/009-what-blender-leaves-out.md)).*

For games `ayatsuri_save` is the right one: a smaller file, and exact at every moment in any program that follows the specification.

## What it asks for

**Every vertex has to follow a bone.** glTF wants the weights of each vertex to sum to 1, so one that follows none can't be written. It is refused with `AYATSURI_ERR_LOOSE`, and `ayatsuri_skin_error_part` and `ayatsuri_skin_error_vertex` say
which it is. What never moves gets a bone that stays where it is:

```cyrius
var ground = ayatsuri_bone(&r, "ground", 0, 0.0, 0.0, 0.0);
ayatsuri_bind(&s, crate, ground);
```

On an error no file is written, and one that was there stays as it was. After `AYATSURI_ERR_MESH` it is katachi that couldn't write the mesh, and `katachi_error` has the reason.

## Good to know

- When several bones hang on none, the file gets one more node above them, called "rig". A skin needs a common root. It is no bone and never moves.
- A movement in which nothing moves, such as a wait of two seconds, is written as a first bone that stays where it is. glTF has no other way to keep its name and its length.
- A model without a rig is katachi's alone: `katachi_save`.
- glTF has no words for hair, so it lies behind the rest in a chunk of type `HAIR` ([ADR 0034](../adr/0034-hair-is-a-chunk-of-its-own.md)). Other programs pass over it, and Khronos's validator mentions it in a warning, `GLB_UNKNOWN_CHUNK_TYPE`. What is in it is told word by word at the head of `src/tress.cyr`.
- A file with bones takes as long to write as one without: 0.46 s for a straight tube of 10,000 vertices, either way.

[sleeve.cyr](../examples/sleeve.cyr) ends with such a file: an arm that waves.
