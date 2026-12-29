# 005 — The weights of all bones are one system, solved at once

**Affects**: weights by themselves (0.2.0).

The matrix of Baran and Popović's method is the same for every bone; only the right side differs. So it is decomposed once. For 9,980 vertices and 15 bones, on one core of a Ryzen 7 5800H with a load of about 4 on 16 threads
(`scripts/probes/src/heat.cyr`, 2026-12-28):

| Way | Time |
|---|---|
| **Directly, all 15 bones and all that comes before** | **0.16 s** |
| of which the matrix | 0.008 s |
| of which the nearest bones, and whether they can be seen | 0.041 s |
| of which the decomposition, and then solving 15 times | 0.074 s and 0.040 s |
| Conjugate gradients, 15 bones, without what comes before | 1.3 s |
| hisab's BiCGSTAB, 3 bones | 0.50 s, which makes 2.5 s for 15 |
| hisab's GMRES, 3 bones | 1.4 s, which makes 7 s for 15 |

All of them agree within 4e-10. The direct way needs only + − × ÷ and √, so its bits are the same everywhere. It is 200 lines with their comments: Cholesky's decomposition, and an order of work that halves the figure again and again.

How right it is: on a tube with two bones the weight has a formula, and is off by 1.2e-3 with rings 40 mm apart, and by a quarter of that for every halving. On a small figure a second program, with another way to the
matrix and a full system, differs by 8e-15.
