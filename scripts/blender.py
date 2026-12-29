"""blender.py: what does Blender make of the files?

Not a part of the gate, as Blender has 1.3 GB. It is run by hand, once for a release:

    bash scripts/gates.sh files
    blender --background --factory-startup --python scripts/blender.py -- build/gates/files/elf

Blender loads each file of tests/files.cyr with its own importer, goes to ten times of each movement and bends the mesh.
Every vertex is then compared with where the specification puts it (tests/reference/judge.py, which the gate has compared
with the model). Blender 5.3 does three things in its own way (docs/architecture/009): it drops the slopes of soft keys, it
mixes a turn between two keys number by number, and it makes one key of two that are less than a hundredth of a frame
apart, as the two are with which a held key among others is written. So this is done twice: as Blender loads the file, and
with the slopes put back by this program, and turns and near keys expected as Blender has them. The second has to agree
everywhere: then the file is right, and nothing but these three is different.

The third number is for <name>.sampled.glb, from ayatsuri_save_sampled, which is made for programs like this: as Blender
loads it, against where the normal file puts each vertex by the specification.

Blender has z up: what is (x, y, z) in the file is (x, -z, y) there.
"""
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Quaternion, Vector

sys.dont_write_bytecode = True                                                   # no __pycache__ beside judge.py
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tests" / "reference"))
import judge  # noqa: E402

from io_scene_gltf2.blender.imp.animation_node import BlenderNodeAnim  # noqa: E402
from io_scene_gltf2.io.imp.gltf2_io_binary import BinaryData  # noqa: E402

FPS = 1000
FAR = 5e-6                                                                       # metres: Blender calculates in f32
importer = BlenderNodeAnim.do_channel
slopes_back = False
actions = {}                                                                     # Blender's, by the number of the movement


def merged(times, rows, how):
    """The keys that are left when of two that are too near only the later one stays."""
    each = 3 if how == "CUBICSPLINE" else 1
    stay = [k for k in range(len(times)) if k + 1 == len(times) or (times[k + 1] - times[k]) * FPS >= 0.01]
    return [times[k] for k in stay], [rows[each * k + i] for k in stay for i in range(each)], how


def do_channel(gltf, anim_idx, node_idx, channel):
    """Blender's own way to load a channel, and then, when asked, the slopes that it left out."""
    importer(gltf, anim_idx, node_idx, channel)
    actions[anim_idx] = gltf.action_cache[anim_idx]["action"]
    sampler = gltf.data.animations[anim_idx].samplers[channel.sampler]
    if not slopes_back or sampler.interpolation != "CUBICSPLINE":
        return
    bone, path = gltf.vnodes[node_idx], channel.target.path
    inverse = bone.editbone_rot.conjugated()

    def convert(v, whole):
        """A row as the importer converts it; a slope without what is only added."""
        if path == "translation":
            v = bone.base_locs_to_final_locs([gltf.loc_gltf_to_blender(v)])[0]
            return list(inverse @ (Vector(v) - bone.editbone_trans * whole))
        if path == "rotation":
            return list(inverse @ Quaternion(bone.base_rots_to_final_rots([gltf.quaternion_gltf_to_blender(v)])[0]))
        return list(bone.base_scales_to_final_scales([gltf.scale_gltf_to_blender(v)])[0])

    times, rows, _ = merged([t[0] for t in BinaryData.get_data_from_accessor(gltf, sampler.input)],
                            BinaryData.get_data_from_accessor(gltf, sampler.output), "CUBICSPLINE")
    name = {"translation": "location", "rotation": "rotation_quaternion", "scale": "scale"}[path]
    wanted = f'pose.bones["{bpy.utils.escape_identifier(bone.blender_bone_name)}"].{name}'
    bags = actions[anim_idx].layers[0].strips[0].channelbags
    curves = {c.array_index: c for bag in bags for c in bag.fcurves if c.data_path == wanted}
    assert all(len(c.keyframe_points) == len(times) for c in curves.values()), "Blender has more keys, or fewer"
    signs = []
    for k in range(len(times)):                                                  # turns may have been given the other sign
        value = convert(rows[3 * k + 1], 1)
        have = [curves[i].keyframe_points[k].co.y for i in range(len(value))]
        signs.append(-1 if path == "rotation" and np.dot(value, have) < 0 else 1)
        assert np.allclose(np.array(value) * signs[-1], have, atol=1e-5), "a key that Blender has otherwise"
    for i, curve in curves.items():
        points = curve.keyframe_points
        for k, point in enumerate(points):
            before = (times[k] - times[k - 1]) / 3 if k > 0 else 0.001
            after = (times[k + 1] - times[k]) / 3 if k + 1 < len(times) else 0.001
            point.handle_left_type = point.handle_right_type = "FREE"
            point.handle_left = (point.co.x - before * FPS, point.co.y - signs[k] * convert(rows[3 * k], 0)[i] * before)
            point.handle_right = (point.co.x + after * FPS, point.co.y + signs[k] * convert(rows[3 * k + 2], 0)[i] * after)


BlenderNodeAnim.do_channel = staticmethod(do_channel)


def bent(thing):
    """Where the vertices of an object are now, in the axes of the file."""
    now = thing.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = now.to_mesh()
    p = np.empty(3 * len(mesh.vertices))
    mesh.vertices.foreach_get("co", p)
    now.to_mesh_clear()
    m = np.array(thing.matrix_world)
    p = p.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    return np.stack([p[:, 0], p[:, 2], -p[:, 1]], axis=1)


def look(path, put_back, meant=None):
    """The largest distance of a vertex from where it should be, in metres, over ten times of each movement. With `meant`
    it is another file that says where that is."""
    global slopes_back
    slopes_back = put_back
    actions.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS
    bpy.ops.import_scene.gltf(filepath=str(path))
    file = judge.File(meant or path)
    doc, skin = file.doc, file.doc["skins"][0]
    above = {c: i for i, n in enumerate(doc["nodes"]) for c in n.get("children", [])}
    binds = file.numbers(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
    frame = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    assert len(frame.data.bones) == len(skin["joints"]), "not as many bones"
    things = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
    things = {o.data.name: o for o in things}
    parts = []
    for mesh, thing in zip(doc["meshes"], (next(o for n, o in sorted(things.items()) if n.split(".0")[0] == m["name"])
                                           for m in doc["meshes"])):
        have = [p["attributes"] for p in mesh["primitives"]]
        parts.append((thing, *(np.concatenate([file.numbers(a[k]) for a in have]).astype(kind)
                               for k, kind in (("POSITION", float), ("JOINTS_0", int), ("WEIGHTS_0", float)))))
    worst, seen = 0.0, 0
    for number, move in enumerate(doc.get("animations", [])):
        for track in frame.animation_data.nla_tracks:
            track.mute = True
        frame.animation_data.action = actions[number]
        frame.animation_data.action_slot = actions[number].slots[0]
        for bone in frame.pose.bones:                                            # what this movement doesn't move is at rest
            bone.matrix_basis.identity()
        samplers = judge.samplers_of(file, move)
        length = max(s[0][-1] for s in samplers)
        if put_back:
            samplers = [tuple(np.array(x) if not isinstance(x, str) else x for x in merged(*s)) for s in samplers]
        for k in range(10):
            time = length * k / 9
            bpy.context.scene.frame_set(int(time * FPS), subframe=time * FPS % 1)
            _, world = judge.posed(doc, above, move, samplers, time, straight=put_back)
            bones = np.array([world[j] @ b for j, b in zip(skin["joints"], binds)])
            for thing, points, which, weights in parts:
                got = bent(thing)
                assert len(got) == len(points), "Blender has other vertices"
                worst = max(worst, float(np.abs(got - judge.skinned(points, which, weights, bones)).max()))
                seen += len(points)
    return seen, len(doc.get("animations", [])), worst


def main():
    folder = pathlib.Path(sys.argv[sys.argv.index("--") + 1])
    failed = 0
    print("JUDGED by Blender", bpy.app.version_string)
    for path in sorted(p.with_suffix(".glb") for p in folder.glob("*.txt")):
        try:
            seen, moves, plain = look(path, False)
            _, _, repaired = look(path, True)
            _, _, straight = look(path.with_name(path.stem + ".sampled.glb"), False, path)
            print(f"JUDGED {path.name}: {seen} vertices in {moves} movements, as loaded {plain:.1e} m off at most,"
                  f" with the slopes {repaired:.1e} m; with straight keys, as loaded, {straight:.1e} m")
            failed += repaired > FAR
        except Exception as wrong:                                               # noqa: BLE001  the next file all the same
            print(f"JUDGED {path.name}: {type(wrong).__name__} {wrong}")
            failed += 1
    sys.exit(failed > 0)


if __name__ == "__main__":
    main()
