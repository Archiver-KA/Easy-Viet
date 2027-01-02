"""Build and inspect the 11 full-body assets in one portable Blender file."""

import argparse
import csv
from math import radians
from pathlib import Path

import bpy
from articulation import END, GRIP, SIT, STEPS, cup_center, gait, travel
from contract import require
from ensemble import camera, setup
from mathutils import Vector
from people import build_person, catalog
from rig import SIDES
from shapes import Model
from studio_motion import tea_set


def set_cut(prop):
    # Key both sides of the cut. Interpolated visibility can switch halfway.
    for f, hidden in [(1, True), (SIT - 1, True), (SIT, False)]:
        prop.hide_render = prop.hide_viewport = hidden
        for attr in ("hide_render", "hide_viewport"):
            prop.keyframe_insert(attr, frame=f)
    for curve in prop.animation_data.action.fcurves:
        for point in curve.keyframe_points:
            point.interpolation = "CONSTANT"


def library(out):
    scene = setup()
    scene.name = "Easy Viet • Full body"
    scene.frame_end = END
    scene.timeline_markers.clear()
    for label, frame in [
        ("Bước đi", 1),
        ("Kết thúc bước", STEPS + 1),
        ("Ngồi", SIT),
        ("Nâng cốc", 85),
        ("Đặt cốc", END),
    ]:
        scene.timeline_markers.new(label, frame=frame)
    cast = catalog()
    m = Model(scene.collection)
    actors = {}
    for i, (key, b) in enumerate(cast.items()):
        group = build_person(scene, b, articulated=True)
        group["rigVersion"] = "full-body-v1"
        actor = m.instance(
            group, key, ((i - (len(cast) - 1) / 2) * 1.45 - 0.4, 0, 0), yaw=radians(45)
        )
        actors[key] = actor
        edit = bpy.data.scenes.new("Edit • " + b.person["name"])
        edit.collection.children.link(group)
        edit.frame_end = END
        edit.render.fps = 24
        edit.unit_settings.system = "METRIC"
    for k, b in cast.items():
        actor = actors[k]
        group = bpy.data.collections.new("Tea." + k)
        tea_set(scene, Model(group), b, actor)
        prop = m.instance(group, "Set." + k, actor.location, yaw=actor.rotation_euler.z)
        set_cut(prop)
    camera(scene, 4840, 612, 1.45 * len(cast) + 0.47, 0.89)
    scene.frame_set(13)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
            area.spaces.active.shading.color_type = "MATERIAL"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "full-body.blend"), compress=True)


def verify(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), use_scripts=False)
    scene = bpy.context.scene
    cast = catalog()
    stats = {k: {"stance": 0, "shoe": 0, "grip": 0, "links": 0} for k in cast}
    planted = {}
    for f in range(1, END + 1):
        scene.frame_set(f)
        for k, b in cast.items():
            stats_k = stats[k]

            def record(name, value, stats_k=stats_k):
                stats_k[name] = max(stats_k[name], abs(value) * 1000)

            actor = scene.objects[k]
            group = actor.instance_collection
            rig = group.objects["Rig." + k]
            pose = rig.pose.bones
            require(len(pose) == 19, k + " wrong rig")
            require(
                scene.objects["Set." + k].hide_render == (f < SIT)
                and scene.objects["Set." + k].hide_viewport == (f < SIT),
                f"{k} set visibility at {f}",
            )
            if STEPS + 1 < f < SIT:
                continue
            for s, side in SIDES.items():
                foot = pose["Foot" + side]
                for parent, child in [
                    ("Leg", "Shin"),
                    ("Shin", "Foot"),
                    ("Upper", "Forearm"),
                    ("Forearm", "Hand"),
                ]:
                    record(
                        "links",
                        (pose[parent + side].tail - pose[child + side].head).length
                        * b.height,
                    )
                if f < SIT:
                    expected, phase = gait(b, f, s)
                    record("shoe", (foot.head - expected).length * b.height)
                    if phase <= 0.56:
                        key = (k, s)
                        actual = (rig.matrix_world @ foot.head).copy()
                        record(
                            "stance", (actual - planted.setdefault(key, actual)).length
                        )
                        record("stance", (foot.head.z - 0.068) * b.height)
                    else:
                        planted.pop((k, s), None)
                else:
                    record("shoe", (foot.head.z - 0.068) * b.height)
                    cup = cup_center(b, f)
                    palm = pose["Hand" + side].head
                    record(
                        "grip",
                        ((palm - cup) - Vector((s * GRIP, 0.032, 0))).length * b.height,
                    )
                    prop = scene.objects["Set." + k].instance_collection
                    drink = next(
                        o for o in prop.objects if o.name.split(".")[0] == "Drink"
                    )
                    record("grip", (drink.location - cup * b.height).length)
    rows = []
    for k, b in cast.items():
        values = stats[k]
        require(max(values.values()) < 0.1, f"{k} joint or target error in mm {values}")
        rows.append(
            [
                k,
                b.person["age"],
                round(travel(b) * b.height * 100, 2),
                *[round(v, 5) for v in values.values()],
            ]
        )
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(exist_ok=True, parents=True)
    if not args.verify_only:
        library(out)
    rows = verify(out / "full-body.blend")
    with (out / "motion.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "id",
                "age",
                "strideCm",
                "stanceDriftMm",
                "ankleErrorMm",
                "wristAndCupTargetErrorMm",
                "jointGapMm",
            ]
        )
        writer.writerows(rows)
    print("Verified", len(rows), "rigs")
