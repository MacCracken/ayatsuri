# 007 — What f32 joints cost

**Affects**: drawing, and files (phase 2.2).

ayatsuri works out a pose in f64. For drawing it hands soorat joints in f32 ([ADR 0006](../adr/0006-soorats-bones-and-keys.md)), each number rounded once. soorat's matrices are exact for the joints that they
get, but the joints aren't exact any more, and the mistakes of a chain add up.

Measured on 500 random poses of rigs with 6 bones within 2 m (`tests/drawing.tcyr`), soorat's matrices against the pose's own in f64:

| | Largest difference |
|---|---|
| A number of a turn | 3.1e-7, which is about 3 steps of an f32 near 1 |
| A place | 0.0008 mm |

The pose's own matrices are within 7e-16 of a second calculation in 60 digits, and all of 1,404 numbers in soorat's joints were the nearest f32 (`tests/exact.tcyr`). So the difference is the price of f32 joints and nothing else. A
player of glTF pays it, too: a file has the same joints.

Nobody sees a thousandth of a millimetre. It matters where somebody asks for 1 ulp ([ADR 0008](../adr/0008-same-bytes-and-one-ulp.md)): that holds for each formula with the numbers that it gets, and not for the whole way from an angle in
degrees to a matrix in f32.
