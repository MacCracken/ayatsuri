# 009 — What Blender leaves out of a movement

**Affects**: files that are opened in Blender (phase 2.3), and any other program that imports glTF as it does.

Measured with Blender 5.3.1 and its own importer on the 15 models of `tests/files.cyr`, at ten times of each movement (`scripts/blender.py`). Bones, weights, names, times and the value of every key are right. What lies between two keys is not always:

| What the file says | What Blender makes of it |
|---|---|
| A soft key, with a slope into it and one out of it | The slopes are dropped (`TODO manage tangent?`, `animation_node.py`) and Blender makes up its own |
| A turn goes evenly along its arc | Its four numbers are mixed one by one. For 30° between two keys that is 0.6 mm at a metre's distance |
| A key right before another one, so that a held key stays until the moment comes | Two keys less than a hundredth of a frame apart become one. A bone that should stay and then jump glides |

The rider's duck is 30 cm off for a moment that way, and a wild random movement 5 m. The files are right: with the slopes put back into Blender after loading, and turns and near keys expected as Blender has them, no vertex of any model is more than 3.4 µm off. A reader that
knows only the specification, and soorat, play them as they are meant.

So what plays right in Blender as it is: held movements, and ways and sizes that go evenly. For all others there is `ayatsuri_save_sampled` ([ADR 0016](../adr/0016-straight-keys-for-those-who-need-them.md)).
