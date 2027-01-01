# Figures in kiran

[kiran](https://github.com/MacCracken/kiran) says which animation a figure plays and when the next one comes. With the bundle `kiran-movement` it goes over from one into the next as it does here: only the new one plays, and nothing jumps. Feet don't slide, and a game hears when they come down.

![Somebody in ten moments: they walk to one red post after the other, turn at each, and stand at the last](../images/in-kiran.png)

*Somebody in a world of kiran, sent around three posts by kiran's walkers ([film.cyr](../../tests/kiran/src/film.cyr)).*

**The bundle is on its way into kiran.** Until a release has it, its file is [movement.cyr](../../tests/kiran/src/movement.cyr), and [shim.cyr](../../tests/kiran/src/shim.cyr) beside it draws what kiran 2.0.1 doesn't ask for yet: `movement_draw` in the place of `kiran_stage_draw`. Both are tried with the bundles of kiran 2.0.1 in every run of the gate. They don't go with 2.0.0, where `_kiran_stage_model` takes no world. A model with such figures stays on kiran's shelf until the world goes, also after `kiran_stage_tidy`. A game puts `soorat-gltf.cyr`, `kiran-models.cyr` and `ayatsuri.cyr` in front of them, in this order; [the manifest](../../tests/kiran/cyrius.cyml) has the versions.

```cyrius
kiran_stage_start(world, &err)?;
kiran_movement_start(world, &err)?;
kiran_nav_start(world, KIRAN_GROUND_XZ, &err)?;                       # for a game whose figures walk by kiran's paths

# once for a model: what its file has no place for
var rig = kiran_movement_rig(world, str_from("models/guard.glb"), &err)?;
var walk: *AyatsuriClip = ayatsuri_clip_find(rig, "walk");
ayatsuri_lead(walk, 0.0, 0.0, 1.4, 0.0);                              # a cycle is 1.4 m ahead
ayatsuri_mark(walk, "left foot", 0.0);

# in every frame
kiran_nav_walk(world, seconds, &err)?;                                # the game moves everybody,
kiran_movement_run(world, seconds, &err)?;                            # and their steps keep up with that
kiran_stage_draw(world, renderer, 1280, 720, &err)?;
```

`kiran_movement_run` takes the place of `kiran_anim_tick`, for all figures at once. Animations, transitions and what turns them on stay with the `KiranAnimState`, as before.

| Call | Does |
|---|---|
| `kiran_movement_run(w, seconds, err)` | lets the time pass for all who have a `KiranAnimState`. Move them before it |
| `kiran_movement_rig(w, path, err)` | the [rig](figures-from-files.md) of a model, the same for all who look like it: marks, leads, names for bones, movements of the game's own |
| `kiran_movement(w, entity)` | what somebody does, an `AyatsuriPlay`: `ayatsuri_passed` tells the marks that came by in this frame |
| `kiran_movement_pose(w, entity)` | the pose in which they will be seen, to change it after the run: an arm that waves over it, a head that turns |
| `kiran_movement_lead(w, entity, 1)` | lets them go where their movement leads them, and with 0 the game moves them again |
| `kiran_movement_capsules(w, entity, seconds, err)` | what others touch of them, in the world and with its speed ([clothes and hits](clothes-and-hits.md)). Ask after `kiran_propagate_transforms`, once in a frame |

## Good to know

- **Steps keep up** only in a movement that has been told how far a cycle is. To find out, look how far a foot goes back while it is down, and divide that by the part of the cycle in which it is. Without it a movement goes as fast as its animation says.
- Somebody whom the game puts elsewhere at once goes on at the speed of their animation: what would take more than ten times that isn't walked.
- **From foot to foot**: when walk and run have marks of the same names, one goes over into the other with the foot that comes next.
- An animation that plays once needs no length any more: with 0 it gets that of its clip, and `kiran_anim_is_over` tells when it is at its end.
- A clip that there isn't is rest: that makes a figure stand.
- A model with more than 128 bones, or none, goes on as before, by kiran alone.
- A file moves its first skeleton only.

A figure that turns on the spot, or fades from walking into standing, still slides a little. Keep that fade short, 0.2 s.
