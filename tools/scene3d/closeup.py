"""Sculpt details in the original head frame and hand controls in bind space."""

from math import cos, sin, sqrt, tau

import bpy
from mathutils import Matrix, Vector


def role(o):
    return o.name.split(".")[0]


def refine(m, b, face, start):
    hair = b.look["hairColor"]
    ink = "301C21"
    # Narrow just the jaw and soften the transition into the cheeks.
    for v in face.data.vertices:
        v.co.x *= 1 - 0.135 * max(0, -v.co.z - 0.39) / 0.61
    for o in list(m.group.objects)[start:]:
        name = role(o)
        if name in ("Cheek tint", "Smile", "Lash", "Brow", "Coil", "Crown lock"):
            bpy.data.objects.remove(o, do_unlink=True)
        elif name == "Nose":
            o.scale = (0.80, 0.78, 0.83)
        elif name == "Eyes":
            o.scale = (1.065, 1, 1.035)
        elif name == "Bun":
            o.location.z += 0.037
        elif name == "Temple":
            o.data.bevel_depth = 0.016
        elif name == "Rim":
            o.data.bevel_depth = 0.019
        elif name in ("Swept lock", "Fringe", "Twist", "Quiff", "Side sweep"):
            for p in (
                o.data.splines[0].bezier_points[0],
                o.data.splines[0].bezier_points[-1],
            ):
                p.radius *= 0.38
                p.co.y += 0.05
        elif name == "Tendril":
            o.data.bevel_depth *= 0.83
    # Radial tint in vertex colors follows the surface through subdivision.
    mat = face.active_material.copy()
    mat.name = "Porcelain • " + b.person["name"]
    face.active_material = mat
    attr = face.data.color_attributes.new(
        name="Peach", type="FLOAT_COLOR", domain="POINT"
    )
    base = Vector(mat.diffuse_color[:3])
    for v, datum in zip(face.data.vertices, attr.data):
        x, y, z = v.co
        d = ((abs(x) - 0.49) / 0.325) ** 2 + ((z + 0.45) / 0.245) ** 2
        mix = 0.54 * max(0, 1 - d) if y < 0 else 0
        datum.color = (*base.lerp(Vector((0.96, 0.169, 0.091)), mix), 1)
    node = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    node.layer_name = attr.name
    mat.node_tree.links.new(
        node.outputs["Color"],
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"],
    )
    for s in (-1, 1):
        x = s * b.eye_x
        y = -0.783 * sqrt(1 - (x / 0.808) ** 2)
        az = b.eye_z
        m.ball("Spark", (x + 0.029, y - 0.049, az - 0.038), (0.011,) * 3, "FCD6A1", 12)
        m.curve(
            "Lid",
            [
                (x - s * 0.081, y - 0.031, az + 0.018),
                (x - s * 0.034, y - 0.047, az + 0.101),
                (x + s * 0.045, y - 0.027, az + 0.101),
                (x + s * 0.094, y + 0.011, az + 0.051),
                (x + s * 0.131, y + 0.037, az + 0.083),
            ],
            0.013 if b.look["gender"] == "female" else 0.008,
            ink,
            [0.04, 1.06, 1.36, 1, 0.02],
        )
        h = az + (0.283 if b.look.get("glasses") else 0.224)
        m.curve(
            "Brow",
            [
                (x - s * 0.147, -0.771, h),
                (x - s * 0.045, -0.738, h + 0.037),
                (x + s * 0.046, -0.689, h + 0.033),
                (x + s * 0.145, -0.603, h - 0.024),
            ],
            0.029 if b.look["gender"] == "female" else 0.037,
            hair,
            [0.52, 1, 0.89, 0.06],
        )
    m.curve(
        "Smile",
        [
            (-0.169, -0.74, -0.564),
            (-0.089, -0.751, -0.61),
            (0, -0.758, -0.624),
            (0.089, -0.751, -0.61),
            (0.169, -0.74, -0.564),
        ],
        0.018,
        "87383A",
        [0.1, 0.92, 1, 0.92, 0.1],
    )
    if b.hair == "high-bun":
        # Wrap overlapping twisted locks around an angled coil.
        for i in range(8):
            a = tau * i / 8
            points = []
            for j in range(7):
                t = -1.18 + j * 0.436
                angle = a + 0.69 * t
                points.append(
                    (
                        -0.11 + 0.484 * cos(angle) * cos(t),
                        0.434 + 0.418 * sin(angle) * cos(t),
                        1.022 + 0.381 * sin(t),
                    )
                )
            m.curve(
                "Wrapped bun", points, 0.087, hair, [0.03, 0.7, 1, 1, 0.91, 0.67, 0.07]
            )
        m.curve(
            "Loose curl",
            [
                (0.19, 0.101, 1.213),
                (0.052, 0.011, 1.338),
                (-0.21, 0.048, 1.409),
                (-0.477, 0.235, 1.245),
            ],
            0.023,
            hair,
            [0.1, 1, 0.65, 0.02],
        )
    elif b.hair == "parted":
        for i in range(3):
            k = 0.105 * i
            m.curve(
                "Forelock",
                [
                    (-0.183, -0.51, 0.636),
                    (-0.342, -0.645 + k, 0.761 + 0.09 * i),
                    (-0.615, -0.502 + k, 0.626 + 0.082 * i),
                    (-0.838, -0.366 + k, 0.413 + 0.049 * i),
                    (-0.909, -0.25 + k, 0.369 + 0.042 * i),
                ],
                0.108,
                hair,
                [0.18, 1, 0.91, 0.52, 0.01],
            )
        m.curve(
            "Wave",
            [
                (0.042, -0.42, 0.804),
                (0.309, -0.545, 0.916),
                (0.579, -0.398, 0.741),
                (0.803, -0.244, 0.548),
            ],
            0.086,
            hair,
            [0.07, 1, 0.74, 0.025],
        )


def digit(m, b, w, side, index):
    """Smooth tapered finger with an individual curl shape, including its tip."""
    x = (index - 1.5) * side * 0.0129
    length = (0.035, 0.039, 0.036, 0.029)[index]

    def surface(curl):
        points = []
        for t, r in [
            (0, 0.006),
            (0.16, 0.0077),
            (0.38, 0.0074),
            (0.57, 0.007),
            (0.79, 0.0068),
            (0.91, 0.0056),
            (0.98, 0.0032),
            (1, 0.0005),
        ]:
            for k in range(12):
                a = tau * k / 12
                dy = curl * t * t * length * 0.59
                points.append(
                    w
                    + Vector(
                        (
                            x * (1 + 0.074 * t) + r * cos(a),
                            -0.017 + dy + r * sin(a),
                            -0.032 - t * length * (1 - 0.22 * curl),
                        )
                    )
                )
        return points

    verts = surface(0)
    faces = []
    for j in range(7):
        for k in range(12):
            a = j * 12 + k
            d = j * 12 + (k + 1) % 12
            faces.append((a, a + 12, d + 12, d))
    faces.extend((tuple(range(12)), tuple(reversed(range(84, 96)))))
    o = m.mesh("Finger", verts, faces, (0, 0, 0), b.look["skin"])
    o["digit"] = index
    o.modifiers.new("Knuckle", "SUBSURF").render_levels = 2
    o.shape_key_add(name="Open")
    bend = o.shape_key_add(name="Curl")
    for vertex, co in zip(bend.data, surface(1)):
        vertex.co = co


def hand(m, b, s, section):
    _, _, w = b.arm(s)
    skin = b.look["skin"]
    m.ball("Wrist", w, (0.021,) * 3, skin)
    m.ball("Hand", w + Vector((0, -0.008, -0.021)), (0.029, 0.018, 0.029), skin)
    for i in range(4):
        digit(m, b, w, s, i)
    # Thumb passes over the rim while the remaining fingers support the base.
    m.curve(
        "Thumb",
        [
            w + Vector(v)
            for v in [
                (-s * 0.014, -0.012, -0.011),
                (-s * 0.023, -0.032, -0.017),
                (-s * 0.022, -0.04375, -0.03),
                (-s * 0.017, -0.04375, -0.045),
                (-s * 0.016, -0.04375, -0.048),
            ]
        ],
        0.011,
        skin,
        [1.21, 1, 0.93, 0.82, 0.25],
    )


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
