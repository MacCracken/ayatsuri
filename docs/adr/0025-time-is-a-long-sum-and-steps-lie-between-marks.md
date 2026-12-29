# 0025 — Time is a long sum, and a figure is somewhere between two marks

**Status**: Accepted
**Date**: 2026-12-29

## Context

A game tells how much time has passed since the last tick, or that a tick of a sixtieth has. Added up in f32 that is off by 15 mm at the feet after ten hours ([note 004](../architecture/004-what-keeps-a-foot-still.md)). And a sixtieth is no exact number: six of them, as they come, are a hair less than a tenth, so that a fade of 0.1 s would take seven.

A walk of 1.0 s and a run of 0.7 s that are mixed have to put the same foot down at the same time. And how much of each there is may change in every tick.

## Decision

- **Time is a running sum in two f64**, which holds 32 digits. After a million ticks it is the nearest f64 to the exact sum.
- **A microsecond before a moment is the moment**: for the end of a movement that plays once, for the end of a fade, and for marks. The time itself isn't changed by that. A game may give seconds in f64 or f32, or count ticks (`ayatsuri_ticks`), and it comes out the same.
- **A movement has marks**, moments with a name such as "left foot" (`ayatsuri_mark`). A game asks after each tick what came by, and gets each once for every cycle, in their order, also when a tick took several cycles. `ayatsuri_steps` sets a mark for every foot by itself.
- **Movements in step are divided by the marks that they share**, and where the figure is, is said as "so far between this mark and the next". That doesn't change with the weights. Each movement goes the same part of the way between the two in its own time.
- **A step takes as long as the mean of what it takes in each**, by their weights, and so does a cycle.
- **The marks have to come in the same order.** Those of a walk, a trot and a canter do, and two that come together in one of them may come after each other in another. Those of a gallop don't, and `AYATSURI_ERR_STEP` says so.
- **Where a movement leads is a number for a cycle** (`ayatsuri_lead`): a way, and a turn about Y. Where the figure is, is worked out from the place where the present movement began, and not from tick to tick. With a turn that is an arc.

## Consequences

- **Positive** — At 21 weights between a walk and a run, and for four feet, the marks of both come by in the same tick. With all the weight on one it plays as if it were alone, to the last bit.
- **Positive** — A million strides of 1.4 m are 1,400,000 m, and a million around a curve are on their circle within 1e-14 m.
- **Negative** — While a fade changes how a figure turns, its way has no formula and is added up from tick to tick. In ticks of a sixtieth that is off by 6 µm.
- **Negative** — A foot of a figure that is half walking and half running slides a little, as the two put it down for different times.
- **Neutral** — Neither marks nor leads are in a glTF file, which has no place for them.

## Alternatives considered

- **A number of ticks and no time.** Then a movement couldn't go faster and slower, and a game with ticks of different lengths couldn't use it.
- **One time for all, from 0 to 1.** It works for two movements whose feet come down at the same parts of a cycle. A walk on four legs and a trot don't.
- **No tolerance.** Then it depends on the last bit whether a blow lands in this tick or the next.
