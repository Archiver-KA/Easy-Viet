"""Bake the shared selectors on a local copy of Buddy's native controls."""

import argparse
from math import radians
from pathlib import Path

import bpy
from contract import BUDDY, STUDIO, load, require
from ensemble import camera, setup
from motion import still
from portrait_library import settings
from studio import actor

PER_THEME = 72


def build_buddy(config):
    profile = load(STUDIO / "study.json")[0]["buddy"]
    scene = setup()
    scene.name = "Buddy • Studio"
    scene.timeline_markers.clear()
    bpy.context.preferences.filepaths.use_scripts_auto_execute = False
    with bpy.data.libraries.load(str(BUDDY / "Buddy7.blend")) as (src, dst):
        require(set(profile["groups"]) <= set(src.collections), "Buddy collections")
        dst.collections = list(profile["groups"])
    actor(
        scene.collection,
        {**profile, "scale": 1, "lookUpDeg": 0},
        {"id": "Buddy", "at": (0, 0, 0), "yaw": -45},
    )
    rig = bpy.data.objects[profile["rig"]]
    closet = bpy.data.objects["BUDDY  |  Closet"]
    # Freeze the native standing action at the calibration frame.
    matrix = rig.matrix_basis.copy()
    rest = [(b, b.matrix_basis.copy()) for b in rig.pose.bones]
    rig.animation_data.action = None
    rig.matrix_basis = matrix
    for bone, basis in rest:
        bone.matrix_basis = basis
    look = bpy.data.objects["Look up"]
    for index, item in enumerate(config["wardrobe"].values()):
        offset = index * PER_THEME
        for attr, value in item["buddy"].items():
            closet[attr] = value
            closet.keyframe_insert(f'["{attr}"]', frame=offset + 1)
        for pose in config["expressions"]:
            f = offset + pose["frame"]
            scene.timeline_markers.new(item["label"] + " • " + pose["label"], frame=f)
            for attr, value in [
                ("Mood", pose["mood"]),
                ("Blink", float(pose["blink"])),
                ("LookZ", -0.6 * pose["look"]),
            ]:
                rig[attr] = value
                rig.keyframe_insert(f'["{attr}"]', frame=f)
            look.rotation_euler = (
                radians(10 + pose["pitch"]),
                radians(pose["tilt"]),
                0,
            )
            look.keyframe_insert("rotation_euler", frame=f)
    scene.frame_end = f
    for obj in (rig, closet, look):
        action = obj.animation_data.action
        action.name = obj.name + " • Shared poses"
        for curve in action.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = "CONSTANT"
    camera(scene, 512, 640, 2.58, 1.071)
    scene.frame_set(13)
    return scene


def export(out):
    config = settings()
    scene = build_buddy(config)
    out.mkdir(exist_ok=True, parents=True)
    scene.render.filepath = "//buddy.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "buddy.blend"), compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(out / "buddy.blend"), use_scripts=False)
    scene = bpy.context.scene
    scene.cycles.samples = 5
    scene.cycles.max_bounces = 1
    for i, key in enumerate(config["wardrobe"]):
        scene.frame_set(i * PER_THEME + 13)
        camera(scene, 236, 400, 2.48, 1.08)
        still(scene, out / f"buddy-{key}.png").save(
            out / f"buddy-{key}.webp", quality=91
        )
        for p in config["expressions"]:
            scene.frame_set(i * PER_THEME + p["frame"])
            camera(scene, 252, 252, 1.58, 1.55)
            name = "buddy-" + ("" if i == 0 else key + "-") + p["id"]
            still(scene, out / (name + ".png")).save(out / (name + ".webp"), quality=91)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    export(parser.parse_args().out.resolve())
