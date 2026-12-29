"""blender.py: does Blender play the files as they are meant?

Not a part of the gate, as Blender has 1.5 GB. It is run by hand, once for a release:

    bash scripts/gates.sh files
    blender --background --factory-startup --python scripts/blender.py -- build/gates/files/elf [folder for pictures]

For every model it loads the file with Blender's own importer, goes to the ten times of each movement that <name>.txt has,
lets Blender bend the mesh, and looks how far each vertex is from where the model puts it. Blender has z up, so what is
(x, y, z) in the file is (x, -z, y) there. With a folder it also draws the rider and the tube at a few moments.
"""
import pathlib
import sys

import bpy
import numpy as np
from mathutils import kdtree

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tests" / "reference"))
from judge import told  # noqa: E402  the reader of the text beside a file, and nothing else of it

FPS = 1000                                                                       # a frame for each millisecond


def turned(points):
    """From the file's axes to Blender's."""
    p = np.asarray(points, float).reshape(-1, 3)
    return np.stack([p[:, 0], -p[:, 2], p[:, 1]], axis=1)


def bent(thing):
    """Where the vertices of an object are now, in the world."""
    graph = bpy.context.evaluated_depsgraph_get()
    now = thing.evaluated_get(graph)
    mesh = now.to_mesh()
    p = np.empty(3 * len(mesh.vertices))
    mesh.vertices.foreach_get("co", p)
    now.to_mesh_clear()
    m = np.array(thing.matrix_world)
    return p.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS
    bpy.ops.import_scene.gltf(filepath=str(path), bone_heuristic="BLENDER")


def play(name):
    """Makes the armature play the movement of that name."""
    frame = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    data = frame.animation_data
    for track in data.nla_tracks:
        track.mute = True
    action = next(t for t in data.nla_tracks if t.name == name).strips[0].action
    data.action = action
    if hasattr(data, "action_slot") and data.action_slot is None:
        data.action_slot = action.slots[0]
    return frame


def look(path):
    """One file: how many vertices were looked at, how many movements, and the largest distance in metres."""
    parts, bones, clips = told(path.with_suffix(".txt"))
    load(path)
    names = [b.name for o in bpy.data.objects if o.type == "ARMATURE" for b in o.data.bones]
    assert len(names) == len(bones), f"{len(names)} bones in place of {len(bones)}"
    things = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
    assert len(things) == len(parts), "not as many parts"
    # Whose vertex is whose: Blender keeps the file's vertices, told here by their place at rest and their weights.
    first = np.cumsum([0] + [len(v) for v, _ in parts])
    order = {n["name"]: i for i, n in enumerate(names_of(path))}
    who = {}
    for thing in things:
        part = order[thing.name.rsplit(".", 1)[0]] if thing.name not in order else order[thing.name]
        rest = turned([v[0] for v in parts[part][0]])
        tree = kdtree.KDTree(len(rest))
        for i, p in enumerate(rest):
            tree.insert(p, i)
        tree.balance()
        at = np.empty(3 * len(thing.data.vertices))
        thing.data.vertices.foreach_get("co", at)
        at = at.reshape(-1, 3)
        near = [[i for _, i, _ in tree.find_range(p, 2e-6)] for p in at]
        assert all(near), "a vertex that is nowhere in the model"
        who[thing.name] = [[first[part] + i for i in n] for n in near]
    worst, seen = 0.0, 0
    for length, name, times in clips:
        play(name)
        for time, places in times:
            frame = time * FPS
            bpy.context.scene.frame_set(int(frame), subframe=frame - int(frame))
            want = turned(places)
            for thing in things:
                got = bent(thing)
                for p, may in zip(got, who[thing.name]):                         # of two in one place, the nearer one
                    worst = max(worst, min(np.abs(p - want[i]).max() for i in may))
                seen += len(got)
    return seen, len(clips), worst


def names_of(path):
    """The file's own list of parts."""
    import json
    import struct
    raw = path.read_bytes()
    doc = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])
    return [n for n in doc["nodes"] if "mesh" in n]


def main():
    folder = pathlib.Path(sys.argv[sys.argv.index("--") + 1])
    failed = 0
    print("Blender", bpy.app.version_string)
    for path in sorted(p for p in folder.glob("*.glb") if not p.name.endswith(".plain.glb")):
        try:
            seen, clips, worst = look(path)
            print(f"JUDGED {path.name}: {seen} vertices in {clips} movements, {worst:.1e} m at most")
            failed += worst > 1e-5
        except Exception as wrong:                                               # noqa: BLE001  one file after the other
            print(f"JUDGED {path.name}: {type(wrong).__name__} {wrong}")
            failed += 1
    sys.exit(failed > 0)


if __name__ == "__main__":
    main()
