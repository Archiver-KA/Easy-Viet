"""Offline material variants and architectural details in metre coordinates."""

from math import cos, pi, sin

import bpy
from bakery import plant
from mathutils import Vector
from room_library import view
from shapes import Model
from studio import link, rgb


def color(code):
    return rgb("#" + code)


def finish(mat, code, glow=0):
    rgba = (*color(code), 1)
    mat.diffuse_color = rgba
    pins = mat.node_tree.nodes["Principled BSDF"].inputs
    pins["Base Color"].default_value = rgba
    if glow:
        pins["Emission Color"].default_value = rgba
        pins["Emission Strength"].default_value = glow


def lit(ob, glow):
    mat = ob.active_material.copy()
    ob.active_material = mat
    pins = mat.node_tree.nodes["Principled BSDF"].inputs
    pins["Emission Color"].default_value = mat.diffuse_color
    pins["Emission Strength"].default_value = glow
    return ob


def lamp(scene, at, power):
    if power:
        data = bpy.data.lights.new("Amber", "POINT")
        data.color = color("FFAC57")
        data.shadow_soft_size = 0.38
        data.energy = power
        link(scene.collection, "Amber", data, at)


def themed(group, p, lighting):
    # Linked meshes remain shared. Override only the local object's material slot.
    night = lighting["stars"]
    overrides = {
        "Plaster": p["plaster"],
        "Panel": p["panel"],
        "Trim": p["trim"],
        "Plinth": p["trim"],
        "Velvet": p["seat"],
        "Pillow": p["seat"],
        "Cushion": p["panel"],
        "Back": p["trim"],
        "Drape": p["cloth"],
        "Case": p["trim"],
        "Reed": p["panel"],
        "Pedestal": p["trim"],
        "Sky": lighting["sky"],
        "Cloud": "748BC0" if night else "FFFFEE",
        "Hills": lighting["horizon"],
        "Silk": "FF813B" if night else "EF6241",
    }
    changed = {}
    local = bpy.data.collections.new("Style." + group["key"])
    for obj in group.objects:
        label = obj.name.split(".")[0]
        if label not in overrides:
            local.objects.link(obj)
            continue
        clone = obj.copy()
        local.objects.link(clone)
        if label not in changed:
            mat = obj.active_material.copy()
            glow = {
                "Sky": 0.68,
                "Cloud": 0.42,
                "Silk": 3 if lighting["lamp"] else 0.15,
            }.get(label, 0)
            finish(mat, overrides[label], glow)
            changed[label] = mat
        clone.material_slots[0].link = "OBJECT"
        clone.material_slots[0].material = changed[label]
    return local


def roof(m, p, z=2.7):
    m.box("Eave", (0, -0.07, z), (4.04, 0.38, 0.095), p["wood"], 0.022)
    for i in range(35):
        x = (i - 17) * 0.116
        m.rod(
            "Terracotta",
            (x, 0.158, z + 0.147),
            (x, -0.288, z + 0.033),
            0.061,
            p["roof"] if i % 2 else p["wood"],
        )
        m.rod(
            "Tile cap", (x, -0.284, z + 0.034), (x, -0.30, z + 0.03), 0.044, p["roof"]
        )
    m.box("Ridge", (0, 0.15, z + 0.204), (4.081, 0.096, 0.083), p["roof"], 0.031)
    for x in (-1.72, 1.72):
        m.rod("Corbel", (x, 0, z - 0.212), (x, -0.238, z - 0.028), 0.032, p["wood"])


def attic(m, p, lighting):
    h = 2.64
    verts = [
        (x, y, z)
        for y in (0.008, 0.13)
        for x, z in [(-1.91, h), (1.91, h), (0, h + 0.829)]
    ]
    m.mesh(
        "Gable",
        verts,
        [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)],
        (0, 0, 0),
        p["plaster"],
        False,
    )
    for s in (-1, 1):
        m.box(
            "Bargeboard",
            (0.97 * s, 0.02, h + 0.429),
            (2.2, 0.32, 0.122),
            p["roof"],
            0.031,
        ).rotation_euler.y = s * 0.409
    for r, y, c in [
        (0.304, -0.052, p["wood"]),
        (0.256, -0.103, "FCE3B5"),
        (0.226, -0.131, lighting["sky"]),
    ]:
        obj = m.cyl("Round window", (0, y, 2.959), r, 0.06, c, 0.012, 64)
        obj.rotation_euler.x = pi / 2
        if r < 0.23:
            lit(obj, 0.7)
    for angle in (0, pi / 2):
        m.box(
            "Crossbar", (0, -0.17, 2.959), (0.474, 0.031, 0.026), "FFEBCA", 0.01
        ).rotation_euler.y = angle
    pts = [
        (x, -0.265, 2.666 - 0.206 * cos(x * 1.77) ** 2)
        for x in [i * 0.148 for i in range(-12, 13)]
    ]
    m.curve("String", pts, 0.007, p["wood"])
    for x, y, z in pts[::2]:
        lit(
            m.ball("Bulb", (x, y, z - 0.026), (0.033, 0.033, 0.042), "FFC36D"),
            5 if lighting["lamp"] else 0.28,
        )


def sky(m, lighting):
    # Layered miniature landscape running across the open bay.
    night = lighting["stars"]
    lit(
        m.box("Dusk", (0, 0.049, 1.311), (3.74, 0.062, 2.596), lighting["sky"], 0.028),
        0.64,
    )
    orb = m.cyl(
        "Moon" if night else "Sun",
        (0.669, -0.012, 2.033),
        0.204,
        0.034,
        "FFF7CA" if night else "FFE098",
        0.014,
        64,
    )
    orb.rotation_euler.x = pi / 2
    lit(orb, 2.4 if night else 1.05)
    if night:
        for i in range(20):
            x = 1.68 * sin(7.03 * i)
            z = 1.84 + 0.565 * (0.5 + 0.5 * cos(i * 2.69))
            if (x - 0.67) ** 2 + (z - 2.03) ** 2 > 0.08:
                lit(
                    m.ball("Star", (x, -0.015, z), (0.014, 0.009, 0.014), "FFEBC8", 10),
                    3,
                )
    else:
        for x, z in [(-0.753, 2.004), (0.047, 2.262), (1.241, 1.839)]:
            for j in (-1, 0, 1):
                lit(
                    m.ball(
                        "Cloud",
                        (x + j * 0.118, -0.015, z),
                        (0.147, 0.016, 0.059 + 0.05 * (j == 0)),
                        "FFF6DD",
                    ),
                    0.49,
                )
    for row, c in enumerate((lighting["horizon"], "204979" if night else "357E70")):
        for i in range(5):
            x = -1.41 + 0.70 * i
            lit(
                m.ball(
                    "Hill",
                    (x, -0.05 - row * 0.036, 0.965),
                    (
                        0.444,
                        0.037,
                        0.612 - row * 0.224 + 0.135 * cos(3.93 * i + row * 2),
                    ),
                    c,
                    32,
                ),
                0.21,
            )
    lit(
        m.box(
            "Lake",
            (0, -0.114, 0.536),
            (3.72, 0.028, 1.066),
            "385E98" if night else "72C9C8",
        ),
        0.32,
    )
    for i in range(18):
        x = 1.49 * sin(i * 2.54)
        lit(
            m.box(
                "Wave",
                (x, -0.135, 0.66 + 0.39 * (i / 18)),
                (0.1 + 0.13 * (i % 3), 0.012, 0.011),
                "9FC8D9",
                0.004,
            ),
            0.34,
        )
    for i in range(6):
        lit(
            m.box(
                "Glimmer",
                (0.67 + 0.054 * cos(i * 2), -0.145, 1.03 - i * 0.065),
                (0.292 - i * 0.038, 0.017, 0.017),
                "FFDB85",
                0.006,
            ),
            0.92,
        )


def pavilion(m, p, lighting, north):
    if north:
        sky(m, lighting)
    else:
        m.box("Timber wall", (0, 0.046, 1.31), (3.735, 0.098, 2.62), p["plaster"])
        for i in range(-12, 13):
            m.box(
                "Batten",
                (i * 0.141, -0.038, 1.305),
                (0.054, 0.075, 2.58),
                p["wood"],
                0.016,
            )
        for z in (0.74, 2.077):
            m.box("Rail", (0, -0.076, z), (3.696, 0.074, 0.08), p["wood"])
        for r, y, c in [
            (0.682, -0.135, p["wood"]),
            (0.618, -0.161, "FFEDBD"),
            (0.565, -0.204, p["panel"]),
        ]:
            m.cyl(
                "Medallion", (0, y, 1.486), r, 0.066, c, 0.015, 64
            ).rotation_euler.x = pi / 2
        for i in range(-2, 3):
            a = i * 0.595
            m.ball(
                "Lotus",
                (0.23 * sin(a), -0.247, 1.36 + 0.155 * cos(a)),
                (0.099, 0.037, 0.256),
                "FFF3D8" if i % 2 == 0 else "F5A38F",
            ).rotation_euler.y = a
        m.ball("Lotus leaf", (0, -0.271, 1.30), (0.309, 0.037, 0.057), p["trim"])
    for x in (-1.79, 1.79):
        m.box("Post", (x, -0.144, 1.337), (0.128, 0.172, 2.68), p["wood"], 0.023)
        for z in (0.143, 2.493):
            m.box("Capital", (x, -0.144, z), (0.179, 0.212, 0.15), p["trim"], 0.029)
    if north:
        for i in range(-10, 11):
            m.box(
                "Baluster", (i * 0.164, -0.184, 0.33), (0.062, 0.082, 0.636), p["wood"]
            )
        for z in (0.132, 0.665):
            m.box("Railing", (0, -0.185, z), (3.504, 0.123, 0.083), p["wood"])
    roof(m, p)


def style(scene, group, spec):
    p = spec["colors"]
    lighting = spec["light"]
    kind = spec["architecture"]
    view(scene, 11.37, 1728, 1024, 1.36, 29, 39)
    scene.world.color = color(lighting["world"])
    scene.view_settings.exposure = -0.57
    scene.cycles.samples = 7
    for key, power, tint in zip(
        ("key", "fill", "rim"), lighting["power"], lighting["tint"]
    ):
        data = scene.objects[key].data
        data.energy = power
        data.color = color(tint)
    bpy.context.view_layer.update()
    cache = {}
    mod = Model(group)
    for o in spec["items"]:
        key = o["asset"]
        ob = scene.objects["Part." + o["id"]]
        if key == "wall":
            north = o["id"] == "north"
            start = len(group.objects)
            if kind == "pavilion":
                ob.instance_type = "NONE"
                ob.instance_collection = None
                pavilion(mod, p, lighting, north)
            elif kind == "tiles":
                roof(mod, p)
            elif north:
                attic(mod, p, lighting)
            for piece in list(group.objects)[start:]:
                piece.parent = ob
            if kind == "pavilion":
                continue
        if key == "lantern":
            lamp(scene, ob.matrix_world @ Vector((0, -0.47, -0.72)), lighting["lamp"])
        if key in (
            "wall",
            "floor",
            "bench",
            "stool",
            "counter",
            "window",
            "lantern",
            "table",
        ):
            if key not in cache:
                cache[key] = themed(ob.instance_collection, p, lighting)
            ob.instance_collection = cache[key]
    lamp(scene, (0.25, -0.69, 2.35), lighting["lamp"] * 1.55)
    lamp(scene, (-1.05, 0.69, 1.497), lighting["lamp"] * 0.56)
    if kind == "pavilion":
        plant(mod, -1.308, -1.17, 0, 0.244)
        plant(mod, 1.387, 1.184, 0, 0.215)
