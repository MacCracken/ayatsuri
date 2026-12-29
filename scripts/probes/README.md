# Probes

Throwaway programs that answered the questions of M0. They are no part of the library. The gate runs them on three targets, because the roadmap rests on what they found. The answers are in the
[plan](../../docs/development/plan.md#probes-for-m0) and the [notes](../../docs/architecture/README.md).

```sh
bash scripts/probes/run.sh                 # on this machine, with the second calculations
bash scripts/probes/run.sh aarch64         # or pe, for Windows
```

| Program | Answers | Checked by |
|---|---|---|
| `src/bones.cyr` | P1: weights and bones for a file of katachi's, in two ways | each other, soorat, Khronos's validator, and `skin.py`, which knows only the specification |
| `src/poses.cyr` | P2: how many riders mine-cart's table holds | the table that katachi's example gives, and `judge.py`, which draws the tables |
| `src/heat.cyr` | P3: weights by themselves for 10,000 vertices, by four solvers | a formula on a tube, and `heat.py`, which works out a small figure on its own. It also bends the large one with four bones for a vertex |
| `src/feet.cyr` | P4: whether a foot slides on sharira's trot | the formula for each gait, and the leg's end worked out without sharira |

What a program finds goes to its standard output and has to be what `expected/` says, on every target. How long it took goes to `build/<target>/<name>.<part>.time`. `writer.patch` lets the writer of
katachi 0.1.0 carry numbers for every vertex. It was the draft of `katachi_glb_with` in katachi 0.1.1, and goes when the pin moves there.
