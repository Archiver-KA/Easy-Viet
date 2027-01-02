"""Portable Blender collections with character-independent wrist locators."""

import argparse
import json
from pathlib import Path

import bpy
from ensemble import camera, setup
from interaction_props import OBJECTS, node
from interaction_study import tracks
from interactions import YAW, desk, plans, position, rz
from mathutils import Vector
from people import catalog
from rig import SIDES
from shapes import Model


def library(out):
    scene = setup()
    scene.name = "Easy Viet • Đạo cụ"
    scene.timeline_markers.clear()
    cast = catalog()
    manifest = {}
    for index, (kind, take) in enumerate(plans().items()):
        bodies = [cast[k] for k in take["actors"]]
        poses = [p[take["still"] - 1] for p in tracks(kind, bodies)]
        pair = kind == "give"
        h = 1 if pair else bodies[0].height
        z = desk(bodies[0])
        group = bpy.data.collections.new("EV.Prop." + kind)
        m = Model(group)
        OBJECTS[kind](m, z)
        for name, (at, rotation) in poses[0].props.items():
            group.objects[name].location = at
            group.objects[name].rotation_quaternion = rotation
        origin = poses[0].props["Book"][0] if pair else Vector((0, -0.214, z))
        root = node(m, "Origin-" + kind)
        root.location = -h * origin
        root.scale = (h,) * 3
        for obj in group.objects:
            if obj != root and obj.parent is None:
                obj.parent = root
        sockets = {}
        for i, (body, pose) in enumerate(zip(bodies, poses)):
            d = 1 - 2 * i
            for s, suffix in SIDES.items():
                grip = pose.hands[s]
                if pair:
                    rot = rz(d * YAW)
                    point = position(body, d) + rot @ grip.wrist * body.height
                    rotation = rot @ grip.rot
                else:
                    point = grip.wrist * h
                    rotation = grip.rot
                loc = node(m, f"Socket-{kind}-{i + 1}" + suffix)
                loc.empty_display_type = "ARROWS"
                loc.location = point - origin * h
                loc.rotation_quaternion = rotation
                sockets[loc.name] = {
                    "actor": body.person["id"],
                    "metres": list(loc.location),
                    "quaternionWXYZ": list(rotation),
                }
        group.asset_mark()
        group.asset_data.description = take["label"]
        manifest[kind] = {
            "collection": group.name,
            "frame": take["still"],
            "sockets": sockets,
        }
        Model(scene.collection).instance(
            group, "Preview-" + kind, ((index - 2) * 0.64, 0, 0.8)
        )
    camera(scene, 2200, 540, 3.26, 0.91, 33)
    scene.render.filepath = "//props.png"
    out.mkdir(parents=True, exist_ok=True)
    (out / "sockets.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "props.blend"), compress=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    library(parser.parse_args().out.resolve())
