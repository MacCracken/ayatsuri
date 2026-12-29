# Movements

A movement has a name, a length in seconds, and keys: how far a bone is moved, turned or grown at some moment. It belongs to its [rig](bones-and-a-pose.md).

```cyrius
var duck: *AyatsuriClip = ayatsuri_clip(&r, "duck", 0.45);
ayatsuri_ease(duck, AYATSURI_SOFT);
ayatsuri_key_move(duck, chest, 0.15, 0.0, -0.5, 0.0);                 # after 0.15 s the chest is half a metre lower
ayatsuri_key_turn(duck, chest, 0.15, AYATSURI_X, 30.0);               # and leans forward by 30 degrees
```

**Bones are at rest at the beginning and at the end**, unless they have a key there. So this one goes down and comes up again. A movement that ends in another pose, such as a fall, needs a key at its end.

| Call | Says about a bone at a time |
|---|---|
| `ayatsuri_key_move(c, bone, t, x, y, z)` | it is moved so far from rest, in metres |
| `ayatsuri_key_turn(c, bone, t, axis, degrees)` | it is turned so far from rest |
| `ayatsuri_key_turn_about(c, bone, t, x, y, z, degrees)` | the same about any axis |
| `ayatsuri_key_size(c, bone, t, x, y, z)` | it is so many times as large |
| `ayatsuri_key_pose(c, t, p)` | every bone is as in the pose `p` |

Directions and order are those of a pose. Calls about the same bone and time add up. Keys may come in any order. Mistakes stay in the rig: `ayatsuri_error(&r)` after all of it is enough, and `ayatsuri_error_clip` and
`ayatsuri_error_name` say which movement and which bone.

## How a bone gets to a key

`ayatsuri_ease(c, ease)` holds for the keys that come after it.

| Easing | On the way from 0 to 1 |
|---|---|
| `AYATSURI_EVEN` | always equally fast. So it is without a call |
| `AYATSURI_SOFT` | begins and ends slowly |
| `AYATSURI_SOFT_START` | begins slowly and ends fast: a blow, a fall |
| `AYATSURI_SOFT_END` | begins fast and ends slowly: coming to rest |
| `AYATSURI_HOLD` | stays, and is there at once when the time has come: a blink |

A turn takes the shorter way from key to key. To go around once, a wheel needs a key at least for every half turn.

## Playing it

```cyrius
ayatsuri_at(duck, seconds, &p);                                       # the pose at that moment
ayatsuri_joints(&p, &joints);                                         # and soorat draws it
```

Before its beginning and after its end a movement is as at its beginning and its end. Which movements play, how often and how much of each is phase 5 of the [roadmap](../development/roadmap.md). From picture to picture nothing is allocated.

A game that has soorat's player can use it as well: `ayatsuri_clip_for_soorat(duck)` is an `SrAnimationClip`, and gives the same joints, bit for bit. [duck.cyr](../examples/duck.cyr) is a whole program.
