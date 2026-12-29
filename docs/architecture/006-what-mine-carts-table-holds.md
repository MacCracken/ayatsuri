# 006 — What mine-cart's table holds

**Affects**: the rider (phase 1.4, [ADR 0002](../adr/0002-the-rider-first.md)).

Measured with katachi 0.1.0 and its cart (`scripts/probes/src/poses.cyr`), and read from cyrius-mine-cart 0.3.3, on 2026-12-28.

- **Up to 24 riders.** A table has 512 rows at most. The tub and the crate take 28, a rider 20. A picture for each of the crouch's 27 ticks doesn't fit; 14, used on the way down and up, do.
- **Every pose tried has an order.** The game has no depth buffer, so the rows must have one order that is right from every place of the viewer. All 126 poses, with the chest down by 0 to 52 cm and leaning by 0° to 60°, have
  one, and so have all tables up to 24 riders. A second program drew the riders of six tables from 20 places each and found no wrong pixel.
- **The budget stays.** At most 38 triangles face the viewer at once, as today.
- **The rig gives the game's own rows.** With the chest 0 and 52 cm down, the table is the one in the game, to the last row. But only when **the crown goes down by 56 cm**: the ducked rider's helmet is 4 cm lower
  against its shoulders than the standing one's. The game checks that height.
- **mine-cart's check has room for 7 parts**, which means 5 riders (`tall: i64[8]` in `mc_cart_model_ok`), and asks for parts called `rider` and `ducked`. More riders need a change there.
- **Five riders are what the game got** in phase 1.4 ([the change](../development/mine-cart-duck.md)): four steps down fit its check as it is, and 14 would need more room there.
- **A log holds a hash of its last picture**, so recorded rides need a new revision (`RP_SIM_REV`).
