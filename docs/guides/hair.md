# Hair

Hair on a figure needs two things from its bones: where it grows, in every tick, and a way to be moved by whoever knows how hair falls. That one is [tawami](https://github.com/MacCracken/tawami). There are two kinds:

| | A ponytail, a braid, a fringe | Loose hair |
|---|---|---|
| is | a row of bones with a skin on it | hundreds of strands |
| is drawn | as any figure is, by any player | as hair (soorat's `SrHair`) |
| in a `.glb` | yes, also with its swinging as a movement | not as strands: glTF has no words for them |
| takes | `ayatsuri_along` | `ayatsuri_roots` |

The first is the one for games that want no new drawing, and for figures that are far away.

## A ponytail

Model it as a part that stands off the head a little, give it bones, and bind it from one to the next with runs ([binding and bending](binding-and-bending.md)). If the body is bound by its shape, say first that the tail's bones aren't the body's. Otherwise the back of the head follows them, too:

```cyrius
for (var i = 0; i < 8; i = i + 1) { ayatsuri_cold(&s, tail + i); }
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

## Where it grows

A root is a place on the surface. It goes along with its triangle in every pose, and with it the way in which the hair leaves the skin:

```cyrius
var h: AyatsuriRoots;
ayatsuri_roots(&h, &r);                                               # once, for a rig
ayatsuri_root(&h, vertices, a, b, c, 0.3, 0.3);                       # on a triangle of a file, as soorat has loaded it
ayatsuri_root_on(&h, &s, body, face, 0.3, 0.3);                       # or on a face of a model that a program makes

ayatsuri_roots_at(&h, &p, &place, &out);                              # in every tick: seven f64 for each
tawami_hair_lead_each(&w, hair, &out);                                # which tawami takes as they are
```

The two numbers say how far it is from the first corner, as parts of the edge to the next corner and of the one to the last. What comes out is the place, x, y and z, and the turn since the surface was at rest, x, y, z and w. `place` is where the figure is in the world, as `ayatsuri_led` has it, or 0 for roots as they are seen from the figure. A button, a badge or a flower goes along in the same way.

## Good to know

- 300 roots on a head take 0.06 ms, and eight bones along points 0.013 ms.
- The bodies of tawami 0.6.0 stay where they are in their world. Let that world go along with the trunk (`tawami_carry`), as the ponytail does, and a head that only turns can stay as well. In later releases bodies can be led.
- Left out on purpose: beards and fur all over a body, and hair that is cut or combed while a game runs.
