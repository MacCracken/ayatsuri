# 004 — What keeps a foot still

**Affects**: reaching and steps (0.3.0, [ADR 0007](../adr/0007-reaching-and-steps-are-shariras.md)).

On sharira 2.2.0's trot, with a leg of 0.72 and 0.68 m and a hip at 1.2 m, the foot stays within 0.41 mm of where it was put down (`scripts/probes/src/feet.cyr`). Five things decide it:

- **The gait.** A foot sweeps half a stride while the body goes duty × stride. Only the trot has a duty of ½. The others slide by |duty − ½| × stride: walk 0.45 m, canter 0.35 m, gallop 1.0 m, human walk 0.14 m, human run
  0.375 m. sharira's 2.4 mends that. **Until then it is told 2 × duty × stride**, half of which is what the body goes, and all six stand still ([ADR 0021](../adr/0021-feet-stay-in-every-gait.md)).
- **A bone that hangs nearly as at rest isn't turned at all.** sharira returns "no turn" for less than 1.41 mrad. That is the 0.41 mm, in f32 and f64 alike, at 20 of 3,980 moments; it can be up to 1 mm for each bone of 0.7 m.
  At the other moments the foot moves by 1e-11 m in f64. sharira's 2.3 mends it (`rotation_between` in the half-way form). **Until then it is asked so that this doesn't matter** ([note 010](010-how-sharira-is-asked.md)).
- **Time.** In f32 the foot slides by 1 mm after an hour and by 15 mm after ten. Time that is taken into the first cycle before it is handed over, or the f64 tier, stays at 0.41 mm.
- **The knee's limits.** sharira's human knee bends from 0° to 135°. A knee that points backwards with those limits misses its place by 0.70 m. It needs −135° to 0°.
- **Keys.** Between two keys the angles run evenly and the foot doesn't stand still:

| Keys a second | 10 | 15 | 20 | 30 | 60 | 120 |
|---|---|---|---|---|---|---|
| The foot slides by | 17 mm | 8.8 mm | 5.4 mm | 2.7 mm | 0.73 mm | 0.18 mm |

  That holds when a key lies at every moment in which a foot is put down or lifted. When none does, 24 keys a second give 62 mm and 48 give 19. **So keys aren't laid at even distances**, but where the foot strays: most of them where the knee is nearly straight, as it turns fastest there. With 55 of them in the
  0.8 s of a trot, a foot stays within 0.54 mm.

A leg has to be long enough, too: √(hip² + (stride / 4)²), here 1.353 m.
