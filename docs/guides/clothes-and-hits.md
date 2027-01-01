# Clothes and hits

Others need to know where a figure is without its thousands of triangles: a cloth that lies on it, a ball that hits it. For them it is a capsule for each bone, a rod with round ends, with its place and its speed in every tick. It is in the first bundle, `dist/ayatsuri.cyr`.

```cyrius
var c: AyatsuriCapsules;
ayatsuri_capsules(&c, &r);                                            # once, for a rig
for (var i = 0; i < model.mesh_count; i = i + 1) {                    # each piece of its surface, as soorat has loaded it
    var vertices = load64(model.skinned + 8 * i);
    var mesh = model.meshes + i * sizeof(SrMeshData);
    if (vertices != 0) { ayatsuri_capsules_fit(&c, vertices, load64(mesh + offsetof(SrMeshData, vertex_count))); }
}
ayatsuri_capsule(&c, chest, &left, &right, 0.14);                     # and one by hand: two ends and a radius

# in every tick, after ayatsuri_show
ayatsuri_capsules_tick(&c, &pose, &place, seconds);                   # place: as ayatsuri_led has it, or 0
```

**Measured** a capsule is about the smallest that holds every vertex that follows its bone the most. So what stays outside of the capsules doesn't touch the figure. One that is wide and flat, such as a chest, gets one that stands out in front and behind: say a thinner one by hand, or several bones. With a radius of 0 a bone has none, as for the ribbons in its hair. In a rig from a file the two ends are on the surface as the file has it.

`ayatsuri_capsule_at(&c, bone)` is its record, or 0 for a bone without one:

| Field | What it is |
|---|---|
| `at`, `turn` | its middle, and its turn (x, y, z, w) from standing along Y |
| `half`, `round` | how far its middle is from the middle of each round end, 0 for a ball, and its radius |
| `a`, `b` | the middles of its two round ends |
| `speed`, `spin` | how fast its middle got here since the last tick, in m/s, and how fast it turned, in rad/s, along the axes of the world |

`seconds` is how much time has passed since the last tick. With 0 the capsules are there at once, without a speed: for the first time, and when a figure appears elsewhere. For a figure that stands in the world in any way, `ayatsuri_capsules_tick_in` takes a matrix.

## Clothes, with tawami

It takes [tawami](https://github.com/MacCracken/tawami) 0.7.0 or later, whose bodies can be led. Make each body around the origin along Y, and lead it before each frame:

```cyrius
var it: *AyatsuriCapsule = ayatsuri_capsule_at(&c, id);
var p = it;                                                           # an address without a type, for its fields
low[1] = -it.half;                                                    # low and high: 0, ∓ half, 0
high[1] = it.half;
body[id] = tawami_capsule(&w, &low, &high, it.round, 0.3);            # or tawami_ball, when half is 0
tawami_body_put(&w, body[id], p + offsetof(AyatsuriCapsule, at), p + offsetof(AyatsuriCapsule, turn));
...
tawami_body_lead(&w, body[id], p + offsetof(AyatsuriCapsule, at), p + offsetof(AyatsuriCapsule, turn));
tawami_frame(&w);
```

What is sewn on, such as the collar of a cape, goes along with its bone: `ayatsuri_follow` says where a place on the surface is now, and `tawami_lead` takes the point there.

**A figure that walks** is better off when the world of its cloth is carried along: tick the capsules with `place` = 0, so that only the limbs move, and give the place to `tawami_carry`. [cape.cyr](../../tests/others/src/cape.cyr) does it in both ways.

## Hits, with impetus

Each capsule is a kinematic body with `ImColliderShape_capsule(it.half, it.round)`. Put it to `at` and `turn` once. Then give it `speed` and `spin` before each step of the same length, and after the step it is where the capsule is. What it hits is hit by something that moves. [hit.cyr](../../tests/others/src/hit.cyr) has a person run into a ball.

## In kiran

`kiran_movement_capsules(world, entity, seconds, &err)` gives somebody's capsules in the world, measured by their model when it is asked for the first time ([figures in kiran](in-kiran.md)).

## Good to know

- Capsules of neighbouring bones overlap, as limbs do. A cloth that gets between two of them that close has no room. Take the capsules of hands away when they brush a skirt.
- A bone that grows has a larger capsule. The bodies of tawami and impetus keep the size that they were made with.
- For a figure of 64 bones a tick of its capsules takes about 0.1 ms on a busy machine, and measuring them by 10,000 vertices 0.12 s, once.
