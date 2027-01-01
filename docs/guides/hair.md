# Hair

Hair on a figure needs two things from its bones: where it grows, in every tick, and a way to be moved by whoever knows how hair falls. That one is [tawami](https://github.com/MacCracken/tawami). There are two kinds:

| | A ponytail, a braid, a fringe | Loose hair |
|---|---|---|
| is | a row of bones with a skin on it | hundreds of strands |
| is drawn | as any figure is, by any player | as hair (soorat's `SrHair`) |
| in a `.glb` | yes, also with its swinging as a movement | as a chunk of its own, which only ayatsuri reads: glTF has no words for it |
| takes | `ayatsuri_along` | `ayatsuri_hair`, `ayatsuri_lock`, and `ayatsuri_hair_read` in a game |

The first is the one for games that want no new drawing, and for figures that are far away.

## A ponytail

![A figure from behind in twenty moments: its ponytail swings around its neck as it turns its head, and lies on its back as it walks](../images/ponytail.png)

*Above it looks around, below it walks off and looks back. Ten moments each, painted from the file.*

Model it as a part that stands off the head a little, give it bones, and bind it from one to the next with runs ([binding and bending](binding-and-bending.md)). If the body is bound by its shape, say first that the tail's bones aren't the body's. Otherwise the back of the head follows them, too:

```cyrius
for (var i = 0; i < 8; i = i + 1) { ayatsuri_bone_cold(&s, tail + i); }
ayatsuri_bind_warm(&s, body);
```

A rope of tawami with as many links as there are bones, each as long as its bone, swings from the head. In every tick the head leads its first two points, so that the hair leaves the head as it is tied, and the bones lie along all of them:

```cyrius
ayatsuri_show(&f, &p);                                                # the figure as it moves
tawami_lead(&w, rope, a[0], a[1], a[2]);                              # where the tail is tied, and the next point
tawami_lead(&w, rope + 1, b[0], b[1], b[2]);
tawami_frame(&w);
for (var i = 0; i <= 8; i = i + 1) { tawami_where(&w, rope + i, &points + 24 * i); }
ayatsuri_along(&p, tail, &points, 8);                                 # eight bones from `tail` on, and nine points
```

`ayatsuri_along(p, first, points, n)` lays the bone `first`, the first bone that hangs on it, and so on, along `n + 1` points, as they are seen from the figure. The first point is where the row begins. Where that is, the head says, so it isn't used. Each bone turns so that the next one comes as near to its point as it can, by the smallest turn from rest. So nothing is twisted, and nothing of the tick before is needed. It works for anything that hangs: a tail, a chain, a rope in a hand. An error, such as `AYATSURI_ERR_ROW` for a row that has fewer bones, leaves the pose as it was.

**How stiff?** tawami takes the E·I of a beam. One hair of 70 µm with 3.9 GPa has 4.6e-9 N·m². 80 g of 40 cm are about 40,000 hairs that slide along each other, and so 0.0002 N·m².

**Nothing goes into the back** when the bodies are the limbs, as capsules ([clothes and hits](clothes-and-hits.md)), and `tawami_thick` keeps the rope a little farther away than the tail is thick: 2 mm more for links of 5 cm on a back with a radius of 15 cm.

**Into a file:** `ayatsuri_key_pose` keeps a pose as keys. 30 a second are enough for a tail, and then the game needs no tawami at all. [ponytail.cyr](../../tests/hair/src/ponytail.cyr) does all of this: a figure looks around, walks off and looks back.

## Loose hair

![Combed hair from ahead, aside, behind and above, parted in the middle and falling over the shoulders](../images/hair.png)

*300 strands between 16 locks, as they lie in the file. A game draws some thousands of hairs between them.*

Somebody draws a few locks, and the strands between them follow. In a program:

```cyrius
var faces: i64[2048];
var n = ayatsuri_faces_within(&s, body, &crown, 0.11, &faces, 2048);  # or any list of faces
var hair = ayatsuri_hair(&s, "hair", body, &faces, n, 300, 16);       # 300 strands of 16 links
var face = ayatsuri_face_at(&s, body, &temple, &on);                  # where a lock grows
ayatsuri_lock(&s, hair, face, on[0], on[1], &points, 5);              # and five places that it goes through
...
ayatsuri_hair_parting(&s, hair, &front, &back);
ayatsuri_hair_length(&s, hair, 0.28);                                 # all as long; without it as long as the locks
ayatsuri_hair_waves(&s, hair, 0.003, 0.08);                           # 3 mm to both sides, every 8 cm
ayatsuri_save(&s, "person.glb");                                      # and the file has it
```

In a window each of these is a step (`ayatsuri_edit_hair`, `ayatsuri_edit_lock` and so on), which can be taken back and is saved in the list ([in a window](in-a-window.md)). `ayatsuri_hair_comb(&h, &s)` combs what has been said so far, for the preview: the same strands, bit for bit, that a game gets from the file. 300 strands on a figure of 7,000 faces take less than 0.2 s.

What the strands do:

- **They are spread evenly** over the faces, and so are the first 50 or 100 of them: a far figure can take fewer.
- **They go as the locks around them go**, the nearer the more, link by link. Where the skin is turned from the lock to the strand, so is the lock. That fades as the hair gets away from the head. So short hair stands everywhere on a round head as it does at the lock, and long hair falls.
- **They stay as far off the skin as the locks do.** Draw a lock along the skull and over the shoulder, and no strand near it goes into either.
- **They don't follow a lock across the parting**, a line from one place to another. Beyond its ends the hair isn't parted.

About ten to twenty locks make a head: a row around the top, and one around the sides and the back. [loose.cyr](../../tests/hair/src/loose.cyr) draws 16 of them by formula. In which order things are said doesn't matter, and a lock can be drawn anew (`ayatsuri_lock_to`) or taken away (`ayatsuri_lock_remove`) at any time.

### In a game

```cyrius
var h: AyatsuriHair;
ayatsuri_hair_read(&h, &rig, bytes, len);                             # the bytes of the .glb that the rig is from
var t: *AyatsuriTress = ayatsuri_hair_at(&h, 1);                      # the first head of hair
tawami_fibre_hair(&fibre, 100000.0 / f64_from(t.strands));            # each strand stands for so many hairs
var hair = tawami_hair(&w, t.places, t.strands, t.links, &fibre, 0.006);

ayatsuri_hair_roots_at(&h, 1, &p, &place, &roots);                    # in every tick: seven f64 for each strand
tawami_hair_lead_each(&w, hair, &roots);
tawami_frame(&w);
```

The bodies are the capsules of the figure ([clothes and hits](clothes-and-hits.md)). The hair lies in the `.glb` as a chunk of its own, which other programs pass over ([files](files.md)). It is drawn with soorat's `SrHair`, from what `tawami_hair_drawn` makes of the strands. A file without hair gives none, and no error.

## Where something sits

A root is a place on the surface. It goes along with its triangle in every pose, and with it the way in which something stands on the skin. Combed hair has its own, and this is for a button, a badge, a flower, or hair of your own:

```cyrius
var h: AyatsuriRoots;
ayatsuri_roots(&h, &r);                                               # once, for a rig
ayatsuri_root(&h, vertices, n, a, b, c, 0.3, 0.3);                    # on a triangle of a file, as soorat has loaded it
ayatsuri_root_on(&h, &s, body, face, 0.3, 0.3);                       # or on a face of a model that a program makes

ayatsuri_roots_at(&h, &p, &place, &out);                              # in every tick: seven f64 for each
```

The two numbers say how far it is from the first corner, as parts of the edge to the next corner and of the one to the last. What comes out is the place, x, y and z, and the turn since the surface was at rest, x, y, z and w. `place` is where the figure is in the world, as `ayatsuri_led` has it, or 0 for roots as they are seen from the figure.

## Good to know

- 300 roots on a head take 0.06 ms, and eight bones along points 0.013 ms.
- The bodies of tawami 0.6.0 stay where they are in their world. Let that world go along with the trunk (`tawami_carry`), as the ponytail does, and a head that only turns can stay as well. Since tawami 0.7.0 bodies can be led as well.
- A beard is hair as well: say the faces of the chin, and draw its locks. Several heads of hair with names of their own fit into one file.
- A wave takes four links or more. With fewer it gets flatter.
- Blender drops the hair when it writes a file again. The list, or the program, has it.
- Left out on purpose: fur all over a body, and hair that is cut or combed while a game runs.
