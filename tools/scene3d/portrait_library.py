"""Shared offline pose catalogue. Preserve each actor's bind measurements."""

import argparse
from math import radians
from pathlib import Path

import bpy
from articulation import fabric_and_hair
from closeup import expression, face_keys, role
from contract import SOURCE, number, read, require
from ensemble import camera, setup
from gestures import rotate
from people import LOOKS, build_person, catalog
from rig import SIDES, attach
from shapes import Model

SOURCE_FILE = SOURCE / "cast-v1/studio.json"


def settings(path=SOURCE_FILE):
    data = read(path)
    poses = data["expressions"]
    require(
        data["version"] == 1
        and [p["id"] for p in poses]
        == ["rest", "smile", "curious", "surprise", "focus", "blink"],
        "expressions",
    )
    for i, p in enumerate(poses):
        require(
            p["frame"] == 1 + 12 * i
            and type(p["mood"]) is int
            and 0 <= p["mood"] <= 30,
            "pose timing or Mood",
        )
        for key in ("look", "blink", "smile", "tilt", "pitch"):
            value = p[key]
            require(
                number(value)
                and (
                    -15 <= value <= 15 if key in ("tilt", "pitch") else 0 <= value <= 1
                ),
                "pose value",
            )
    outfits = read(LOOKS)["outfits"]
    require(set(data["wardrobe"]) == {"signature", "sport", "marine"}, "wardrobe")
    for key, item in data["wardrobe"].items():
        require(
            item["preset"] is None
            if key == "signature"
            else item["preset"] == key and key in outfits,
            "outfit",
        )
        require(
            set(item["buddy"]) == {"Hair", "Hat", "Glasses", "Top", "Pants", "Shoes"}
            and all(type(v) is int and 0 <= v <= 2 for v in item["buddy"].values()),
            "closet",
        )
    return data


def tailor(group, rig, b):
    m = Model(group)
    start = len(group.objects)
    w = b.width * 0.79
    if b.look["outfit"] == "marine":
        for side in (-1, 1):
            m.curve(
                "Neckerchief",
                [
                    (side * 0.055, -w * 0.76, b.shoulder + 0.003),
                    (side * 0.041, -w, b.shoulder - 0.019),
                    (0, -w * 1.113, b.shoulder - 0.064),
                    (side * 0.017, -w * 1.112, b.shoulder - 0.098),
                ],
                0.009,
                "D75A40",
                [0.51, 0.88, 1.05, 0.52],
            )
        m.ball(
            "Knot", (0, -w * 1.144, b.shoulder - 0.065), (0.012, 0.011, 0.013), "F2AE49"
        )
    if b.look["outfit"] == "sport":
        for side in (-1, 1):
            m.curve(
                "Track trim",
                [
                    (side * 0.022, -w * 1.05, b.shoulder - 0.072),
                    (side * 0.057, -w * 0.915, b.shoulder - 0.052),
                    (side * 0.078, -w * 0.755, b.shoulder - 0.031),
                ],
                0.005,
                "FFF1CE",
            )
    for obj in list(group.objects)[start:]:
        attach(obj, rig, "Spine")
    for obj in group.objects:
        if role(obj) == "Collar":
            obj.rotation_euler.x = -0.56
            obj.scale = (0.97, 0.49, 0.97)
            obj.location.y -= 0.003
            obj.location.z -= 0.002


def prepare_portrait(group, rig, b):
    fabric_and_hair(group, b, walking=False)
    tailor(group, rig, b)
    age = b.person["age"]
    # Preserve more cheek fullness for small children, soften the brow in silver hair.
    for obj in group.objects:
        if role(obj) == "Cheeks" and age < 18:
            for v in obj.data.vertices:
                v.co.x *= (
                    1
                    + (0.105 if age < 6 else 0.066 if age < 12 else 0.023)
                    * max(0, -v.co.z / b.r - 0.37)
                    / 0.63
                )
        if role(obj) == "Brow" and age >= 65:
            obj.active_material = obj.active_material.copy()
            obj.active_material.node_tree.nodes["Principled BSDF"].inputs[
                "Base Color"
            ].default_value = (0.237, 0.19, 0.171, 1)
        if role(obj) == "Finger":
            obj.data.shape_keys.key_blocks["Curl"].value = 0.31 + 0.132 * obj["digit"]
    for side, suffix in SIDES.items():
        rotate(rig.pose.bones["Upper" + suffix], 1, y=side * 6)
        rotate(rig.pose.bones["Forearm" + suffix], 1, x=-7, y=-side * 4)
        rotate(rig.pose.bones["Hand" + suffix], 1, z=side * 58)
        rotate(rig.pose.bones["Grip" + suffix], 1, x=14)
        rotate(rig.pose.bones["Thumb" + suffix], 1, x=44)


def pose_library(group, rig, b, poses):
    prepare_portrait(group, rig, b)
    controls = face_keys(group, b)
    mouth = Model(group).ball(
        "Round mouth",
        (0, -0.75 * b.r, 1 - 1.605 * b.r),
        (0.074 * b.rx, 0.021 * b.r, 0.094 * b.r),
        "70363A",
    )
    attach(mouth, rig, "Head")
    for p in poses:
        f = p["frame"]
        surprise = p["id"] == "surprise"
        curious = p["id"] == "curious"
        rotate(rig.pose.bones["Head"], f, x=p["pitch"], y=p["tilt"])
        expression(controls, b, 0, f, p["look"], p["smile"], p["blink"])
        mouth.scale = (1 if surprise else 0,) * 3
        mouth.keyframe_insert("scale", frame=f)
        for obj, part, center, size in controls:
            if part == "Smile" and surprise:
                obj.scale = (0,) * 3
            if part == "Brow":
                right = obj.data.splines[0].bezier_points[1].co.x > 0
                lift = (
                    0.097
                    if surprise
                    else (0.091 if right else -0.023)
                    if curious
                    else -0.022 * p["look"]
                )
                obj.location.z += b.r * lift
            if part in ("Eyes", "Light", "Spark", "Lid") and surprise:
                obj.scale.z *= 1.14
                obj.scale.x *= 1.065
            for channel in ("location", "scale"):
                obj.keyframe_insert(channel, frame=f)
    # This is a selector, not an interpolated performance.
    for obj in group.objects:
        if obj.animation_data and obj.animation_data.action:
            for curve in obj.animation_data.action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation = "CONSTANT"
    rig.animation_data.action.name = rig.name + " • Expressions"
    group["rigVersion"] = "full-body-v1"


def markers(scene, poses):
    scene.timeline_markers.clear()
    scene.frame_end = poses[-1]["frame"]
    for p in poses:
        scene.timeline_markers.new(p["label"], frame=p["frame"])


def build(theme, config, performance=None):
    scene = setup()
    scene.name = "Easy Viet • " + config["wardrobe"][theme]["label"]
    poses = config["expressions"]
    markers(scene, poses)
    bodies = catalog(config["wardrobe"][theme]["preset"])
    for i, (key, b) in enumerate(bodies.items()):
        group = build_person(
            scene,
            b,
            performance=performance or (lambda g, r, b: pose_library(g, r, b, poses)),
        )
        group["theme"] = theme
        item = Model(scene.collection).instance(
            group, key, ((i - (len(bodies) - 1) / 2) * 0.86, 0, 0)
        )
        item.rotation_euler.z = radians(6)
        edit = bpy.data.scenes.new("Edit • " + b.person["name"])
        edit.collection.children.link(group)
        markers(edit, poses)
        edit.unit_settings.system = "METRIC"
    camera(scene, 3344, 720, 9.58, 0.924)
    scene.frame_set(poses[1]["frame"])
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
            area.spaces.active.shading.color_type = "MATERIAL"
    return scene


def save(out, theme):
    config = settings()
    require(theme in config["wardrobe"], "unknown wardrobe")
    out.mkdir(parents=True, exist_ok=True)
    scene = build(theme, config)
    scene.render.filepath = "//" + theme + ".png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / (theme + ".blend")), compress=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("themes", nargs="*")
    args = parser.parse_args()
    for theme in args.themes or settings()["wardrobe"]:
        save(args.out.resolve(), theme)
