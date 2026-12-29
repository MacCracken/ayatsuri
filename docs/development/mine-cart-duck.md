# The rider in cyrius-mine-cart

The change to the game that phase 1.4 made in a copy of cyrius-mine-cart 0.4.0 (`23bfd6a`) on 2026-12-29: [mine-cart-duck.patch](mine-cart-duck.patch). The game itself is the maintainer's to open.

**It is in the game** since the same day, as its commit `bf609f7`, but without the six programs that have to be built again, so its CI fails until they are. Its roadmap says how.

```sh
git -C ../cyrius-mine-cart apply "$PWD/docs/development/mine-cart-duck.patch"
```

After that its six programs in `build/` have to be built again, as its CI wants them to be what the source makes: `src/main.cyr`, the same with `--agnos`, and `film`, `shot`, `refrender` and `dumptex` from `tools/`.

What it does: `src/cartmodel.cyr` gets five riders from `build/cart table cartmodel.cyr --set pictures=5`, and `mc_rider` says which of them belongs to the tick of the crouch: one further down each tick, ducked from the fourth on, and up again in the last four.

![Twenty small pictures of a mine cart, in rows of five](../images/duck-in-mine-cart.png)

*Ten moments of one crouch in the game, five in each half. Above as it was: up in one picture, down in the next. Below with this change.*

What was tried in the copy:

- `mine-cart --check` passes, with a model of 128 rows as tall as the beams assume. The table is the one that the gate here makes on three targets.
- 20,000 ticks of the autopilot, with 109 ducks, and 20,000 hands-off, with 168 beams taken, give the same telemetry as before. A beam hits at the same ticks.
- `cyrius test` and `cyrius audit` pass, and a fresh clone with the patch gives the same program.
- Recorded rides become revision 4, as a log holds a hash of its last picture.
