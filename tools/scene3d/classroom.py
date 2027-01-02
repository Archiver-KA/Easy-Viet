"""Metric classroom, a registered orthographic shot and three offline render groups."""

import argparse
from functools import partial
from math import pi, radians
from pathlib import Path

import bpy
from articulation import move_root, sit_offset
from classroom_set import (
    CLAY,
    CREAM,
    MAPLE,
    TEAL,
    WOOD,
    foreground,
    pencil_pot,
    shell,
)
from contract import BAND, LAYERS, STUDIO, read, require, vector
from ensemble import camera, setup
from gestures import ease, rotate
from interaction_props import read_book as book_model
from interaction_study import perform
from interactions import FRAMES, Grip, Pose, desk, down, read_book, rx, rz
from mathutils import Vector as V
from people import build_person, catalog
from rig import SIDES
from shapes import Model
from studio import link


def plan():
    p = read(STUDIO / "classroom.json")
    require(
        (p["frames"], p["fps"], p["stride"]) == (FRAMES, 24, 2)
        and p["poster"] in range(1, FRAMES + 1, 2),
        "timing",
    )
    require(
        set(p["actors"]) == {"nhi", "nam", "vy"}
        and all(vector(a["at"]) for a in p["actors"].values()),
        "placement",
    )
    require(
        list(p["travelPx"]) == list(LAYERS) and p["travelPx"]["static"] == [0, 0],
        "layers",
    )
    return p


def performance(b, f):
    key = b.person["id"]
    if key == "nhi":
        return read_book(b, f)
    if key == "nam":
        pose = read_book(b, 48)
        lift = ease(f, 7, 26) - ease(f, 36, 48)
        g = pose.hands[1]
        target = V((0.194, -0.143, b.shoulder + 0.194))
        pose.hands[1] = Grip(
            g.wrist.lerp(target, lift),
            g.rot.slerp(rz(-0.25) @ rx(-pi + 0.15), lift),
            0.61 - 0.48 * lift,
            58 - 34 * lift,
            0.63 - 0.58 * lift,
        )
        pose.look = 0.65 - 0.96 * ease(f, 1, 16) + 0.96 * ease(f, 38, 48)
        pose.turn = -13 + 7 * ease(f, 1, 20)
        return pose
    offer = ease(f, 2, 22) - ease(f, 34, 48)
    point = Grip(
        V(
            (
                -0.197 - 0.11 * offer,
                -0.113 + 0.111 * offer,
                b.shoulder - 0.114 + 0.187 * offer,
            )
        ),
        rz(-1.36) @ down(0.2 - 0.64 * offer),
        0.86,
        54,
        0.12,
    )
    other = Grip(
        V((0.083, -0.122, b.shoulder - 0.163)), rz(-0.36) @ down(0.645), 0.86, 61, 0.74
    )
    return Pose({-1: point, 1: other}, {}, 0.22 + 0.28 * offer, -8 + 11 * offer)


def animate(group, rig, b, poses):
    perform(group, rig, b, "classroom", poses, 0)
    if b.person["id"] != "vy":
        bones = rig.pose.bones
        move_root(bones["Root"], 1, sit_offset(b))
        for suffix in SIDES.values():
            rotate(bones["Leg" + suffix], 1, x=-85)
            rotate(bones["Shin" + suffix], 1, x=85)


def station(m, b, poses, at, yaw):
    key = b.person["id"]
    start = len(m.group.objects)
    h = b.height
    z = desk(b)
    seat = b.waist - 0.105
    floor = -sit_offset(b).z
    for s in (-1, 1):
        for t in (-1, 1):
            m.rod(
                "Desk leg",
                (s * 0.274, -0.202 + t * 0.120, z - 0.027),
                (s * 0.286, -0.202 + t * 0.129, floor),
                0.016,
                WOOD,
            )
            m.rod(
                "Chair leg",
                (s * 0.123, t * 0.105, seat - 0.01),
                (s * 0.136, t * 0.12, floor),
                0.015,
                WOOD,
            )
        m.rod(
            "Back",
            (s * 0.121, 0.104, seat),
            (s * 0.121, 0.134, seat + 0.233),
            0.013,
            WOOD,
        )
    m.box("Desk", (0, -0.217, z - 0.018), (0.649, 0.322, 0.032), MAPLE, 0.014)
    m.box("Apron rail", (0, -0.344, z - 0.057), (0.563, 0.029, 0.071), WOOD, 0.01)
    m.box("Seat", (0, 0, seat - 0.014), (0.301, 0.272, 0.028), TEAL, 0.012)
    m.box(
        "Backrest", (0, 0.133, seat + 0.197), (0.303, 0.033, 0.089), TEAL, 0.013
    ).rotation_euler.x = -0.104
    m.box("Mat", (0, -0.224, z - 0.001), (0.4, 0.239, 0.002), CREAM, 0)
    pencil_pot(m, 0.246, -0.292, z)
    m.rod(
        "Pencil", (-0.167, -0.180, z + 0.006), (-0.14, -0.292, z + 0.006), 0.006, CLAY
    )
    if key == "nhi":
        m.box(
            "Satchel",
            (-0.194, 0.046, floor + 0.119),
            (0.122, 0.197, 0.224),
            CLAY,
            0.048,
        )
        m.box(
            "Pouch",
            (-0.258, 0.046, floor + 0.091),
            (0.048, 0.163, 0.125),
            "EFA438",
            0.023,
        )
        m.box(
            "Buckle", (-0.284, 0.046, floor + 0.124), (0.01, 0.038, 0.04), CREAM, 0.004
        )
        m.curve(
            "Handle",
            [
                (-0.19, 0.046 + dy, floor + 0.212 + dz)
                for dy, dz in [(-0.042, 0), (-0.029, 0.04), (0.029, 0.04), (0.042, 0)]
            ],
            0.008,
            WOOD,
        )
    book_model(m, z)
    cover = m.group.objects[-1]
    for f, pose in enumerate(poses, 1):
        cover.location, cover.rotation_quaternion = pose.props["Cover"]
        for prop in ("location", "rotation_quaternion"):
            cover.keyframe_insert(prop, frame=f)
    pivot = link(m.group, "Desk." + key, None, V(at) + sit_offset(b) * h)
    pivot.rotation_euler.z = yaw
    pivot.scale = (h,) * 3
    for obj in list(m.group.objects)[start:-1]:
        if obj.parent is None:
            obj.parent = pivot


def build(p):
    scene = setup()
    scene.name = "Lớp học mùa nắng"
    scene.frame_end = p["frames"]
    scene.timeline_markers.clear()
    for frame, name in [
        (1, "Vào lớp"),
        (13, "Nam giơ tay"),
        (23, "Nhi mở sách"),
        (39, "Đọc sách"),
    ]:
        scene.timeline_markers.new(name, frame=frame)
    groups = {}
    for name in LAYERS:
        group = bpy.data.collections.new(name)
        scene.collection.children.link(group)
        groups[name] = group
    shell(Model(groups["static"]))
    foreground(Model(groups["front"]))
    cast = catalog()
    active = Model(groups["active"])
    for key, spec in p["actors"].items():
        b = cast[key]
        poses = [performance(b, f) for f in range(1, FRAMES + 1)]
        at = spec["at"]
        yaw = radians(spec["yaw"])
        actor = build_person(scene, b, performance=partial(animate, poses=poses))
        active.instance(actor, key, at, yaw=yaw)
        if key != "vy":
            station(active, b, poses, at, yaw)
        else:
            baton = link(active.group, "Pointer", None, (0, 0, 0))
            baton.rotation_mode = "QUATERNION"
            active.rod(
                "Pointer shaft", (0, 0, -0.069), (0, 0, 0.747), 0.009, WOOD
            ).parent = baton
            active.ball("Tip", (0, 0, 0.747), (0.023,) * 3, CLAY).parent = baton
            for f, pose in enumerate(poses, 1):
                g = pose.hands[-1]
                base = (
                    V(at)
                    + rz(yaw) @ (g.wrist + g.rot @ V((0, -0.018, -0.039))) * b.height
                )
                baton.location = base
                baton.rotation_quaternion = (
                    V((-0.17, 1.426, 1.65 + 0.16 * ease(f, 2, 22))) - base
                ).to_track_quat("Z", "Y")
                baton.keyframe_insert("location", frame=f)
                baton.keyframe_insert("rotation_quaternion", frame=f)
        edit = bpy.data.scenes.new("Edit • " + b.person["name"])
        edit.collection.children.link(actor)
        edit.frame_end = FRAMES
    cam = p["camera"]
    camera(scene, BAND[0] * 2, BAND[1] * 2, cam["span"], cam["target"][2], cam["pitch"])
    ob = scene.camera
    ob.rotation_euler.z = radians(cam["yaw"])
    ob.location = V(cam["target"]) + ob.rotation_euler.to_matrix() @ V((0, 0, 12))
    lights = [o for o in scene.objects if o.type == "LIGHT"]
    for lamp in lights:
        lamp.data.energy = 0
    for lamp, (at, watts, size, tint) in zip(
        lights,
        [
            ((-1.52, -1.35, 3.6), 420, 2.3, (1, 0.81, 0.58)),
            ((3, -3, 4.9), 560, 4.6, (1, 0.93, 0.88)),
            ((1.6, 0.82, 4.3), 270, 2.4, (1, 0.85, 0.66)),
        ],
    ):
        lamp.location = at
        lamp.rotation_euler = (
            (V((0, 0, 0.65)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )
        lamp.data.energy = watts
        lamp.data.size = size
        lamp.data.color = tint
    scene.world.color = (0.51, 0.55, 0.59)
    scene.view_settings.exposure = -0.89
    scene.cycles.max_bounces = 3
    scene.render.film_transparent = False
    scene.render.filepath = "//classroom.png"
    scene.frame_set(p["poster"])
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
            area.spaces.active.shading.color_type = "MATERIAL"
    return scene


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    scene = build(plan())
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "classroom.blend"), compress=True)
    if args.draft:
        scene.cycles.samples = 3
        scene.render.resolution_percentage = 50
        scene.render.filepath = str(out / "draft.png")
        bpy.ops.render.render(write_still=True)
