# Several movements in a game

A figure walks, breaks into a run, waves meanwhile and stands still. Its movements are made once ([movements](movements.md), [steps](steps.md)), and this is about playing them. All of it is in the first bundle, `dist/ayatsuri.cyr`, which has no modeler in it. It plays movements that the program makes itself, and those of a [glTF file that a game loads](figures-from-files.md).

![A person in twelve moments: walking, running, waving while running, and standing](../images/person.png)

```cyrius
var f: AyatsuriPlay;
ayatsuri_play(&f, &r);                                           # once for every figure
ayatsuri_go(&f, walk, 0.0);                                      # it walks from now on

# in every tick of the game
ayatsuri_ticks(&f, 1, 60);                                       # a sixtieth of a second passes,
ayatsuri_show(&f, &p);                                           # this is the pose now,
ayatsuri_led(&f, &place);                                        # and here the figure is: x, y, z and a turn about Y
var name = ayatsuri_passed(&f);
while (name != 0) {                                              # and these marks came by
    ...
    name = ayatsuri_passed(&f);
}

# and when it is to run
ayatsuri_go_in_step(&f, run, 0.4);
```

[stroll.cyr](../examples/stroll.cyr) is a whole program, and [person.cyr](../examples/models/person.cyr) the one that made the pictures. In a game of kiran's, kiran says which movement comes when, and one call does the rest ([figures in kiran](in-kiran.md)). From tick to tick nothing is allocated, and `ayatsuri_play_drop(&f)` gives back what a play holds.

## From one movement to the next

| Call | The figure |
|---|---|
| `ayatsuri_go(f, c, fade)` | goes over to `c`, from its beginning and again and again. With `c` = 0 it goes back to rest |
| `ayatsuri_go_once(f, c, fade)` | plays it once and stays at its end. `ayatsuri_done(f)` says when that is |
| `ayatsuri_go_in_step(f, c, fade)` | begins it where the present movement is, by the marks of both: the foot that comes next is the one that would have come |
| `ayatsuri_go_together(f, clips, weights, n, fade)` | does up to four at the same time, in step: half walking and half running |
| `ayatsuri_weigh(f, weights)` | changes how much of each it does, at any time and without a jump |
| `ayatsuri_speed(f, times)` | goes so many times as fast until the next movement, and below 0 backwards |
| `ayatsuri_go_from(f, c, fade, seconds, times, once)` | goes over to `c` from its second `seconds`, `times` as fast, and with `once` = 1 until its end |
| `ayatsuri_seek(f, seconds)` | is at that second of its movement at once. A fade goes on, and the figure stays where it is |

**A fade takes as many seconds as you say**: 0.1 to 0.4 look right for most. It plays only the new movement, and what the old pose was away from it dies out, as it was moving ([ADR 0024](../adr/0024-a-fade-plays-one-movement.md)). So a fade can begin at any time, also within another. Its first picture is what was shown last,
and at its end the new movement plays alone, bit for bit.

**Backwards** is a door that closes: one that opens, from its last second on and at -1, `ayatsuri_go_from(f, open, 0.2, ayatsuri_clip_length(open), -1.0, 1)`. Marks come by in the other order, and a movement that leads ahead leads back. One that plays once is done at its beginning.

In a fade from a walk into standing the feet slide. Keep it short. For a slow change from walking to running take both together and change their weights.

## Time

- **Give the ticks as they come.** `ayatsuri_ticks(f, n, rate)` is for a clock that counts, and `ayatsuri_tick(f, seconds)` for one that measures. Both add up without drifting: after a million ticks the time is the nearest number to the exact sum ([ADR 0025](../adr/0025-time-is-a-long-sum-and-steps-lie-between-marks.md)).
- **What happens at a time happens in the tick that gets there.** A fade of 0.1 s is over in the sixth tick of a sixtieth.
- `ayatsuri_playing(f)`, `ayatsuri_seconds(f)` and `ayatsuri_cycles(f)` say what plays, at which second it is, and how many times it was through, and `ayatsuri_fading(f)` whether it is still going over.

## Marks

```cyrius
ayatsuri_mark(blow, "hits", 0.18);                               # when the movement is made
```

`ayatsuri_passed` gives the names of the marks that came by in the last tick, one after the other, and 0 when there are no more: the sound of a step, the moment in which a blow hits. Each comes by once in every cycle, however long the ticks are. Ask before you go over to another movement. Which marks a movement has, `ayatsuri_marks(c)`, `ayatsuri_mark_name(c, i)` and `ayatsuri_mark_time(c, i)` say.

`ayatsuri_steps` gives every foot a mark with its name where it is put down. Movements that share marks can go in step, when these come in the same order. Those of a walk, a trot and a canter do. A gallop's feet come in another order, and `AYATSURI_ERR_STEP` says so. Then it is `ayatsuri_go`.

## Where it goes

`ayatsuri_steps` also says how far a cycle leads. For a movement of your own it is `ayatsuri_lead(c, x, y, z, degrees)`: so many metres in the figure's own directions, and turned by so many degrees about Y.

- `ayatsuri_stand(f, x, y, z, degrees)` puts the figure somewhere in the world, and turns it. Its movement goes on. That is also how a game steers: ask where it is, turn it a little, and put it there again.
- `ayatsuri_led(f, out)` says where it is now: draw it turned by `out[3]` degrees about Y, and then moved to `out[0]`, `out[1]` and `out[2]`. A foot that is down then stays where it is.
- In a fade it covers half of the old way and half of the new.

## Something else at the same time

A second play for what the arm does, and one pose laid over the other:

```cyrius
ayatsuri_show(&f, &p);
ayatsuri_show(&hand, &q);
ayatsuri_over(&p, &q, upper_arm, 1.0);                           # the arm and all that hangs on it is as in q
```

| Call | Does |
|---|---|
| `ayatsuri_over(p, q, bone, weight)` | the bone and all that hang on it as in `q`, or for a weight below 1 between both. Let the weight go up and down over a few ticks. All other bones keep their bits |
| `ayatsuri_add(p, q, bone, weight)` | what `q` is away from rest comes on top: breath, a nod, a limp. Half of it for 0.5, and with a weight below 0 it is taken away again |
| `ayatsuri_mix(p, poses, weights, n)` | one pose of up to eight, so much of each, in any order |

For `bone` = 0 it is the whole figure. Whoever reaches for something (`ayatsuri_reach`, in the second bundle) does that last.

## Several threads

Every thread can move figures of its own, and they may all be of one rig, as long as nobody changes the rig or its movements:

```cyrius
ayatsuri_at(nod, 0.0, &p);                                       # once for each movement that a program made
```

- **Before there is a second thread, use each movement once that the game itself has made**, by `ayatsuri_go` or `ayatsuri_at`. The first time it is got ready, and that writes into it. A change makes that necessary again. Movements from a file are ready.
- From then on all may tick, fade, show and ask at the same time. Each thread has its own plays, poses, capsules and roots: one of these is for one thread at a time.

Each figure comes to the same bits as it would alone. And whatever was made for a rig can still be dropped when the rig is gone.

## What can go wrong

None of these calls stops a game. Each gives an error code, and then all goes on as before: a movement of another rig (`AYATSURI_ERR_RIG`), a time that is none (`AYATSURI_ERR_TIME`), a weight below 0 (`AYATSURI_ERR_WEIGHT`). A play is made for the finished rig: when that gets more bones, it has to be made anew.
