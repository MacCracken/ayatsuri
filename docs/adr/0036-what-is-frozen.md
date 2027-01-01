# 0036 — What is frozen, and what a gate holds to it

**Status**: Accepted
**Date**: 2026-12-31

## Context

Until 0.8.0 a call could get another name with any release. kiran is about to take a file into its own code that calls this library in 29 places, tawami calls it, windows save lists of steps, and people who never see this repository will write rigs. So there has to be a day from which on nothing of that changes. Before it, [eleven points](../development/freeze.md) were gathered during the hardening, kiran's agent was asked, and the maintainer decided on them all at once.

A promise that nobody checks is broken by accident: by a new argument in the middle, or a constant that is put in where it belongs by its meaning. katachi had the same question on the same day ([its ADR 0042](https://github.com/MacCracken/katachi/blob/main/docs/adr/0042-what-is-frozen.md)), and this is its answer, as far as it fits.

## Decision

**Frozen with 0.9.0, until 2.0.0:**

- calls: their names, arguments, the order and the meaning of these, and what comes back; and which bundle has them
- constants and their numbers, error codes among them. Limits such as `AYATSURI_MOST_LOCKS` may grow
- records: their names. Of six a program reads or sets fields: `AyatsuriCapsule` up to `spin`, `AyatsuriTress` up to `places`, `AyatsuriProblem`, `AyatsuriKeyed`, `AyatsuriHandle` and `AyatsuriGait`. These fields stay, in their order
- lists of steps in a file: the kinds, their keys and words, and what is meant when nothing is said
- the chunk with hair in a `.glb`, form 1, and that it is read
- the commands of a model: words, options, exit codes, JSON, and the names of problems

**Promised as well**, and held by tests:

- **What was made for a rig can be dropped after the rig**: plays, poses, capsules, roots and hair ask nothing of it ([suite](../../tests/promises.tcyr)).
- **Several threads** may move figures of one rig at the same time, as long as none changes the rig. A movement that a program made has to have been used once before ([program](../../tests/others/src/threads.cyr)).
- The same input gives the same bits on every target ([ADR 0008](0008-same-bytes-and-one-ulp.md)).

**Not promised:**

- whatever begins with `_`, and all other records and fields
- **the numbers and bytes from one version to the next.** A repair may change them, and the CHANGELOG says so
- texts for people: errors, notes, help
- how long something takes

**What may come later**, with 1.1 and after: new calls, steps, keys that may be left out, constants with new numbers, and fields at the end of a record that a program reads. Before 1.0.0 there are only repairs, and a call for the place of a file's hair, should kiran need it by then.

**[`docs/frozen.txt`](../frozen.txt) has a line for each thing that is frozen**, and the gate compares it with the code. `scripts/frozen.py --add` writes what is new into it, and refuses when something is gone or has changed. So the line shows in the commit. A line that goes away is a mistake, or 2.0.0.

## Consequences

- **Positive** — a project can follow any 1.x without looking.
- **Positive** — the commit that would break something says so by itself, in a file that has no other purpose.
- **Negative** — names that turn out badly stay. A better one can only be added beside them.
- **Negative** — the gate sees names, types and numbers, and not what a call does. That is what the suites and the sample models are for.
- **Neutral** — the gate compares the names of arguments too, though no program sees them.

## Alternatives considered

- **Comparing with the bundle of the last release** instead of a file. It needs the network or git's history in the gate, and says nothing in the commit.
- **Freezing all fields of all records.** Nobody outside reads them, and then a play couldn't get better without 2.0.0.
- **Freezing only the bundle for games.** But lists and models are what people keep for years.
- **Keeping the old names beside the new ones for a while.** No other project calls one of them, so they would only be in the way.
