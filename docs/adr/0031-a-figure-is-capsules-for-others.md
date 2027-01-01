# 0031 — For others a figure is capsules, measured by its surface or told by hand

**Status**: Accepted (the maintainer, 2026-12-31)
**Date**: 2026-12-31

## Context

Clothes lie on a figure, and what is thrown hits it. tawami and impetus have simple bodies for that, which somebody leads, and neither can take a surface of thousands of triangles in every frame. So they need to know where a figure's bones are, how thick it is there, and how fast that moves.

Who says how thick it is? A file has no place for it. By hand that is a line for each bone, in every game that dresses the figure.

## Decision

**A capsule for each bone**: a rod with round ends, or a ball. It is the one shape that both have, that turns with a limb, and from which the way out is quickly found.

**It is measured, and can be told by hand.** `ayatsuri_capsules_fit` takes the vertices as soorat's loader has them. Each counts for the bone that it follows the most, and a bone's capsule is the smallest found that holds all of its vertices. `ayatsuri_capsule` says one by hand, which no measuring changes.

**It says where it is as others lead a body**: a middle and a turn from standing along Y, as if it had been made around the origin. tawami (`tawami_body_lead`) and impetus take just that.

**Its speed is that with which it got here**, evenly, from where it was in the last tick, and so is its spin. It isn't the slope of the movement at that moment. Who goes on with both for the time of the tick gets to where the capsule is.

**It can be in the world or seen from the figure.** With a place it is in the world. Without one only the limbs move, for somebody who carries the whole world of a cloth along (`tawami_carry`).

## Consequences

- **Positive** — The sample person walks and runs for 10.8 m in a cape of tawami's, of 621 points. In 360 frames no thread and no face of it is in the figure, by tawami's measure and by one of our own, in either way of leading.
- **Positive** — As bodies of impetus, led by speed and spin alone, the capsules of that person are where they should be after two seconds, within 1e-17 m. A ball in their way flies off.
- **Positive** — A loaded figure can wear clothes at once.
- **Negative** — A chest is wider than it is deep, and a capsule that holds all of it stands out in front and behind. Where that is seen it takes a word by hand.
- **Negative** — A limb gets one thickness, that of its thickest place.
- **Negative** — A bone that grows has a larger capsule, and the bodies of tawami and impetus keep their size.
- **Neutral** — tawami has bodies that move since its 0.7.0, which wasn't released when this was written. It was tried with its working copy.

## Alternatives considered

- **Only by hand.** Least to do here, and 10 to 15 lines for each figure in every game.
- **Only measured.** Then nobody can put right a skirt that is part of a figure's surface.
- **A capsule that holds nine tenths of the vertices.** It would be thinner, and the skin would show through the cloth.
- **Boxes, and several shapes for a bone.** When somebody needs a chest that is flat.
- **Another name**: `ayatsuri_body` makes a skeleton from sharira already, and a solid is a lump of jelly in tawami.
