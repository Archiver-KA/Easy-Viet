"""One shared bakery tray, two actors. All prop coordinates are in metres."""

from math import pi, radians

import bpy
from articulation import fabric_and_hair
from bakery import GREEN, IVORY, OAK, bun, plant, rounded_loaf
from closeup import role
from ensemble import camera, setup
from gestures import ease, pulse, rotate, solve_limb
from mathutils import Matrix, Quaternion, Vector
from people import build_person, catalog
from rig import SIDES
from shapes import Model
from studio import link

END = 72
YAW = radians(54)
HALF = 0.225
THICKNESS = 0.016
TAKE = 32
GIVE = 41
DIRECTIONS = {"vy": 1, "minh": -1}


def origin(d):
    return Vector((-d * 0.55, 0.045, 0))


def tray(f):
    return Vector(
        (
            -0.097 + 0.097 * ease(f, 6, 27) + 0.097 * ease(f, 45, 67),
            -0.109,
            0.996 + 0.041 * ease(f, 7, 29) - 0.045 * ease(f, 45, 67),
        )
    )


def gesture(f, d):
    """Reach, close thumb, briefly share the load, then open before withdrawing."""
    if d == 1:
        return 1 - ease(f, 52, 68), 1 - ease(f, GIVE, 46)
    return ease(f, 5, 21), ease(f, 28, TAKE)


def wrist(f, b, d, s):
    reach, _ = gesture(f, d)
    contact = tray(f) + Vector(
        (-d * (HALF + 0.032 * b.height), d * s * 0.109, -0.024 * b.height)
    )
    waiting = Vector((-d * 0.391, d * s * 0.217 - 0.075, 0.825))
    # Slide parallel to the tray before lowering the free hands.
    slide = ease(f, 45, 52) if d == 1 else 1 - ease(f, 21, 28)
    contact += Vector((-d * 0.081, 0, -0.003)) * slide
    return waiting.lerp(contact, reach)


def face_keys(group, b):
    controls = []
    for obj in group.objects:
        part = role(obj)
        if part not in ("Eyes", "Light", "Spark", "Lid", "Brow", "Smile"):
            continue
        if part in ("Lid", "Smile", "Brow"):
            z = (
                1
                - b.r
                + b.r
                * (b.eye_z if part == "Lid" else -0.613 if part == "Smile" else 0.07)
            )
            offset = Vector((0, 0, z - obj.location.z))
            obj.data.transform(Matrix.Translation(-offset))
            obj.location += offset
        controls.append((obj, part, obj.location.copy(), obj.scale.copy()))
    return controls


def expression(controls, b, d, f, look, smile, blink):
    for obj, part, center, size in controls:
        obj.location = center
        obj.scale = size
        if part in ("Light", "Spark", "Eyes", "Lid"):
            obj.location.z -= b.r * (0.042 * look - 0.012 * smile)
            obj.location.x += b.rx * 0.042 * d * (1 - look)
            opening = (1 - 0.12 * smile) * (1 - 0.96 * blink)
            obj.scale.z *= opening
            if part in ("Light", "Spark"):
                obj.scale.x *= 1 - blink
                obj.scale.y *= 1 - blink
                obj.location.z -= (center.z - (1 - b.r + b.r * b.eye_z)) * (1 - opening)
        elif part == "Smile":
            obj.scale.x = 0.83 + 0.36 * smile
            obj.scale.z = 0.54 + 0.67 * smile
            obj.location.z += b.r * 0.022 * smile
        else:
            side = obj.data.splines[0].bezier_points[1].co.x > 0
            obj.location.z += (
                b.r
                * (0.061 * smile - 0.024 * look - 0.024 * blink)
                * (0.77 if side else 1)
            )
        for p in ("location", "scale"):
            obj.keyframe_insert(p, frame=f)


def perform(group, rig, b):
    d = DIRECTIONS[b.person["id"]]
    fabric_and_hair(group, b, walking=False)
    for o in group.objects:
        if role(o) == "Collar":
            o.rotation_euler.x = -0.56
            o.scale = (0.97, 0.49, 0.97)
            o.location.y -= 0.003
            o.location.z -= 0.002
    controls = face_keys(group, b)
    fingers = [o for o in group.objects if role(o) == "Finger"]
    bones = rig.pose.bones
    local = Matrix.Rotation(-d * YAW, 3, "Z")
    for f in range(1, END + 1):
        reach, hold = gesture(f, d)
        delay = 0 if d == 1 else 4
        look = pulse(f, 5 + delay, 27 + delay, 54 + delay)
        smile = 0.2 + 0.36 * pulse(f, 1, 10, 25) + 0.8 * ease(f, 34 + delay, 55 + delay)
        blink = max(
            pulse(f, t - 2, t, t + 3) for t in ((15, 48) if d == 1 else (9, 56))
        )
        nod = pulse(f, 46 + delay, 52 + delay, 60 + delay)
        rotate(
            bones["Head"],
            f,
            x=10 * look + 6 * nod - 2 * d,
            y=d * (1.3 + 2 * smile),
            z=d * (5 - 14 * look),
        )
        expression(controls, b, d, f, look, smile, blink)
        for s, suffix in SIDES.items():
            target = (local @ (wrist(f, b, d, s) - origin(d))) / b.height
            q = Quaternion((0, 0, 1), d * (pi / 2 - YAW)) @ Quaternion(
                (1, 0, 0), -pi / 2 + 1.17 * (1 - reach)
            )
            solve_limb(
                bones,
                suffix,
                target,
                Vector((s * 0.51, 0.26, -1)),
                f,
                ("Upper", "Forearm", "Hand"),
                q,
            )
            rotate(
                bones["Thumb" + suffix], f, x=-10 * (reach - hold) + 41 * (1 - reach)
            )
            rotate(bones["Grip" + suffix], f, x=18 * (1 - reach))
        for finger in fingers:
            curl = finger.data.shape_keys.key_blocks["Curl"]
            i = finger["digit"]
            curl.value = (1 - reach) * (0.54 + 0.13 * i) + 0.05 * hold
            curl.keyframe_insert("value", frame=f)
    rig.animation_data.action.name = rig.name + " • Bakery"
    group["rigVersion"] = "full-body-v1"


def serving(m):
    start = len(m.group.objects)
    board = m.box(
        "Bamboo", (0, 0, THICKNESS / 2), (2 * HALF, 0.337, THICKNESS), OAK, 0.007
    )
    m.box("Linen", (0, 0, THICKNESS + 0.001), (0.334, 0.302, 0.002), IVORY, 0.0009)
    for side in (-1, 1):
        m.box("Hem", (0, 0.138 * side, 0.0183), (0.332, 0.004, 0.0006), "C7774B", 0)
        m.box("Lip", (0, 0.163 * side, 0.022), (0.434, 0.01, 0.014), "A56036", 0.004)
    rounded_loaf(m, 0, 0.077, 0.018, 0.238)
    for i in (-1, 1):
        first = len(m.group.objects)
        bun(m, i * 0.081, -0.049, 0.026, i == 1)
        for ob in list(m.group.objects)[first:]:
            center = Vector((i * 0.081, -0.049, 0.018))
            ob.location = center + (ob.location - center) * 0.78
            ob.scale = (0.78,) * 3

    pieces = list(m.group.objects)[start:]
    parent = link(m.group, "Tray", None, (0, 0, 0))
    parent.empty_display_size = 0.062
    for obj in pieces:
        obj.parent = parent
    for f in range(1, END + 1):
        parent.location = tray(f)
        parent.keyframe_insert("location", frame=f)
    return board


def room(m):
    for i in range(15):
        m.box(
            "Floor",
            (0, (i - 9) * 0.245, -0.018),
            (5, 0.244, 0.036),
            ("F9E4C8", "F5DCBC")[i % 2],
            0.002,
        )
    m.box("Limewash", (0, 1.35, 1.4), (5, 0.11, 2.8), "E1E9BE")
    for depth, r, color in [(1.27, 0.954, GREEN), (1.23, 0.92, "91AC68")]:
        m.box("Arch", (0, depth, 0.66), (2 * r, 0.048, 1.32), color, 0)
        m.cyl(
            "Arch top", (0, depth + 0.007, 1.32), r, 0.048, color, n=72
        ).rotation_euler.x = pi / 2
    m.box("Bread counter", (0, 1, 0.385), (3.9, 0.47, 0.77), GREEN)
    m.box("Stone", (0, 1, 0.792), (3.96, 0.514, 0.044), IVORY)
    for i in range(-18, 19):
        m.box("Batten", (i * 0.102, 0.76, 0.363), (0.073, 0.039, 0.72), "769252")
    for side in (-1, 1):
        plant(m, side * 1.043, 1, 0.814, 0.131)
        for j in range(3):
            rounded_loaf(m, side * (0.383 + j * 0.188), 0.91, 0.814, 0.181)
    m.box("Oak shelf", (0, 1.083, 0.97), (1.52, 0.216, 0.036), OAK)
    for side in (-1, 1):
        for j in range(2):
            rounded_loaf(m, side * (0.139 + j * 0.265), 1.055, 0.989, 0.228)
        for k in range(3):
            m.cyl("Dish", (side * 0.627, 1.062, 0.998 + k * 0.022), 0.095, 0.021, IVORY)
    m.cyl(
        "Medallion", (0, 1.198, 1.404), 0.218, 0.042, GREEN, n=64
    ).rotation_euler.x = pi / 2
    for x in (-0.895, 0.895):
        m.rod("Cord", (x, 0.762, 1.553), (x, 0.762, 2.7), 0.005, "80562D")
        m.lathe(
            "Brass shade",
            (x, 0.762, 1.534),
            [
                (0, 0.119),
                (0.026, 0.117),
                (0.099, 0.052),
                (0.106, 0.022),
                (0.145, 0.018),
            ],
            "EEAC4F",
        )
        orb = m.ball("Bulb", (x, 0.762, 1.534), (0.073,) * 3, "FFE8A8")
        shader = orb.active_material.node_tree.nodes["Principled BSDF"]
        shader.inputs["Emission Color"].default_value = (1, 0.67, 0.22, 1)
        shader.inputs["Emission Strength"].default_value = 3
    for side in (-1, 1):
        for j in range(3):
            m.ball(
                "Wheat",
                (side * 0.047, 1.16, 1.346 + j * 0.063),
                (0.025, 0.015, 0.056),
                IVORY,
            ).rotation_euler.y = side * 0.81
    m.ball("Wheat", (0, 1.16, 1.536), (0.026, 0.015, 0.057), IVORY)
    m.rod("Stalk", (0, 1.16, 1.259), (0, 1.16, 1.522), 0.008, IVORY)


def build():
    scene = setup()
    scene.name = "Bánh mì • Vy & Minh"
    scene.frame_end = END
    scene.timeline_markers.clear()
    for f, name in [
        (1, "Mời bánh"),
        (TAKE, "Minh đỡ khay"),
        (GIVE, "Vy buông tay"),
        (57, "Cảm ơn"),
    ]:
        scene.timeline_markers.new(name, frame=f)
    m = Model(scene.collection)
    for key, d in DIRECTIONS.items():
        b = catalog("baker" if key == "vy" else None)[key]
        group = build_person(scene, b, performance=perform)
        m.instance(group, key, origin(d), yaw=d * YAW)
        edit = bpy.data.scenes.new("Edit • " + b.person["name"])
        edit.collection.children.link(group)
        edit.frame_end = END
        edit.render.fps = 24
    serving(m)
    room(m)
    scene.render.film_transparent = False
    scene.view_settings.exposure = -0.61
    camera(scene, 1200, 900, 2.15, 1.167, 13)
    scene.frame_set(37)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
            area.spaces.active.shading.color_type = "MATERIAL"
    return scene
