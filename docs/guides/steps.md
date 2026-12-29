# Reaching and steps

A hand goes to a lever, and feet stay where they are put down. Nobody has to find the angles by hand. This is for making a model, so it is in the second bundle.

![A horse from the side, eight moments each of walk, trot, canter and gallop](../images/horse.png)

## Reaching

```cyrius
var arm: AyatsuriLimb;
ayatsuri_limb(&arm, &r, upper_arm, hand, 0.0, 0.0, -1.0);    # from the shoulder to the hand; the elbow points back
ayatsuri_limb_range(&arm, 0.0, 145.0);                       # and bends that far, in degrees from straight
var bad = ayatsuri_reach(&p, &arm, 0.4, 1.1, 0.3);           # in the pose p, the hand begins at this place
```

A limb is two bones and a third at its end: upper arm, forearm and hand, or thigh, shin and foot. `ayatsuri_reach` turns the first two so that the third begins where it is told. The joint bends to the side it was made for and to no other.

| Call | Does |
|---|---|
| `ayatsuri_limb(l, r, upper, tip, x, y, z)` | makes a limb. (x, y, z) is where its joint points at rest: a knee ahead, an elbow back. A bone in the joint that takes half of the bend, as a [soft elbow](soft-skin.md#an-elbow-that-bends-far) has, is found by itself |
| `ayatsuri_limb_range(l, least, most)` | how far the joint bends. Without it: from 0° to 180° |
| `ayatsuri_limb_level(l)` | the bone at the end keeps its directions, whatever the limb does: a foot |
| `ayatsuri_reach(p, l, x, y, z)` | the end is there now. What the joint points to goes along with the body |
| `ayatsuri_reach_side(p, l, x, y, z, u, v, w)` | the same with a joint that points to (u, v, w): an elbow held out |
| `ayatsuri_level(p, bone)` | a bone gets the directions back that it has at rest: a cup in a hand |

**A place out of reach is an error**, and the pose stays as it was: `AYATSURI_ERR_FAR` when the limb is too short, and `AYATSURI_ERR_FOLD` when the joint would bend too far. Turn the body first, then the limb: what the body does afterwards takes the hand along.

A half-turned bone in a wrist or an ankle isn't part of the limb. The limb ends where that bone begins, and what goes to its place is the wrist.

## A hand that stays

```cyrius
ayatsuri_key_turn(c, hips, 1.0, AYATSURI_X, 20.0);               # the figure leans ahead and comes back,
ayatsuri_hold(c, &arm, 0.0, 2.0, 0.4, 1.1, 0.3, 0.001);          # and its hand stays on the lever, within 1 mm
```

Two keys aren't enough for that: between them each bone turns evenly, and the hand leaves its place. `ayatsuri_hold` lays as many as it takes. It follows what the body does **up to then**, so it comes last. When the body's movement is changed, it is called again.

## A body, and its steps

```cyrius
var legs: u8[512];                                               # room for four AyatsuriLimb
var pelvis = ayatsuri_body(&r, AYATSURI_FOUR_LEGS, 500.0, 1.3, &legs);

var g: AyatsuriGait;
ayatsuri_gait(&g, AYATSURI_TROT, 1.3);                           # for hips 1.3 m above the ground
var c: *AyatsuriClip = ayatsuri_clip(&r, "trot", g.seconds);
var low: f64 = ayatsuri_gait_low(&g, &legs, 4, 15.0);            # the body goes down until every knee can stay bent by 15°
ayatsuri_key_move(c, pelvis, 0.0, 0.0, -low, 0.0);
ayatsuri_key_move(c, pelvis, g.seconds, 0.0, -low, 0.0);
ayatsuri_steps(c, &g, &legs, 4);
```

`ayatsuri_body` makes the skeleton of a mammal on two or four legs, for a mass in kilograms. The last number is how high its hips are; with 0 they are where sharira has them, and that is high: 2.3 m for this horse. Any other rig will do as well, with a limb for each leg. How high its hips are, `ayatsuri_limb_high(leg)` says.

| Kind | Feet, in this order | At its own size: seconds, stride, speed | A foot is down for |
|---|---|---|---|
| `AYATSURI_WALK` | left, right | 1.0 s, 1.4 m, 1.4 m/s | 60 % |
| `AYATSURI_RUN` | | 0.7 s, 2.5 m, 3.6 m/s | 35 % |
| `AYATSURI_WALK_ON_FOUR` | left and right in front, left and right behind | 1.2 s, 1.8 m, 1.5 m/s | 75 % |
| `AYATSURI_TROT` | | 0.8 s, 2.5 m, 3.1 m/s | 50 % |
| `AYATSURI_CANTER` | | 0.6 s, 3.5 m, 5.8 m/s | 40 % |
| `AYATSURI_GALLOP` | | 0.45 s, 5.0 m, 11.1 m/s | 30 % |

Its own size is hips at 0.9 m on two legs and at 1.2 m on four. For others the steps are as long as the hips are high, and as quick as the root of that.

- **The numbers may be changed** before the steps are made: `g.stride`, `g.lift` for how high a foot goes, `g.x` and `g.z` for the direction, `g.within` for how still a foot has to stand. The sample horse takes strides a fifth shorter, so that it needn't go down as far.
- **Straight legs reach nothing but the ground right under them**, so the body has to go down. If it doesn't, `ayatsuri_steps` says `AYATSURI_ERR_FAR` and names the foot.
- **The body moves first.** Up and down, a nod, a sway: write that into the movement before `ayatsuri_steps`, and the legs allow for it.
- **Movements of other bones** can come at any time: a tail, a waving arm.

## In the game

`ayatsuri_steps` gives the movement a mark for every foot and says how far it leads, so a [play](mixing.md) moves the figure by itself (`ayatsuri_led`). Without one, or with a file in another program, it is up to the game: the figure steps on the spot, and a foot that is down stays in its place when the figure goes ahead by
`ayatsuri_steps_speed(c, &g)` metres a second. The file doesn't hold that number, so write it down where the movement is made. For the time in the cycle take the time since the movement began, less the whole
cycles in it. Count the time in ticks and don't sum it up in f32: after ten hours that is off by 15 mm ([note 004](../architecture/004-what-keeps-a-foot-still.md)).

```cyrius
var since: f64 = f64_from(ticks) / 60.0;
var cycles: f64 = f64_floor(since / ayatsuri_clip_length(c));
ayatsuri_at(c, since - cycles * ayatsuri_clip_length(c), &p);    # and the figure is at since * speed
```

In all six gaits a foot is then never farther than 0.58 mm from where it was put down, at its own size. A cycle has 47 to 69 keys for each leg, more of them where a knee is nearly straight.

[horse.cyr](../examples/models/horse.cyr) is a whole model with four gaits: `build/horse film trot 8 film`.
