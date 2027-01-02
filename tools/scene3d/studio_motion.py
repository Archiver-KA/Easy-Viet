"""Two offline motion studies with the same full-body characters as the library."""

import argparse
import subprocess
from math import pi
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from articulation import CUP_RADIUS, END, SIT, STEPS, cup_center, travel
from bakery import plant
from ensemble import setup
from mathutils import Vector
from people import build_person, catalog
from shapes import Model

WOOD = "C48855"
BIRCH = "E9BA80"
MILK = "FFF1D8"
JADE = "4D8376"


def room(m, tea):
    # A continuous floor lets foot placement be judged against stationary seams.
    for j in range(-14, 15):
        m.box(
            "Parquet",
            (0, j * 0.19, -0.021),
            (6, 0.189, 0.042),
            ("EAB883", "EFC08D", "EFC293")[j % 3],
            0.001,
        )
    side = -1 if tea else 1
    m.box("Plaster", (side * 1.118, 0, 1), (0.08, 9, 2.1), "F9E5C9")
    m.box("Baseboard", (side * 1.06, 0, 0.055), (0.046, 8, 0.11), MILK, 0.008)
    m.box("Wall", (0, 1.275, 1), (5, 0.10, 2.05), "D0DCC6")
    for j in range(2 if tea else 3):
        y = (0.078 if tea else 0.547) - 0.56 * j
        m.box("Oak frame", (side * 1.05, y, 0.759), (0.055, 0.417, 0.531), WOOD)
        m.box("Mat", (side * 1.019, y, 0.759), (0.018, 0.374, 0.482), MILK)
        m.cyl(
            "Sun",
            (side * 0.999, y, 0.8),
            0.123,
            0.012,
            ("C9784D", "F2B853", "86AA8F")[j],
        ).rotation_euler.y = pi / 2
        for i in [-1, 0, 1]:
            m.ball(
                "Petal",
                (side * 0.984, y + i * 0.058, 0.716),
                (0.008, 0.031, 0.103 - 0.028 * abs(i)),
                ("67463A", "56836A", "385E53")[j],
            ).rotation_euler.x = -i * 0.52
        m.box("Stem", (side * 0.984, y, 0.619), (0.01, 0.012, 0.074), WOOD, 0.004)
    m.box("Bench", (side * 0.846, 0, 0.133), (0.35, 2.22, 0.263), "81A693", 0.024)
    m.box("Bench top", (side * 0.843, 0, 0.273), (0.37, 2.25, 0.045), BIRCH, 0.012)
    for j in range(14):
        m.box(
            "Batten",
            (side * 0.662, j * 0.154 - 1, 0.136),
            (0.03, 0.012, 0.207),
            JADE,
            0.006,
        )
    for i, color in enumerate(("AE654B", MILK, "55796A")):
        m.box(
            "Book",
            (side * 0.841, 0.16 + 0.022 * i, 0.316 + 0.041 * i),
            (0.257, 0.326, 0.04),
            color,
            0.006,
        )
    if not tea:
        plant(m, side * 0.851, 0.755, 0.296, 0.125)
        plant(m, side * 0.851, -0.571, 0.296, 0.091)
    else:
        plant(m, side * 0.25, 0.936, 0, 0.153)


def seat_height(scene, actor):
    # Fit the cushion to the evaluated seat of the trousers (exclude calves).
    scene.frame_set(SIT)
    trousers = next(
        o for o in actor.instance_collection.objects if o.name.startswith("Trousers")
    )
    obj = trousers.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return min((obj.matrix_world @ v.co).z for v in obj.data.vertices if v.co.y > -0.05)


def tea_set(scene, m, b, actor):
    h = b.height
    height = seat_height(scene, actor)
    m.box("Cushion", (0, 0.037, height - 0.044), (0.57, 0.389, 0.099), JADE, 0.045)
    m.box("Seat", (0, 0.038, height - 0.106), (0.533, 0.37, 0.048), WOOD, 0.024)
    for s in (-1, 1):
        for t in (-1, 1):
            m.rod(
                "Chair leg",
                (s * 0.245, 0.038 + t * 0.168, 0.003),
                (s * 0.205, 0.038 + t * 0.137, height - 0.093),
                0.021,
                WOOD,
            )
        m.rod(
            "Post",
            (s * 0.219, 0.179, height - 0.114),
            (s * 0.219, 0.245, height + 0.375),
            0.018,
            WOOD,
        )
    m.box(
        "Backrest", (0, 0.226, height + 0.30), (0.536, 0.089, 0.306), JADE, 0.044
    ).rotation_euler.x = -0.149
    pos = cup_center(b, SIT) * h
    z = pos.z - 0.04 * h
    x, y = -0.144 * h, -0.349 * h
    m.cyl("Table", (x, y, z - 0.022), 0.231 * h, 0.044, BIRCH, 0.01, 64)
    xbase, ybase = x - 0.056, y - 0.054
    m.cyl("Pedestal", (xbase, ybase, 0.49 * z), 0.046, z - 0.065, WOOD)
    m.cyl("Plinth", (xbase, ybase, 0.023), 0.139, 0.044, WOOD, 0.01)
    plant(m, x - 0.147, y - 0.012, z, 0.063)
    m.box(
        "Journal",
        (x + 0.029, y - 0.143, z + 0.017),
        (0.253, 0.151, 0.033),
        "A75735",
        0.012,
    ).rotation_euler.z = 0.18
    m.rod(
        "Pencil",
        (x - 0.035, y - 0.147, z + 0.041),
        (x + 0.119, y - 0.134, z + 0.041),
        0.007,
        "EDB74B",
    )
    parent = bpy.data.objects.new("Drink", None)
    m.group.objects.link(parent)
    start = len(m.group.objects)
    r = CUP_RADIUS
    cup = m.lathe(
        "Stoneware",
        (0, 0, 0),
        [
            (-0.04, 0.023),
            (-0.039, 0.027),
            (-0.034, 0.031),
            (-0.023, 0.034),
            (0.005, r),
            (0.038, r),
            (0.040, 0.034),
            (0.040, 0.032),
            (0.038, 0.031),
            (-0.030, 0.028),
        ],
        "CB6040",
        64,
    )
    cup.data.polygons[-1].use_smooth = True
    cup.active_material.node_tree.nodes["Principled BSDF"].inputs[
        "Coat Weight"
    ].default_value = 0.3
    m.cyl("Cocoa", (0, 0, 0.032), 0.031, 0.003, "7F4427", 0.001)
    m.ring("Cream", (0, 0, 0.034), 0.023, 0.0014, "F8D8A3")
    for s in [-1, 1]:
        m.ball(
            "Heart", (s * 0.006, 0, 0.034), (0.007, 0.014, 0.0007), MILK
        ).rotation_euler.z = -s * 0.58
    for obj in list(m.group.objects)[start:]:
        obj.parent = parent
    parent.scale = (h,) * 3
    for f in range(SIT, END + 1):
        parent.location = cup_center(b, f) * h
        parent.keyframe_insert("location", frame=f)


def build(key, tea):
    scene = setup()
    scene.timeline_markers.clear()
    b = catalog()[key]
    scene.name = ("Tea • " if tea else "Walk • ") + b.person["name"]
    scene.frame_start = SIT if tea else 1
    scene.frame_end = END - 1 if tea else STEPS
    scene.cycles.samples = 5
    scene.render.film_transparent = False
    scene.render.resolution_x = 768
    scene.render.resolution_y = 576
    scene.view_settings.exposure = -0.69
    group = build_person(scene, b, articulated=True)
    m = Model(scene.collection)
    actor = m.instance(group, key, (0, 0, 0))
    room(m, tea)
    if tea:
        tea_set(scene, m, b, actor)
    else:
        actor.location.y = travel(b) * b.height
    target = Vector((0, -0.125 if tea else 0, b.height * (0.423 if tea else 0.501)))
    direction = Vector((1 if tea else -1, -0.736, 0.382 if tea else 0.244)).normalized()
    scene.camera.location = target + direction * 10
    scene.camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    scene.camera.data.ortho_scale = b.height * (1.43 if tea else 1.617)
    scene.frame_set(87 if tea else 13)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
            area.spaces.active.shading.color_type = "MATERIAL"
    return scene


def export(out, key, tea, video=True):
    out.mkdir(exist_ok=True, parents=True)
    scene = build(key, tea)
    name = key + ("-tea" if tea else "-walk")
    scene.render.filepath = "//" + name + ".png"
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 768
    scene.cycles.samples = 10
    bpy.ops.wm.save_as_mainfile(filepath=str(out / (name + ".blend")), compress=True)
    bpy.ops.render.render(write_still=True)
    if not video:
        return
    scene.cycles.samples = 3
    scene.cycles.max_bounces = 1
    scene.render.resolution_x = 576
    scene.render.resolution_y = 432
    with TemporaryDirectory() as tmp:
        for i, f in enumerate(range(scene.frame_start, scene.frame_end + 1)):
            scene.frame_set(f)
            scene.render.filepath = str(Path(tmp) / f"{i:03}.png")
            bpy.ops.render.render(write_still=True)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-framerate",
                "24",
                "-i",
                str(Path(tmp) / "%03d.png"),
                "-an",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "16",
                "-c:v",
                "libx264",
                "-movflags",
                "+faststart",
                str(out / (name + ".mp4")),
            ],
            check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--stills", action="store_true")
    args = parser.parse_args()
    for key, tea in [("vy", True), ("minh", False)]:
        export(args.out.resolve(), key, tea, not args.stills)
