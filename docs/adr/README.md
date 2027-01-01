# Architecture Decision Records

Decisions about ayatsuri — what we chose, the context, and the consequences we accept. Use these when a future reader would reasonably ask *"why did we do it this way?"*

## Conventions

- **Filename**: `NNNN-kebab-case-title.md`, zero-padded to four digits. Never renumber.
- **One decision per ADR.** If a decision supersedes a prior one, add a new ADR and set the old one's status to `Superseded by NNNN`.
- **Status lifecycle**: `Proposed` → `Accepted` → (optionally) `Superseded` or `Deprecated`.
- Use [`template.md`](template.md) as the starting point.

## ADR vs. architecture note vs. guide

| Kind | Lives in | Answers |
|---|---|---|
| ADR | `docs/adr/` | *Why did we choose X over Y?* |
| Architecture note | `docs/architecture/` | *What non-obvious constraint is true about the code?* |
| Guide | `docs/guides/` | *How do I do X?* |

## Index

| # | Decision | Plan |
|---|---|---|
| [0001](0001-a-library-of-its-own.md) | A library of its own, called ayatsuri | D1, D2, D11 |
| [0002](0002-the-rider-first.md) | The rider in mine-cart is the first use | D3 |
| [0003](0003-rigs-are-programs.md) | Rigs and movements are part of the model's program | D4 |
| [0004](0004-two-bundles.md) | Two bundles: one for games, one for making | D5 |
| [0005](0005-four-bones-blended.md) | A surface follows at most four bones, by linear blending | D6 |
| [0006](0006-soorats-bones-and-keys.md) | Bones and keys are soorat's | D7 |
| [0007](0007-reaching-and-steps-are-shariras.md) | Reaching and steps are sharira's | D8 |
| [0008](0008-same-bytes-and-one-ulp.md) | The same bytes in files, and one ulp in a game | D9 |
| [0009](0009-kirans-animstate-is-ported-as-it-is.md) | kiran's AnimState is ported as planned | D10 |
| [0010](0010-katachi-carries-the-numbers.md) | katachi carries the numbers of bones and weights into the file | R3 |
| [0011](0011-rest-is-exact.md) | At rest nothing moves, to the last bit | — |
| [0012](0012-a-movement-is-what-gltf-can-hold.md) | A movement is what glTF can hold | D7 |
| [0013](0013-a-run-hands-on-what-a-bone-has.md) | A run hands on what a bone has | D6 |
| [0014](0014-a-skin-bends-its-own-mesh.md) | A skin bends its own mesh, and always from rest | — |
| [0015](0015-bones-are-added-to-a-finished-file.md) | Bones are added to katachi's finished file | R3 |
| [0016](0016-straight-keys-for-those-who-need-them.md) | Straight keys, for programs that need them | D7 |
| [0017](0017-less-the-fifth-and-the-rest-by-squares.md) | Down to four bones: less the fifth, and the rest by squares | D6 |
| [0018](0018-what-lies-on-a-body-is-bound-like-it.md) | What lies on a body is bound like it | D6 |
| [0019](0019-what-is-wrong-with-a-rig.md) | What is wrong with a rig, in numbers | — |
| [0020](0020-a-joint-has-one-side.md) | A joint has one side, and a place out of reach is an error | D8 |
| [0021](0021-feet-stay-in-every-gait.md) | Feet stay in every gait, and there are as many keys as that takes | D8 |
| [0022](0022-shariras-bodies-stand-on-the-ground.md) | sharira's bodies stand on the ground, with names that people use | D8 |
| [0023](0023-the-middle-of-turns-is-even.md) | The middle of several turns is the even one | — |
| [0024](0024-a-fade-plays-one-movement.md) | A fade plays one movement, and what differs dies out | — |
| [0025](0025-time-is-a-long-sum-and-steps-lie-between-marks.md) | Time is a long sum, and a figure is somewhere between two marks | D9 |
| [0026](0026-programs-and-lists.md) | A rig is written as a program, or made in a window as a list | D4 |
| [0027](0027-taking-back-is-putting-back.md) | Taking back is putting back what was laid aside | M6 |
| [0028](0028-a-handle-leaves-keys.md) | A handle leaves keys, and nothing else | M6 |
| [0029](0029-a-rig-from-a-file-keeps-its-numbers.md) | A rig from a file keeps the file's numbers | M7 |
| [0030](0030-in-kiran-one-call-moves-all-figures.md) | In kiran one call moves all figures, and steps keep up with the game | D10 |
| [0031](0031-a-figure-is-capsules-for-others.md) | For others a figure is capsules, measured by its surface or told by hand | M7 |
| [0032](0032-a-root-goes-along-with-its-triangle.md) | A root goes along with its triangle | M8 |
| [0033](0033-a-tail-is-a-row-of-bones.md) | A tail is a row of bones, turned from rest by the smallest turn | M8 |
| [0034](0034-hair-is-a-chunk-of-its-own.md) | Combed hair is a chunk of its own in the file | M8 |
| [0035](0035-hair-is-combed-by-a-few-locks.md) | Hair is combed by a few locks, and all at once | M8 |
| [0036](0036-what-is-frozen.md) | What is frozen from 0.9.0 on, what is not, and a gate that holds the code to it | 0.9.0 |
