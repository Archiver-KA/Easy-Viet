"""Place the same two coffee collections in a private copy of Buddy V7 Home."""

import importlib.util
import json
import sys
from pathlib import Path

import bpy
from contract import BUDDY, STUDIO, digest, load, require
from mathutils import Vector


def export(folder):
    load(STUDIO / "study.json")
    plugin = BUDDY / "buddy_room.py"
    require(
        digest(plugin)
        == "d7a9bb8617fbc1f638295bbe75b09bb46445b326c42e92d5409579fa0cd23550",
        "review Buddy exporter change",
    )
    spec = importlib.util.spec_from_file_location("buddy_room", plugin)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    bpy.ops.wm.open_mainfile(filepath=str(BUDDY / "Buddy7.blend"), use_scripts=False)
    scene = bpy.context.scene
    (table,) = [o for o in kit.layout(scene).objects if o.get("item") == "coffee"]
    props = [
        ("prop_caphe_suada", "Cà phê sữa đá", -0.205, -0.239),
        ("prop_phin_filter", "Phin cà phê", -0.015, -0.26),
    ]
    with bpy.data.libraries.load(str(folder / "coffee.blend")) as (_, dst):
        dst.collections = [key for key, *_ in props]
    for group, (key, title, x, y) in zip(dst.collections, props):
        group["title"] = title
        group["code"] = "user_" + key
        group["cells"] = [1, 1]
        # Buddy's exporter reads raw meshes. Evaluate curves and bevels on a copy.
        scene.collection.children.link(group)
        for o in group.objects:
            if o.type == "CURVE":
                o.data.resolution_u = 3
                o.data.bevel_resolution = 1
        dg = bpy.context.evaluated_depsgraph_get()
        bounds = []
        for obj in list(group.objects):
            ev = obj.evaluated_get(dg)
            data = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
            data.transform(ev.matrix_world)
            bounds.extend(v.co.copy() for v in data.vertices)
            group.objects.link(bpy.data.objects.new(obj.name + " mesh", data))
            group.objects.unlink(obj)
        group["bounds_min"] = [min(v[k] for v in bounds) for k in range(3)]
        group["bounds_max"] = [max(v[k] for v in bounds) for k in range(3)]
        scene.collection.children.unlink(group)
        inst = kit.place(scene, group, Vector((x, y, 0.583)))
        inst.parent = table
    bpy.context.view_layer.update()
    result = kit.dump(scene)
    require(len(result["static"]) == 2, "custom mesh export failed")
    triangles = sum(
        len(t) // 3
        for entry in result["static"].values()
        for _, _, _, t in entry["parts"]
    )
    require(0 < triangles <= 30000, "Buddy triangle budget")
    print("Room triangles", triangles)
    (folder / "Buddy-Cafe.json").write_text(
        json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":")),
        encoding="utf8",
    )
    bpy.ops.wm.save_as_mainfile(
        filepath=str(folder / "Buddy-Cafe.blend"), compress=True
    )
    bpy.ops.wm.read_factory_settings(use_empty=True)


if __name__ == "__main__":
    export(Path(sys.argv[1]).resolve())
