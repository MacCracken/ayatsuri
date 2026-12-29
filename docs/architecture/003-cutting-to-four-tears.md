# 003 — Cutting the weights to four tears the surface

**Affects**: weights by themselves (0.2.0, [ADR 0005](../adr/0005-four-bones-blended.md)).

Weights from the warmth of the bones (Baran and Popović, 2007) are smooth, but in the trunk of a figure they spread. On one of 9,980 vertices and 15 bones, 5,288 vertices have more than four bones above 0.001. In the
middle of the back seven are at work: spine 0.44, chest 0.23, both upper arms and both thighs 0.07 each, and the head 0.05.

Keeping the four largest loses up to 0.19 there. Worse, two neighbours can keep different ones, and then they part when the figure moves. How long an edge gets at most, by its length at rest (`scripts/probes/heat.py`):

| Pose | All bones | The four largest | The four largest, less the fifth |
|---|---|---|---|
| An arm raised by 80° | 1.35 | **4.41** | 2.31 |
| A leg forward by 60° | 1.39 | **3.55** | 1.45 |
| An elbow bent by 120° | 1.33 | 1.33 | 1.33 |

It is a tear and no mere steepness, for a finer mesh makes it worse: with 27,874 vertices (the probe's grid set to 1 cm, tried once) the plain cut gives 6.8 and 6.1, and the last column 2.0 and 1.5.

**Less the fifth** means: the fifth largest weight is taken off the four, and what is left is made to sum to 1. A bone's weight has then faded to 0 where another takes its place. It was not the last word: since phase 3.2 what is
missing goes to the four by squares and not evenly, and with an arm raised by 80° no edge gets longer than 1.60 times what it gets with all bones ([ADR 0017](../adr/0017-less-the-fifth-and-the-rest-by-squares.md)). A place on the trunk is still up to 32 mm away from where all the bones would put it. An arm alone never has more than four bones, so a test on an arm doesn't show any of this.
