# 010 — How sharira is asked for the bend of a limb

**Affects**: reaching (0.3.0, `src/reach.cyr`), and everything that puts a hand or a foot somewhere.

Where a limb of two bones begins, where its joint is, and where it ends are the corners of a triangle with known sides: the two bones, and the way from the beginning to the end. Whoever knows the corner at the beginning knows where the joint is. sharira 2.2.0 finds it
(`shar64_solve_two_bone`), but does two things that would be seen:

| What it does | What comes of it |
|---|---|
| It turns nothing when a bone is within 1.41 mrad of how it is at rest | a foot is up to 1 mm off for each bone of 0.7 m |
| It says "out of reach" for the last 1e-6 before a limb is straight, in metres | a figure that stands at rest on straight legs can't reach its own feet |

Both go away by how it is asked:

- **Its limb lies across the plane.** The two bones that it is given lie along Z at rest, and the triangle in the plane of X and Y. So the first bone always turns by 90°, and never by nearly nothing or by nearly half a turn.
- **The shorter side is the way.** The corner is between two sides of the triangle: a bone and the way to the end. Which of them is which makes no difference to the corner. So the longer one is given as the bone, and the shorter one as the way to the target. That way is never
  longer than the two bones less 1e-6, as the third side is longer than that.
- **The sides are divided by their sum**, so that 1e-6 is a part of the limb and no length.

Measured with a leg of 0.72 and 0.68 m, at 9,616 places from 1 cm less than straight to straight, leaning by up to 3 mrad: off by 8e-16 m at most.

The joint itself isn't as certain as the end. Where a limb is nearly straight, it goes far for a small change of the distance: 1 / sin(bend) times as far. For a bend of 0.13° it is 2e-13 of the limb's length off, and that is in the numbers and not in the method.

One question costs 3.3 µs, with sharira's records made and dropped each time. `tests/reach.tcyr` holds all of it.
