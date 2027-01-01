# The hardening pass, 2026-12-31

For 0.8.0. The security audit is a [report of its own](2026-12-31-security.md).

## Cleanliness

Format, comments and lines are checked by the gate in every run, and were clean. Also looked for: functions that nobody calls, and ones that do the same.

- Gone: one function and one constant that nobody used.
- **One each in place of two**: the cross product (twice, under two names), that of a triangle's edges (twice), the smallest turn from one direction to another (once by roots, once by arctangent, sine and cosine), and a direction taken back through a matrix (twice). What was kept is the shorter and more exact one.
- The 95 sample files that go through this have the same bytes as in 0.7.0, and so have both heads of hair.

## Tests

| | 0.7.0 | 0.8.0 |
|---|---|---|
| Suites | 35, 1,627 checks | 36, 1,677 checks |
| Public calls that a suite runs (`cyrius coverage --exec`) | 214 of 225 | all 225 |
| Public calls that a fuzzer makes | 157 of 225 | 224 of 225. The last one reads a command line, and the gate tries 21 wrong ones |
| Examples of the guides that are compiled and run | none | all 57, in 14 documents |
| A cape on somebody who walks | by hand, with a working copy of tawami | in the gate, with its release 0.7.0 |

**The examples** had four mistakes that nobody had seen, as nobody had run them: the README pulled at a handle that it never made, the guide for kiran let figures walk in a world without paths, and two made the compiler warn.

## Speed

The benchmarks of 0.7.0 and of this, in turns on the same machine, the least of four rounds each. Of 40 none has changed: they differ by 5 % at most, as much as soorat's and katachi's own parts, and one by 8 %, whose code is the same to the letter and which was even when it was repeated. New ones, as nothing had measured it:

| | 0.7.0 | 0.8.0 |
|---|---|---|
| A minute of 64 bones, recorded as keys | 5.8 s | 1.5 s |
| 10,000 keys of one bone in any order | 0.59 s | 0.16 s |
| A CYML list of 200,000 steps, read | 2.4 s, 678 MB | 1.3 s, 250 MB |
| The most hair that a list can ask for | minutes | 3.3 s |

## What was worked around

Each [request to another project](../development/plan.md#5-requests-to-other-projects) that isn't answered was looked at again.

| | What it holds up here | Today |
|---|---|---|
| R5 soorat, several skeletons | one skeleton for each file | on its roadmap |
| R6 sharira, feet and knees | nothing, by what it is told | planned for its 2.3 and 2.4 |
| R8 hisab, sparse systems | about 200 lines here | not there |
| R10 sharira, arms and names | names and a back that are put right here | not planned |
| R12 soorat, cubic tracks | 1 ulp, as promised | as it was |
| **R14** soorat, the names of bones | "joint 7" in place of a name | **answered in 2.4.3**. Which release is used here is the maintainer's word, and how a rig takes the names a [question for the freeze](../development/freeze.md) |
| R15, R17 kiran | its figures, and hair on them | on its roadmap |
| R16 soorat, bones that turn about one axis | a millisecond in a frame for a person who walks | open |

Nothing is open that is this project's.
