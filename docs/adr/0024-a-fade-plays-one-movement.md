# 0024 — A fade plays one movement, and what differs dies out

**Status**: Accepted
**Date**: 2026-12-29

## Context

A figure goes over from one movement to the next within a few tenths of a second. The usual way plays both and mixes them, less and less of the old one. That takes two movements for each figure, and when another fade begins before the end it takes three, or the figure stands still for the rest of the old fade.

David Bollo's way for Gears of War 4 (GDC 2018) plays the new movement alone, and adds what the old pose was away from it, which dies out.

## Decision

**The new movement plays alone, and the difference to what was shown dies out.** For every bone it is a way, a turn as an axis times an angle, and a size. After the part t of the fade there is left of it

- d · (1 − 10 t³ + 15 t⁴ − 6 t⁵), where d is the difference when the fade began,
- and v · (t − 6 t³ + 8 t⁴ − 3 t⁵), where v is how far it would get in the time of the whole fade if it went on as it was changing. Sizes have only the first, so that none gets below 0.

At the beginning that has the value and the slope of what was shown, and at the end it is 0, with its slope and the next one. So nothing jumps and nothing jerks.

- **How it was changing** is seen by looking a sixtieth of a second ahead in both movements, as if both went on. That needs no memory of earlier ticks, and doesn't depend on how long they were.
- **v is 2.5 d at most.** Near the end the first goes as 10 (1 − t)³ and the second as 4 (1 − t)³. So a bone on its way to the new movement never comes out on the other side, and one on its way away from it goes 1.37 times as far as it was, at most.
- **A fade may begin within another.** What was shown is what counts, whatever it came from.
- **At the beginning the old pose is shown and at the end the new one, bit for bit**, without a formula.
- **How a figure is led** ([5.6](../development/roadmap.md)) goes over by the first polynomial: a fade covers half of the old way and half of the new.

## Consequences

- **Positive** — A figure costs one movement at any time, however many fades begin within each other. With 64 bones a tick takes 72 µs in a fade and 54 µs without. Two movements in step, which is what the usual way takes, are 143 µs. When a fade begins it takes 0.21 ms, once.
- **Positive** — An arm that swings goes on swinging for a moment. One that swung by 120° a second when it was told to hang still goes from 30° up to 34° and then comes back.
- **Positive** — Against a second calculation in 45 digits a pose in a fade is off by 2e-15.
- **Negative** — From a walk into standing still the feet slide during the fade. That is so with every fade, and what helps is a short one, or reaching for the ground (`ayatsuri_reach`).
- **Negative** — What the old movement would have done later isn't seen. In a long fade between two movements that both go on, such as from a walk to a run in two seconds, play both in step and change their weights (`ayatsuri_go_together`).

## Alternatives considered

- **Both movements, mixed by a weight.** `ayatsuri_mix` is there for whoever wants it.
- **Bollo's polynomial as it is.** The idea is his, but the talk couldn't be read here, only what is said about it. So ours follows from what it has to do at both ends, and how it differs from his isn't known.
- **A spring.** It has no end, so the new movement would never be there bit for bit.
