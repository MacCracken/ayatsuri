# Architecture notes

Non-obvious constraints, quirks, and invariants that a reader cannot derive from the code alone. Numbered chronologically — never renumber.

Not decisions (those live in [`../adr/`](../adr/)) and not guides (those live in [`../guides/`](../guides/)). An item here describes *how the world is*, not *what we chose* or *how to do something*.

## Items

| # | Note | What it affects |
|---|---|---|
| [001](001-a-vertex-is-told-by-its-face.md) | A vertex of the file is told by its face | bones in glTF |
| [002](002-small-numbers-need-a-stride.md) | Bone numbers of one or two bytes need a stride in the file | bones in glTF |
| [003](003-cutting-to-four-tears.md) | Cutting the weights to four tears the surface | weights by themselves |
| [004](004-what-keeps-a-foot-still.md) | What keeps a foot still | reaching and steps |
| [005](005-weights-are-solved-at-once.md) | The weights of all bones are one system, solved at once | weights by themselves |
| [006](006-what-mine-carts-table-holds.md) | What mine-cart's table holds | the rider |
| [007](007-what-f32-joints-cost.md) | What f32 joints cost | drawing, and files |
| [008](008-a-folded-face-cant-be-written.md) | A folded face can't be written | a model in a pose |
| [009](009-what-blender-leaves-out.md) | What Blender leaves out of a movement | files that are opened in Blender |
| [010](010-how-sharira-is-asked.md) | How sharira is asked for the bend of a limb | reaching |
