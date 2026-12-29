# 0023 — The middle of several turns is the even one

**Status**: Accepted
**Date**: 2026-12-29

## Context

A figure that is half walking and half running needs the middle of two turns for every bone, and with more movements the middle of more. Places and sizes have a plain weighted mean. For turns there are three that are used, and they differ. A quarter of a turn by some degrees, and three quarters of none:

| | Of 90° | Of 170° |
|---|---|---|
| The numbers of the quaternions mixed and made to length 1 again, the usual and cheapest | 21.6° | 35.8° |
| The turn whose matrix is nearest to all of them (Markley and others, 2007) | 18.4° | 4.9° |
| The one from which all pull evenly, each by its angle and its weight (Buss and Fillmore, 2001) | **22.5°** | **42.5°** |

## Decision

**The third one.** For two turns it is the even way from one to the other, which glTF has between two keys. About one axis it is the weighted mean of the angles, for any number of turns.

- For two it is worked out at once, and for more by Newton's method, in two to four rounds.
- **The order in which the poses are named doesn't matter, to the last bit.** For every bone they are sorted first, by weight and then by their numbers.
- Sizes have the plain mean, as between two keys.
- What lies on top (`ayatsuri_add`) is no middle: it comes to the pose as if its calls had been made after those of the pose.

## Consequences

- **Positive** — One rule for keys and for mixes. Half of a movement is half as far.
- **Positive** — Every number of a mixed pose is the nearest that a joint can hold. Against a second calculation in 45 digits places and sizes are exact in f64, and turns are off by 1.1e-16.
- **Negative** — It takes four functions of ganita's for each bone and pair, about 0.4 µs, and more for three. The cheap mean takes none.
- **Neutral** — For turns that are half a turn apart there are two middles. Always the same one of them is taken.

## Alternatives considered

- **The nearest matrix.** It doesn't mind which sign a quaternion has, and has no rounds. But between two turns that are far apart it hardly moves at first, and then is on the other side at once.
- **The cheap mean.** Nobody would see the difference between movements that are alike. It would be a second rule beside that of the keys, and depend on the order.
- **One after the other**, each time the even way between two. That depends on the order.
