"""Articulated Blender source for the first café greeting and glass offer."""

from math import cos, pi, radians

import bpy
from cast import arm_pose
from contract import require
from mathutils import Euler, Matrix, Vector
from shapes import Model
from studio import link

FPS = 24
GREETING = 72
END = 132
SIDES = {-1: ".R", 1: ".L"}


def joints(lan, side):
    shoulder, elbow, wrist, _, _ = arm_pose(lan, side)
    if lan and side == -1:
        elbow = (-0.285, -0.056, 0.792)
        wrist = (-0.235, -0.285, 0.852)
    return shoulder, elbow, wrist


def armature(group, lan):
    data = bpy.data.armatures.new("Café")
    rig = link(group, "Lan" if lan else "Alex", data, (0, 0, 0))
    rig.show_in_front = True
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, a, b, parent=None):
        item = data.edit_bones.new(name)
        item.head, item.tail = a, b
        if parent:
            item.parent = data.edit_bones[parent]

    bone("Root", (0, 0, 0), (0, 0, 0.19))
    bone("Spine", (0, 0, 0.63), (0, 0, 1.12), "Root")
    bone("Head", (0, 0, 1.151), (0, 0, 1.434), "Spine")
    for side, suffix in SIDES.items():
        a, b, c = joints(lan, side)
        bone("Upper" + suffix, a, b, "Spine")
        bone("Forearm" + suffix, b, c, "Upper" + suffix)
        bone("Hand" + suffix, c, Vector(c) + Vector((0, -0.087, 0)), "Forearm" + suffix)
        x = 0.109 * side
        bone("Leg" + suffix, (x, 0, 0.65), (x, 0, 0.11), "Root")
        bone("Foot" + suffix, (x, 0, 0.11), (x, -0.16, 0.052), "Leg" + suffix)
    bpy.ops.object.mode_set(mode="OBJECT")
    rig.select_set(False)
    return rig


def attach(obj, rig, name):
    bone = rig.data.bones[name]
    obj.parent = rig
    obj.parent_type = "BONE"
    obj.parent_bone = name
    obj.matrix_parent_inverse = (
        bone.matrix_local @ Matrix.Translation((0, bone.length, 0))
    ).inverted()


def hand_with_cup(m, rig, source):
    # A separate serving, without the coaster attached to the table glass.
    cup = bpy.data.collections.new("Handheld coffee")
    for piece in source.objects:
        if not piece.name.startswith("Coaster"):
            cup.objects.link(piece)
    center = Vector((-0.16, -0.357, 0.867))
    held = m.instance(cup, "Serving", center - Vector((0, 0, 0.097)))
    attach(held, rig, "Hand.R")
    start = len(m.group.objects)
    skin = "E8A073"
    m.ball("Palm", (-0.221, -0.324, 0.859), (0.039, 0.058, 0.048), skin)
    for i in range(4):
        z = 0.032 - i * 0.021
        m.curve(
            "Grip",
            [
                center + Vector(d)
                for d in [
                    (-0.063, 0.025, z),
                    (-0.052, -0.012, z),
                    (-0.031, -0.042, z),
                    (-0.003, -0.051, z),
                ]
            ],
            0.011,
            skin,
            [1.28, 1.06, 1, 0.65],
        )
        m.ball(
            "Finger tip",
            center + Vector((-0.003, -0.051, z)),
            (0.008, 0.008, 0.009),
            skin,
            12,
        )
    m.curve(
        "Thumb",
        [(-0.219, -0.305, 0.872), (-0.179, -0.303, 0.898), (-0.141, -0.314, 0.902)],
        0.016,
        skin,
        [1.5, 1, 0.7],
    )
    for obj in list(m.group.objects)[start:]:
        attach(obj, rig, "Hand.R")
    return held


def rig_character(group, lan, glass):
    rig = armature(group, lan)
    m = Model(group)
    eyes = []
    for obj in list(group.objects):
        if obj == rig:
            continue
        kind = obj.name.split(".")[0]
        if obj.get("head_part"):
            if kind in ("Eyes", "Light"):
                eyes.append(obj)
            name = "Head"
        elif "arm_side" in obj:
            side = obj["arm_side"]
            # Replace the continuous posed arm with linked tapered segments.
            if kind == "Arm" or (lan and side == -1):
                group.objects.unlink(obj)
                continue
            name = (
                "Upper" if kind in ("Sleeve", "Shoulder", "Sleeve hem") else "Hand"
            ) + SIDES[side]
        elif kind in ("Trouser leg", "Cuff", "Heel", "Sole", "Shoes", "Laces"):
            name = ("Leg" if kind in ("Trouser leg", "Cuff") else "Foot") + SIDES[
                1 if obj.location.x > 0 else -1
            ]
        else:
            name = "Spine"
        attach(obj, rig, name)
    skin = "E8A073" if lan else "F5B27D"
    for side, suffix in SIDES.items():
        a, b, c = map(Vector, joints(lan, side))
        if lan and side == -1:
            cuff = a.lerp(b, 0.75)
            for part in (
                m.rod("Sleeve", a, cuff, 0.087, "FFA437"),
                m.ball("Shoulder", a, (0.087,) * 3, "FFA437"),
                m.rod("Sleeve hem", cuff, a.lerp(b, 0.88), 0.088, "FFF0CA"),
            ):
                attach(part, rig, "Upper" + suffix)
        attach(m.rod("Upper arm", a, b, 0.057, skin), rig, "Upper" + suffix)
        attach(m.ball("Elbow", b, (0.057,) * 3, skin), rig, "Forearm" + suffix)
        attach(
            m.curve("Forearm", [b, b.lerp(c, 0.43), c], 0.057, skin, [1, 0.99, 0.75]),
            rig,
            "Forearm" + suffix,
        )
        attach(m.ball("Wrist", c, (0.043,) * 3, skin), rig, "Hand" + suffix)
    held = hand_with_cup(m, rig, glass) if lan else None
    mouth = next(o for o in group.objects if o.name.split(".")[0] == "Smile")
    center = mouth.matrix_basis @ Vector((0, -0.17, -0.116))
    opening = m.ball("Voice", center, (0.036, 0.009, 0.024), "702A2A")
    opening.rotation_euler = mouth.rotation_euler
    attach(opening, rig, "Head")
    animate(rig, lan, eyes, opening)
    return rig, held


def ease(frame, start, stop):
    t = max(0, min(1, (frame - start) / (stop - start)))
    return (1 - cos(pi * t)) * 0.5


def pulse(frame, start, peak, end):
    return ease(frame, start, peak) - ease(frame, peak, end)


def rotate(pose, frame, x=0, y=0, z=0):
    basis = pose.bone.matrix_local.to_3x3()
    rot = Euler(tuple(map(radians, (x, y, z)))).to_matrix()
    pose.rotation_quaternion = (basis.transposed() @ rot @ basis).to_quaternion()
    pose.keyframe_insert("rotation_quaternion", frame=frame, group=pose.name)


def animate(rig, lan, eyes, opening):
    bones = rig.pose.bones
    suffix = ".L" if lan else ".R"
    sign = 1 if lan else -1
    centers = [e.location.copy() for e in eyes]
    for f in range(1, END + 1):
        # Two independent turns with a small response nod, then a separate offer.
        t = f - (32 if lan else 0)
        lift = ease(t, 1, 10) - ease(t, 27, 39)
        sweep = lift * cos((t - 10) * pi / 6.5)
        nod = pulse(f, 7 if lan else 40, 15 if lan else 48, 24 if lan else 59)
        offer = ease(f, 76, 96) - ease(f, 109, 130)
        rotate(
            bones["Head"],
            f,
            x=8 * nod + offer * (6 if lan else 12) - 3 * lift,
            y=sign * (4 * lift + 3 * nod),
            z=sign * (3 * lift - 5 * offer),
        )
        rotate(bones["Upper" + suffix], f, x=12 * (1 - lift), y=sign * -8 * (1 - lift))
        rotate(
            bones["Forearm" + suffix],
            f,
            x=145 * (1 - lift),
            y=sign * (15 * sweep + 24 * (1 - lift)),
        )
        rotate(bones["Hand" + suffix], f, y=sign * 9 * sweep)
        if lan:
            # Wrist counter-rotation keeps the drink level in world space.
            raise_arm = -79 * offer
            bend = 79 * offer
            rotate(bones["Upper.R"], f, x=raise_arm)
            rotate(bones["Forearm.R"], f, x=bend)
            rotate(bones["Hand.R"], f, x=-raise_arm - bend)
        blink = max(
            pulse(f, b - 2, b, b + 3)
            for b in ([15, 64, 95, 127] if lan else [30, 51, 85, 114])
        )
        for eye, center in zip(eyes, centers):
            eye.scale.z = 1 - 0.93 * blink
            if eye.name.startswith("Light"):
                eye.scale.x = eye.scale.y = 1 - 0.96 * blink
                eye.location.z = center.z - 0.008 * blink
                eye.keyframe_insert("location", frame=f)
            eye.keyframe_insert("scale", frame=f)
        talk = max(
            pulse(t, b - 3, b, b + 4) for b in ([12, 21] if lan else [10, 18, 26])
        )
        opening.scale = (0.08 + 0.92 * talk, 0.1 + 0.9 * talk, 0.05 + 0.95 * talk)
        opening.keyframe_insert("scale", frame=f)
    rig.animation_data.action.name = rig.name + " • Greeting and offer"


def setup(scene, layers):
    for actor, lan in [("co_lan", True), ("alex", False)]:
        instance = scene.objects[actor]
        group = instance.instance_collection
        layers["active"].children.link(group)
        bpy.context.view_layer.update()
        rig, held = rig_character(group, lan, bpy.data.collections["prop_caphe_suada"])
        layers["active"].children.unlink(group)
        rig["character_id"] = actor
        if held:
            require(held.parent == rig, "detached cup")
    scene.frame_start, scene.frame_end = 1, END
    scene.render.fps = FPS
    for name, f in [("Alex", 1), ("Cô Lan", 33), ("Mời cà phê", GREETING + 1)]:
        scene.timeline_markers.new(name, frame=f)
    scene.frame_set(1)
