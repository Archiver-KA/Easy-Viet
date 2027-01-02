"""Stage two fitted cast members in a standalone bakery proportion study."""

import argparse
from math import cos, pi, sin
from pathlib import Path

import bpy
from ensemble import add, setup
from gestures import reach
from mathutils import Matrix, Quaternion, Vector
from people import catalog
from rig import SIDES, attach
from shapes import Model

IVORY = "FFF3D9"
GREEN = "587747"
OAK = "C58953"
GOLD = "EBAC51"
DARK = "64402E"
SAGE = "ADC27A"
CREAM = "FADBA8"
DISPLAY = 0.97


def rounded_loaf(m, x, y, z, length=0.26):
    r = length * 0.5
    h = length * 0.178
    m.ball("Bánh mì", (x, y, z + h), (r, h * 1.26, h), "DC7F2C", 24)
    for i in (-1, 0, 1):
        cut = m.ball(
            "Score",
            (x + i * r * 0.422, y, z + h * (1.981 - 0.093 * abs(i))),
            (0.010, 0.041, 0.006),
            "FFD48A",
        )
        cut.rotation_euler = (0, i * 0.18, -0.491)


def bun(m, x, y, z, seed):
    m.ball("Brioche", (x, y, z + 0.045), (0.092, 0.089, 0.055), "E98A31")
    if seed:
        for j in range(10):
            a = j * 2.4
            m.ball(
                "Sesame",
                (
                    x + 0.014 * j**0.5 * cos(a),
                    y + 0.014 * j**0.5 * sin(a),
                    z + 0.100 - 0.00068 * j,
                ),
                (0.003, 0.006, 0.0025),
                IVORY,
                8,
            ).rotation_euler.z = a
    else:
        m.ring("Cream swirl", (x, y, z + 0.096), 0.037, 0.008, IVORY)
        m.ball("Jam", (x, y, z + 0.096), (0.028, 0.028, 0.012), "9E4228")


def plant(m, x, y, z, size):
    m.lathe(
        "Planter",
        (x, y, z),
        [
            (0, size * 0.72),
            (0.12 * size, 0.81 * size),
            (1.25 * size, size),
            (1.33 * size, size),
            (1.36 * size, size * 0.9),
        ],
        IVORY,
    )
    m.cyl("Compost", (x, y, z + size * 1.36), size * 0.86, 0.012, DARK)
    for i in range(11):
        a = 2.4 * i
        lean = 0.35 + 0.094 * i
        d = Vector((cos(a) * sin(lean), sin(a) * sin(lean), cos(lean)))
        start = Vector((x, y, z + 1.3 * size))
        leaf = m.ball(
            "Leaf",
            start + d * size,
            (size * 0.384, size * 0.125, size * 1.2),
            ("739545", "456F34", "98B652")[i % 3],
            12,
        )
        leaf.rotation_euler = d.to_track_quat("Z", "Y").to_euler()


def room(m):
    m.box("Ground", (0, 0, -0.194), (80, 80, 0.08), "E1E9CC", 0)
    m.box("Plinth", (0, 0, -0.087), (3.94, 3.38, 0.135), "839F58", 0.038)
    for i in range(10):
        for j in range(8):
            m.box(
                "Tile",
                ((i - 4.5) * 0.39, (j - 3.5) * 0.42, -0.014),
                (0.389, 0.419, 0.028),
                ["F4E5CB", "F9EAD3", "F4E4CA"][(i * 7 + j) % 3],
                0.003,
            )
    m.box("Left wall", (-1.903, 0, 1.235), (0.134, 3.38, 2.51), "D8E2AD", 0.03)
    m.box("Back wall", (0.065, 1.625, 1.233), (3.81, 0.13, 2.51), "C4D591", 0.03)
    m.box("Skirting", (0, 1.53, 0.08), (3.71, 0.06, 0.16), GREEN)
    # Bread racks, two tiers of fresh stock, open from the aisle.
    m.box("Bread cabinet", (-1.49, -0.08, 0.414), (0.67, 2.49, 0.828), OAK, 0.023)
    for j in range(4):
        y = -0.995 + j * 0.612
        m.box("Door", (-1.141, y, 0.438), (0.046, 0.60, 0.728), "DBA56D")
        m.rod(
            "Handle",
            (-1.105, y - 0.091, 0.674),
            (-1.105, y + 0.091, 0.674),
            0.017,
            DARK,
        )
    m.box("Stone top", (-1.46, -0.08, 0.853), (0.756, 2.57, 0.064), IVORY, 0.022)
    for k in range(2):
        z = 0.889 + k * 0.309
        m.box("Loaf shelf", (-1.585, 0.091, z + 0.023), (0.43, 1.79, 0.046), OAK)
        for j in range(7):
            rounded_loaf(m, -1.59, -0.635 + 0.237 * j, z + 0.046, 0.335)
        if k:
            break
        for y in (-0.778, 0.956):
            m.box("Rack support", (-1.774, y, z + 0.166), (0.045, 0.042, 0.332), DARK)
    for j in range(3):
        y = -0.81 + 0.797 * j
        m.box("Print frame", (-1.812, y, 1.903), (0.064, 0.667, 0.728), OAK, 0.018)
        m.box("Paper", (-1.771, y, 1.903), (0.019, 0.585, 0.646), IVORY)
        disk = m.cyl(
            "Roundel",
            (-1.751, y, 1.94),
            0.193,
            0.012,
            ["F4BD61", "ADBD73", "EB9965"][j],
        )
        disk.rotation_euler.y = pi / 2
        for k in (-1, 0, 1):
            m.ball(
                "Wheat",
                (-1.731, y + 0.091 * k, 1.94),
                (0.018, 0.044, 0.132 - 0.033 * abs(k)),
                IVORY,
            ).rotation_euler.x = -k * 0.372
        m.box("Rule", (-1.741, y, 1.694), (0.012, 0.244, 0.022), DARK)
    # Arch with contrasting raised ears of wheat.
    cx = 0.478
    for y, r, color in [(1.538, 0.603, GREEN), (1.50, 0.535, "8AA461")]:
        m.box("Arch", (cx, y, 0.831), (2 * r, 0.044, 1.665), color)
        m.cyl("Arch top", (cx, y + 0.004, 1.656), r, 0.044, color).rotation_euler.x = (
            pi / 2
        )
    m.rod("Stalk", (cx, 1.437, 1.805), (cx, 1.437, 2.075), 0.009, IVORY)
    for s in (-1, 1):
        for k in range(3):
            m.ball(
                "Grain",
                (cx + s * 0.061, 1.434, 1.832 + k * 0.078),
                (0.031, 0.022, 0.065),
                CREAM,
            ).rotation_euler.y = s * 0.872
    m.ball("Grain", (cx, 1.434, 2.079), (0.031, 0.022, 0.061), CREAM)
    for x in (-0.688, 1.52):
        m.rod("Sconce arm", (x, 1.545, 2.267), (x, 1.236, 2.267), 0.013, OAK)
        m.cyl("Brass", (x, 1.236, 2.185), 0.024, 0.188, GOLD)
        m.lathe(
            "Shade",
            (x, 1.236, 2.015),
            [(0, 0.155), (0.022, 0.163), (0.067, 0.13), (0.119, 0.048), (0.137, 0.045)],
            "486C43",
        )
        light = m.ball("Milk glass", (x, 1.236, 2.011), (0.081,) * 3, "FFF5BB")
        shader = light.active_material.node_tree.nodes["Principled BSDF"]
        shader.inputs["Emission Color"].default_value = (1, 0.7, 0.33, 1)
        shader.inputs["Emission Strength"].default_value = 3
    espresso(m)
    plant(m, -1.49, -1.071, 0.885, 0.135)
    plant(m, 1.608, 1.071, 0, 0.191)


def espresso(m):
    m.box("Coffee bar", (-0.645, 1.27, 0.437), (1.026, 0.559, 0.874), OAK, 0.021)
    m.box("Stone", (-0.645, 1.27, 0.893), (1.064, 0.598, 0.052), IVORY, 0.021)
    m.box("Machine", (-0.543, 1.309, 1.122), (0.58, 0.266, 0.404), "3F4C43", 0.035)
    m.box("Drip tray", (-0.543, 1.195, 0.945), (0.592, 0.401, 0.049), "3F4C43")
    m.box("Grate", (-0.543, 1.126, 0.971), (0.529, 0.229, 0.011), "C3B7A2")
    m.box("Fascia", (-0.543, 1.185, 1.277), (0.607, 0.397, 0.153), SAGE, 0.031)
    for i in range(4):
        x = -0.757 + 0.14 * i
        m.cyl("Switch", (x, 0.982, 1.273), 0.029, 0.041, DARK).rotation_euler.x = pi / 2
        for j in range(2):
            m.cyl("Cup", (x, 1.166, 1.396 + j * 0.069), 0.05, 0.091, IVORY)
            m.ring("Rim", (x, 1.166, 1.44 + j * 0.069), 0.048, 0.005, CREAM)
            handle = m.ring("Cup handle", (0, 0, 0), 0.023, 0.006, IVORY)
            handle.location = (x + 0.05, 1.166, 1.398 + j * 0.069)
            handle.rotation_euler.x = pi / 2
    for x in (-0.672, -0.398):
        m.cyl("Group head", (x, 1.085, 1.17), 0.045, 0.072, "3F4C43")
        m.rod("Portafilter", (x, 1.085, 1.16), (x + 0.067, 0.953, 1.16), 0.014, DARK)
    m.cyl("Grinder", (-1.01, 1.235, 1.079), 0.101, 0.321, DARK)
    m.lathe("Hopper", (-1.01, 1.235, 1.221), [(0, 0.064), (0.162, 0.118)], "AD7245")
    m.cyl("Lid", (-1.01, 1.235, 1.389), 0.122, 0.024, DARK)
    m.box("Shelf", (-1.375, 1.419, 1.863), (0.796, 0.268, 0.045), OAK)
    plant(m, -1.571, 1.425, 1.889, 0.091)
    for x in (-1.305, -1.131):
        m.cyl("Tin", (x, 1.437, 2.003), 0.073, 0.23, IVORY)
        m.cyl("Tin lid", (x, 1.437, 2.123), 0.078, 0.026, OAK)


def counter(m):
    m.box("Counter", (0.493, 0.304, 0.466), (2.405, 0.708, 0.932), GREEN, 0.047)
    m.box("Oak foot", (0.493, 0.304, 0.067), (2.426, 0.73, 0.114), OAK)
    for j in range(35):
        m.box(
            "Fluting",
            (-0.668 + j * 0.068, -0.061, 0.511),
            (0.046, 0.029, 0.768),
            "71904F",
            0.012,
        )
    m.box(
        "Worktop", (0.493, 0.304, DISPLAY - 0.035), (2.516, 0.811, 0.07), IVORY, 0.028
    )
    for tier in (0, 1):
        z = DISPLAY + 0.235 * tier
        m.box("Bun tray", (-0.286, 0.202, z + 0.019), (0.83, 0.509, 0.038), OAK)
        for j in range(4):
            for i in range(2):
                bun(m, -0.593 + 0.207 * j, 0.09 + 0.212 * i, z + 0.038, (tier + j) % 2)
    for x in (-0.685, 0.108):
        for y in (-0.031, 0.439):
            m.cyl("Stand", (x, y, DISPLAY + 0.138), 0.012, 0.273, GOLD)
    m.box("Register base", (1.035, 0.304, 0.998), (0.317, 0.207, 0.055), DARK)
    m.box("Stand", (1.035, 0.304, 1.063), (0.077, 0.056, 0.144), DARK)
    m.box(
        "Register", (1.035, 0.304, 1.187), (0.355, 0.047, 0.236), "39433B", 0.018
    ).rotation_euler.x = -0.263
    for i in range(3):
        x = 1.365 + 0.126 * i
        m.lathe("Cup", (x, 0.136, DISPLAY), [(0, 0.039), (0.122, 0.053)], SAGE)
        m.cyl("Lid", (x, 0.136, DISPLAY + 0.123), 0.055, 0.016, IVORY)
    plant(m, 1.5, 0.477, DISPLAY, 0.091)
    plant(m, -1.219, -1.405, 0, 0.163)


def hold(rig, suffix, target, side):
    reach(rig.pose.bones, suffix, target, Vector((side * 0.34, 0.105, -1)), 1)
    hand = rig.pose.bones["Hand" + suffix]
    basis = hand.bone.matrix_local.to_quaternion()
    hand.rotation_quaternion = (
        hand.rotation_quaternion
        @ basis.inverted()
        @ Quaternion((1, 0, 0), -pi / 2)
        @ basis
    )
    hand.keyframe_insert("rotation_quaternion", frame=1)


def cast(scene, m):
    bodies = catalog("baker")
    for key, loc, yaw in [
        ("minh", (-0.535, -0.816, 0), 0.977),
        ("vy", (0.551, 1.014, 0), -0.086),
    ]:
        body = bodies[key]
        actor = add(scene, body)
        actor.location = loc
        actor.rotation_euler.z = yaw
        group = actor.instance_collection
        rig = group.objects["Rig." + key]
        if key == "minh":
            for s, suffix in SIDES.items():
                hold(rig, suffix, Vector((s * 0.137, -0.222, 0.572)), s)
            # A removable chef hat, parented in head space for this shot.
            accessories = Model(group)
            start = len(group.objects)
            accessories.cyl("Toque band", (0, 0, 0.995), 0.105, 0.066, "FFFBEF", 0.009)
            for j in range(7):
                a = j * 2 * pi / 7
                accessories.ball(
                    "Toque",
                    (cos(a) * 0.072, sin(a) * 0.07, 1.05),
                    (0.066, 0.064, 0.055),
                    "FFFBEF",
                )
            accessories.ball("Crown", (0, 0, 1.064), (0.113, 0.105, 0.055), "FFFBEF")
            for obj in list(group.objects)[start:]:
                attach(obj, rig, "Head")
            start = len(m.group.objects)
            tray_z = (0.572 + 0.029) * body.height
            y = -0.274 * body.height
            m.box(
                "Serving tray",
                (0, y, tray_z + 0.014),
                (0.698, 0.412, 0.028),
                OAK,
                0.014,
            )
            m.box("Liner", (0, y, tray_z + 0.029), (0.668, 0.38, 0.009), IVORY, 0.004)
            for j in range(3):
                for i in range(2):
                    bun(
                        m,
                        (j - 1) * 0.216,
                        y + (i - 0.5) * 0.184,
                        tray_z + 0.032,
                        (i + j) % 2,
                    )
            placement = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(yaw, 4, "Z")
            for obj in list(m.group.objects)[start:]:
                obj.location = placement @ obj.location
                obj.rotation_euler = (
                    placement.to_3x3() @ obj.rotation_euler.to_matrix()
                ).to_euler()
        else:
            for s, suffix in SIDES.items():
                hold(
                    rig,
                    suffix,
                    Vector((s * 0.116, -0.211, DISPLAY / body.height + 0.013)),
                    s,
                )
        # Freeze just the posed study. The source library retains its action.
        scene.frame_set(1)
        for obj in group.objects:
            obj.animation_data_clear()
    scene.frame_set(1)


def build(width, samples):
    scene = setup()
    scene.name = "Easy Viet • Tiệm bánh"
    scene.frame_end = 1
    scene.timeline_markers.clear()
    m = Model(scene.collection)
    room(m)
    counter(m)
    cast(scene, m)
    cam = scene.camera
    target = Vector((0, 0, 1.122))
    direction = Vector((0.575, -1, 0.535)).normalized()
    cam.location = target + 10 * direction
    cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = 5.68
    scene.render.resolution_x = width
    scene.render.resolution_y = width
    scene.cycles.samples = samples
    scene.cycles.max_bounces = 3
    scene.view_settings.exposure = -0.79
    scene.render.film_transparent = False
    for key, at, power, size in [
        ("key", (2, -3.5, 5.35), 746, 3.1),
        ("fill", (-1.4, -3.5, 2.86), 245, 3.5),
        ("rim", (-1, 0.72, 4.57), 369, 2.7),
    ]:
        lamp = scene.objects[key]
        lamp.data.energy = power
        lamp.data.size = size
        lamp.location = at
        lamp.rotation_euler = (
            (target - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
            area.spaces.active.shading.color_type = "MATERIAL"
    return scene


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--samples", type=int, default=14)
    args = parser.parse_args()
    scene = build(args.width, args.samples)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = "//shop.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "shop.blend"), compress=True)
    bpy.ops.render.render(write_still=True)
