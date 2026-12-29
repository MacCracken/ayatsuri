# 0012 — A movement is what glTF can hold

**Status**: Accepted
**Date**: 2026-12-29

## Context

A movement is written in a program, looked at as pictures, played in a game and exported to a file. If each of them works out for itself what lies between two keys, they will differ. glTF knows three ways from key to key: straight,
held, and a cubic curve with a slope at each end. soorat plays all three.

## Decision

- **A movement is a sampler of glTF from the start.** Its keys become times, values and slopes in f32, soorat's keyframes are made from those by the call that its loader of files uses, and soorat's functions give what lies between
  them. There is no player of our own.
- **An easing is a pair of slopes**: soft at both ends, only at the start, or only at the end. So what is previewed is what a file says, without extra keys.
- **An easing says how a bone gets to a key**, not how it leaves it.
- **A bone is at rest at the beginning and at the end of a movement**, unless it has a key there. A movement with one key goes there and back.
- **Calls about the same bone and time add up**, as in a pose.

## Consequences

- **Positive** — A movement that is played here and one that soorat plays give the same joints, bit for bit (`tests/player.tcyr`), and at a key every movement gives the key.
- **Positive** — The length of a movement is in the file. glTF has no field for it; it is the time of the last key, and every track has one at the end.
- **Negative** — A soft turn isn't quite soft in its angle: glTF mixes the numbers of the quaternion. A quarter of the way into a turn by 90° it lags by 0.9°. In a track with a soft key the even parts have the same small unevenness.
- **Negative** — Between two keys a bone takes the shorter way around, as glTF says. A wheel needs a key at least for every half turn. Half a turn itself goes to the side it was given for.
- **Negative** — Whoever wants to end a movement in another pose than rest has to say so with a key at its end.
- **Neutral** — For a soft track soorat takes the part of the way between two keys as an f32. Its numbers are within 1 ulp of the largest key; those of even and held tracks are the nearest f32 there is.

## Alternatives considered

- **Easing by formulas of our own, written to files as many keys.** The file would be larger, and still not the same.
- **An error for a track without keys at its ends.** Twice the lines for every nod and every blow.
- **The easing of a key as the way out of it.** The way to the first key would have none.
