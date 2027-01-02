"""Sculpt in half-head units around the face, then fit to the body."""

from math import cos, pi, sin, sqrt

from mathutils import Matrix, Vector


def hair_cap(m, color):
    verts = []
    faces = []
    n = 48
    for j in range(15):
        for i in range(n):
            a = i * 2 * pi / n
            # Fringe in front, longer at the temples and nape.
            arc = (1.73 - 0.69 * cos(a) - 0.07 * cos(2 * a)) * j / 14 + 0.001
            verts.append(
                (
                    0.856 * sin(a) * sin(arc),
                    -0.816 * cos(a) * sin(arc) + 0.047,
                    0.078 + 0.924 * cos(arc),
                )
            )
            if j:
                k = (j - 1) * n + i
                nxt = (j - 1) * n + (i + 1) % n
                faces.append((k, k + n, nxt + n, nxt))
    cap = m.mesh("Hair cap", verts, faces, (0, 0, 0), color)
    cap.modifiers.new("Hairline", "SOLIDIFY").thickness = 0.065
    edge = cap.modifiers.new("Soft edge", "BEVEL")
    edge.width = 0.029
    edge.segments = 3


def hair(m, b):
    color = b.look["hairColor"]
    cut = b.hair
    hair_cap(m, color)
    m.ball("Back hair", (0, 0.29, 0.039), (0.79, 0.618, 0.825), color, 32)
    tied = cut in ("high-bun", "bun", "low-bun", "pony", "twins")
    if tied:
        for s in (-1, 1):
            # Three overlapping locks, merging into the back of the head.
            for i in range(3):
                a = i * 0.087
                m.curve(
                    "Fringe",
                    [
                        (0.14, -0.55, 0.64 + a * 0.4),
                        (s * 0.34, -0.68 + a, 0.386 + a),
                        (s * 0.704, -0.465 + a, 0.196 + a),
                        (s * 0.82, -0.076 + a, 0.10 + a),
                        (s * 0.63, 0.492, 0.07 + a),
                    ],
                    0.139,
                    color,
                    [0.62, 1, 0.92, 0.59, 0.19],
                )
            if cut in ("high-bun", "low-bun", "bun"):
                for j in range(3):
                    a = j * 0.135
                    m.curve(
                        "Twist",
                        [
                            (0.11, -0.59 + a, 0.605 + a * 0.8),
                            (s * 0.398, -0.593 + a, 0.575 + a * 0.742),
                            (s * (0.7 - a * 0.183), -0.338 + a * 0.5, 0.378 + a * 0.91),
                            (s * (0.77 - a * 0.259), 0.067 + a * 0.5, 0.302 + a * 0.84),
                            (s * 0.61, 0.504, 0.355 + a * 0.44),
                            (s * 0.141, 0.744, 0.606),
                        ],
                        0.105,
                        color,
                        [0.33, 0.9, 1, 0.94, 0.79, 0.15],
                    )
            if cut in ("high-bun", "pony"):
                m.curve(
                    "Tendril",
                    [
                        (s * 0.655, -0.46, 0.267),
                        (s * 0.785, -0.46, -0.05),
                        (s * 0.735, -0.544, -0.338),
                        (s * 0.783, -0.573, -0.586),
                        (s * 0.734, -0.562, -0.774),
                    ],
                    0.041,
                    color,
                    [1, 0.9, 0.58, 0.33, 0.05],
                )
        if cut == "twins":
            for s in (-1, 1):
                m.ball(
                    "Tie",
                    (s * 0.805, 0.002, 0.398),
                    (0.10, 0.127, 0.125),
                    b.cloth["leg"],
                )
                for j in range(3):
                    m.curve(
                        "Pigtail",
                        [
                            (s * 0.86, 0, 0.417),
                            (s * 1.095, 0.018, 0.48 - j * 0.055),
                            (s * (1.24 - j * 0.06), 0.048, 0.282 - j * 0.051),
                            (s * (1.193 - j * 0.043), 0.081, 0.013 - j * 0.06),
                        ],
                        0.126,
                        color,
                        [0.51, 1, 0.81, 0.15],
                    )
        elif cut == "pony":
            m.ball("Tie", (0.177, 0.805, 0.524), (0.235, 0.202, 0.198), b.cloth["top"])
            for j in range(4):
                m.curve(
                    "Ponytail",
                    [
                        (0.17, 0.79, 0.56),
                        (0.39 - j * 0.105, 1.03, 0.48),
                        (0.59 - j * 0.14, 1.101, -0.12),
                        (0.70 - j * 0.13, 0.965, -0.662),
                        (0.543 - j * 0.1, 0.836, -0.887),
                    ],
                    0.199,
                    color,
                    [0.61, 1, 0.89, 0.66, 0.09],
                )
        else:
            z = 0.985 if cut == "high-bun" else -0.264
            y = 0.434 if cut == "high-bun" else 0.809
            m.ball("Bun", (-0.11, y, z), (0.485, 0.425, 0.392), color, 32)
            for j in range(-2, 3):
                x = 0.145 * j
                m.curve(
                    "Coil",
                    [
                        (x - 0.21, y - 0.205, z + 0.02),
                        (x - 0.16, y - 0.247, z + 0.253 - 0.65 * x * x),
                        (x - 0.065, y + 0.062, z + 0.344 - 0.9 * x * x),
                        (x - 0.008, y + 0.298, z + 0.116),
                        (x - 0.04, y + 0.32, z - 0.081),
                    ],
                    0.089,
                    color,
                    [0.2, 0.89, 1, 0.98, 0.23],
                )
    else:
        part = -0.142 if cut == "parted" else 0.32
        for s in (-1, 1):
            for i in range(3):
                r = 0.097 * i
                m.curve(
                    "Swept lock",
                    [
                        (part, -0.48, 0.71),
                        (part * 0.54 + s * 0.32, -0.628 + r, 0.54 + r),
                        (s * 0.618, -0.587 + r, 0.373 + r),
                        (s * 0.83, -0.23 + r, 0.28 + r),
                        (s * 0.775, 0.145 + r, 0.27 + r),
                    ],
                    0.161,
                    color,
                    [0.59, 1, 0.94, 0.6, 0.055],
                )
        if cut == "parted":
            for s in (-1, 1):
                for j in range(3):
                    a = 0.138 * j
                    m.curve(
                        "Side sweep",
                        [
                            (s * 0.235, -0.438, 0.65),
                            (s * 0.612, -0.511 + a, 0.34 + a),
                            (s * (0.815 - 0.21 * a), -0.217 + a * 0.52, 0.128 + a),
                            (s * (0.824 - 0.26 * a), 0.121 + a * 0.33, 0.157 + a),
                            (s * 0.61, 0.538, 0.28 + a * 0.67),
                        ],
                        0.105,
                        color,
                        [0.33, 0.89, 1, 0.79, 0.09],
                    )
            for i in range(4):
                a = 0.122 * i
                m.curve(
                    "Quiff",
                    [
                        (-0.25, -0.541, 0.551),
                        (-0.064, -0.541 + a, 0.854 + a * 0.35),
                        (0.36, -0.486 + a, 0.795 + a * 0.3),
                        (0.702, -0.302 + a, 0.421),
                        (0.765, -0.127, 0.358),
                    ],
                    0.137,
                    color,
                    [0.4, 1, 0.92, 0.58, 0.09],
                )
        if cut in ("pixie", "tousled"):
            for i in range(4):
                x = 0.487 - 0.264 * i
                m.curve(
                    "Bangs",
                    [
                        (x + 0.09, -0.53, 0.662),
                        (x, -0.689, 0.446),
                        (x - 0.096, -0.732 + 0.38 * x * x, 0.303),
                        (x - 0.22, -0.723 + 0.44 * x * x, 0.117 + 0.059 * (i % 2)),
                    ],
                    0.143,
                    color,
                    [0.64, 1, 0.69, 0.04],
                )
        if cut != "swept":
            m.curve(
                "Crown lock",
                [
                    (0.19, 0.05, 0.83),
                    (0.016, -0.03, 0.963),
                    (-0.226, -0.025, 1.026),
                    (-0.414, -0.056, 0.97),
                ],
                0.107,
                color,
                [0.98, 0.83, 0.5, 0.02],
            )
    if b.person["age"] >= 48:
        for s in (-1, 1):
            m.curve(
                "Dimple",
                [
                    (s * 0.198, -0.727, -0.563),
                    (s * 0.217, -0.706, -0.62),
                    (s * 0.203, -0.692, -0.674),
                ],
                0.011,
                "BB7053",
                [0.14, 0.91, 0.08],
            )
    if b.person["age"] == 48:
        for s in (-1, 1):
            m.curve(
                "Silver",
                [
                    (s * 0.687, -0.485, 0.201),
                    (s * 0.828, -0.193, 0.122),
                    (s * 0.82, -0.045, -0.095),
                ],
                0.022,
                "AF9384",
                [0.1, 1, 0.04],
            )


def sculpt(m, b, closeup=False):
    start = len(m.group.objects)
    skin = b.look["skin"]
    ink = "321C25"
    senior = b.person["age"] >= 65
    female = b.look["gender"] == "female"
    face = m.lathe(
        "Cheeks",
        (0, 0, 0),
        [
            (-1, 0.092, 0.109, -0.163),
            (-0.965, 0.296, 0.346, -0.139),
            (-0.845, 0.531, 0.534, -0.086),
            (-0.68, 0.715, 0.69, -0.033),
            (-0.446, 0.818, 0.769),
            (-0.147, 0.815, 0.794),
            (0.187, 0.812, 0.749),
            (0.589, 0.652, 0.611),
            (0.804, 0.379, 0.359),
            (0.895, 0.04, 0.05),
        ],
        skin,
        48,
    )
    face.modifiers.new("Sculpt", "SUBSURF").render_levels = 2
    hair(m, b)
    az = b.eye_z
    gap = b.eye_x
    eye_size = 1.12 if b.young else 0.96 if senior else 1
    brow = "796861" if senior else b.look["hairColor"]
    for s in (-1, 1):
        m.ball("Ear", (s * 0.793, -0.06, -0.32), (0.154, 0.127, 0.203), skin)
        m.ball("Inner ear", (s * 0.839, -0.167, -0.31), (0.066, 0.027, 0.104), "DD865F")
        if female and not b.young:
            m.ball("Stud", (s * 0.839, -0.157, -0.478), (0.046,) * 3, "FFD28D")
        x = s * gap
        y = -0.783 * sqrt(1 - (x / 0.808) ** 2)
        m.ball("Eyes", (x, y, az), (0.086 * eye_size, 0.064, 0.124 * eye_size), ink, 28)
        m.ball("Light", (x - 0.019, y - 0.056, az + 0.047), (0.021,) * 3, "FFFEF5", 16)
        if female:
            m.curve(
                "Lash",
                [
                    (x - s * 0.066, y - 0.027, az + 0.036),
                    (x, y - 0.042, az + 0.091),
                    (x + s * 0.085, y + 0.01, az + 0.062),
                    (x + s * 0.114, y + 0.043, az + 0.108),
                ],
                0.014,
                ink,
                [0.21, 1.36, 1, 0.11],
            )
        m.curve(
            "Brow",
            [
                (s * (gap - 0.149), -0.775, az + 0.234),
                (x, -0.74, az + 0.269),
                (s * (gap + 0.145), -0.646, az + 0.199),
            ],
            0.031 if female else 0.042,
            brow,
            [0.61, 1, 0.23],
        )
        blush = m.ball(
            "Cheek tint", (s * 0.486, -0.587, -0.462), (0.11, 0.016, 0.042), "EA896E"
        )
        blush.rotation_euler.z = s * 0.661
        if senior:
            m.curve(
                "Smile crease",
                [
                    (x + s * 0.110, y + 0.023, az - 0.109),
                    (x + s * 0.169, y + 0.058, az - 0.134),
                    (x + s * 0.208, y + 0.099, az - 0.121),
                ],
                0.011,
                "C48367",
                [0.12, 1, 0.09],
            )
    m.ball("Nose", (0, -0.797, -0.402), (0.073, 0.073, 0.064), skin)
    m.curve(
        "Smile",
        [
            (-0.165, -0.742, -0.561),
            (-0.084, -0.752, -0.611),
            (0, -0.753, -0.625),
            (0.084, -0.752, -0.611),
            (0.165, -0.742, -0.561),
        ],
        0.021,
        "913E3C",
        [0.41, 0.94, 1, 0.94, 0.41],
    )
    if b.look.get("glasses"):
        for s in (-1, 1):
            x = gap * s
            o = m.ring("Rim", (0, 0, 0), 0.226, 0.023, ink)
            o.location = (x, -0.813, az)
            o.rotation_euler = (pi / 2, 0, s * 0.13)
            m.curve(
                "Temple",
                [
                    (x + s * 0.222, -0.786, az + 0.049),
                    (s * 0.759, -0.476, az + 0.044),
                    (s * 0.82, -0.083, -0.115),
                ],
                0.019,
                ink,
            )
        m.curve(
            "Bridge",
            [
                (-gap + 0.223, -0.841, az + 0.019),
                (0, -0.867, az + 0.066),
                (gap - 0.223, -0.841, az + 0.019),
            ],
            0.019,
            ink,
        )
    if closeup:
        from closeup import refine

        refine(m, b, face, start)
    # The crown, not the bun, defines the reference stature.
    shape = Matrix.Diagonal((b.rx, b.r, b.r, 1))
    fit = Matrix.Translation(Vector((0, 0, 1 - b.r))) @ shape
    for obj in list(m.group.objects)[start:]:
        # Bake the nonuniform fit into geometry for stable local animation.
        obj.location = fit @ obj.location
        if obj.type == "CURVE":
            local = obj.rotation_euler.to_matrix()
            obj.data.transform(
                (local.transposed() @ shape.to_3x3() @ local).to_4x4(), shape_keys=False
            )
        else:
            obj.data.transform(shape)
        for mod in obj.modifiers:
            if mod.type == "SOLIDIFY":
                mod.thickness *= b.r
            if mod.type == "BEVEL":
                mod.width *= b.r
