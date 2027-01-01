"""Rounded garment panels fitted to a normalized one-metre body."""

from math import cos, sin, tau

from mathutils import Vector

CREAM = "FFF2DB"
GOLD = "F4B94E"


def shirt(m, b):
    top, trim, pants = b.colors
    style = b.style
    low, high = b.waist, b.shoulder
    w = b.width
    skin = b.look["skin"]
    d = w * 0.79
    h = high - low
    m.cyl("Neck", (0, 0, high + 0.021), 0.038, 0.105, skin)
    profile = [
        (-0.018, 0.88),
        (-0.01, 1),
        (0.07, 1.04),
        (0.38, 0.963),
        (0.73, 1.033),
        (0.915, 1.065),
        (1, 1.004),
        (1.083, 0.844),
        (1.135, 0.574),
        (1.15, 0.325),
    ]
    if style in ("knit", "hoodie"):
        profile = [
            (-0.015, 0.90),
            (0.014, 1.02),
            (0.074, 1.105),
            (0.135, 1.12),
            (0.23, 1.065),
            (0.46, 1.049),
            (0.80, 1.082),
            (0.95, 1.037),
            (1.059, 0.854),
            (1.119, 0.618),
            (1.153, 0.385),
        ]
    torso = m.lathe(
        "Shirt", (0, 0, low), [(a * h, k * w, k * d) for a, k in profile], top
    )
    torso.modifiers.new("Fabric", "SUBSURF").render_levels = 2
    collar = high + 0.104 * h
    if style in ("knit", "hoodie", "jacket", "stripe"):
        m.cyl("Crew neck", (0, 0, collar), 0.055, 0.025, trim, 0.005)
        m.lathe(
            "Waist rib",
            (0, 0, low),
            [
                (-0.009, w * 0.974, d * 0.974),
                (-0.005, w * 1.005, d * 1.005),
                (0.011, w * 1.076, d * 1.076),
                (0.019, w * 1.053, d * 1.053),
            ],
            trim,
        )
        if style in ("knit", "hoodie"):
            for i in range(72):
                a = tau * i / 72
                m.rod(
                    "Ribbing",
                    (cos(a) * w * 1.007, sin(a) * d * 1.007, low - 0.004),
                    (cos(a) * w * 1.073, sin(a) * d * 1.073, low + 0.011),
                    0.0013,
                    trim,
                )
        if style == "hoodie":
            m.ball("Hood", (0, 0.064, high + 0.006), (0.108, 0.071, 0.063), top)
            for s in (-1, 1):
                m.curve(
                    "Fold",
                    [
                        (0, -0.066, high - 0.009),
                        (s * 0.071, -0.043, high + 0.014),
                        (s * 0.078, 0.032, high + 0.027),
                        (0, 0.078, high + 0.026),
                    ],
                    0.026,
                    top,
                )
                m.curve(
                    "Cord",
                    [
                        (s * 0.021, -0.089, high - 0.009),
                        (s * 0.022, -d * 1.127, high - 0.035),
                        (s * 0.025, -d * 1.112, high - 0.083),
                    ],
                    0.0035,
                    CREAM,
                )
                m.cyl("Tip", (s * 0.025, -d * 1.112, high - 0.085), 0.004, 0.011, GOLD)
            # Folded kangaroo pouch bent around the sweatshirt.
            rows = [
                (0.024, 0.067),
                (0.027, 0.069),
                (0.059, 0.070),
                (0.071, 0.055),
                (0.099, 0.047),
                (0.102, 0.046),
            ]
            verts = []
            faces = []
            for i, (z, half) in enumerate(rows):
                for j in range(15):
                    x = half * (j - 7) / 7
                    y = (
                        -d
                        * (1.13 - (z - 0.024) * 0.69)
                        * (1 - (x / (w * 1.12)) ** 2) ** 0.5
                    )
                    verts.append((x, y - 0.002, z))
                    if i and j:
                        k = (i - 1) * 15 + j
                        faces.append((k - 1, k, k + 15, k + 14))
            patch = m.mesh("Front pocket", verts, faces, (0, 0, low), top)
            patch.modifiers.new("Cotton", "SOLIDIFY").thickness = 0.004
            patch.modifiers.new("Rounded ends", "SUBSURF").render_levels = 2
            for edge in (0, 14):
                m.curve(
                    "Pocket binding",
                    [(x, y - 0.001, low + z) for x, y, z in verts[edge::15][2:]],
                    0.0026,
                    trim,
                )
        elif style == "stripe":
            for a, k in [(0.23, 1.03), (0.42, 1.001), (0.61, 1.038), (0.80, 1.075)]:
                m.lathe(
                    "Stripe",
                    (0, 0, low + a * h),
                    [(-0.012, k * w, k * d), (0.012, k * w, k * d)],
                    trim,
                )
        elif style == "knit":
            for i in range(17):
                x = (i - 8) * 0.0058
                y = -((0.055**2 - x * x) ** 0.5)
                m.cyl("Rib", (x, y, collar), 0.0012, 0.018, top)
        if style == "jacket":
            m.box("Zip", (0, -d, low + 0.5 * h), (0.008, 0.012, h), trim, 0.003)
            m.box(
                "Pull", (0, -d * 1.12, high - 0.029), (0.011, 0.008, 0.019), GOLD, 0.003
            )
    if style in ("polo", "bakery", "cardigan"):
        for s in (-1, 1):
            o = m.box(
                "Collar",
                (s * 0.029, -d * 0.909, high),
                (0.056, 0.034, 0.061),
                trim,
                0.009,
            )
            o.rotation_euler = (0.64, 0, s * 0.21)
            o.rotation_euler.y = -s * 0.53
        count = 3
        if style == "cardigan":
            m.curve(
                "Binding",
                [
                    (0, -d * 1.04, low),
                    (0, -d, low + h * 0.4),
                    (0, -d * 1.09, high - 0.03),
                    (0, -d, high),
                ],
                0.007,
                trim,
            )
            count = 5
        for j in range(count):
            z = high - 0.037 - j * (0.025 if count == 3 else h * 0.184)
            m.ball(
                "Button",
                (0, -d * (1.07 if j <= 1 else 1.01), z),
                (0.005,) * 3,
                GOLD if count == 5 else CREAM,
            )
    if style == "bakery":
        waist_apron(m, b)
        m.curve(
            "Piping",
            [
                (0, -d * 1.033, low + 0.008),
                (0, -d * 1.009, low + 0.4 * h),
                (0, -d * 1.054, low + 0.727 * h),
                (0, -d * 1.03, high - 0.017),
            ],
            0.0022,
            trim,
        )
    if style == "overalls":
        cloth = pants
        for s in (-1, 1):
            m.curve(
                "Bib strap",
                [
                    (s * 0.051, -d * 0.911, high - 0.084),
                    (s * 0.058, -d * 0.91, high - 0.021),
                    (s * 0.062, -0.032, high + 0.017),
                    (s * 0.058, 0.035, high + 0.016),
                    (s * 0.051, d * 0.93, high - 0.072),
                ],
                0.012,
                cloth,
            )
        m.box("Bib", (0, -d, low + h * 0.421), (0.147, 0.022, h * 0.757), cloth, 0.01)
        for s in (-1, 1):
            m.ball(
                "Brass snap",
                (s * 0.052, -d - 0.014, low + h * 0.74),
                (0.008,) * 3,
                GOLD,
            )
        m.lathe(
            "Belt",
            (0, 0, low),
            [
                (-0.021, w * 1.06, d * 1.08),
                (0.007, w * 1.07, d * 1.09),
                (0.018, w * 1.042, d * 1.065),
            ],
            cloth,
        )
        m.box(
            "Pouch",
            (0, -d - 0.014, low + 0.083),
            (0.092, 0.013, 0.055),
            cloth,
            0.006,
        )
    if style in ("jacket", "polo", "bakery"):
        x, y, z = 0.049, -d * 0.978, high - 0.064
        for s in (-1, 1):
            m.ball(
                "Sprout",
                (x + s * 0.007, y, z + s * 0.002),
                (0.006, 0.004, 0.012),
                CREAM,
            ).rotation_euler.y = s * 0.71


def arm(m, b, s, section):
    a, e, w = b.arm(s)
    top, trim, _ = b.colors
    r = b.arm_r
    skin = b.look["skin"]
    long = b.style in ("hoodie", "jacket", "knit", "cardigan")
    if section == "Upper":
        if not long:
            m.ball("Shoulder", a, (r,) * 3, top)
        stop = e if long else a.lerp(e, 0.703)
        if long:
            tube(
                m,
                "Sleeve",
                a,
                stop,
                r,
                top,
                [
                    (-0.321, 0.08),
                    (-0.29, 0.43),
                    (-0.21, 0.796),
                    (-0.046, 1.008),
                    (0.17, 1.035),
                    (0.56, 1.01),
                    (0.91, 0.962),
                    (1.06, 0.968),
                ],
            )
        else:
            m.rod("Sleeve", a, stop, r, top)
        if not long:
            m.rod("Sleeve turn", stop, a.lerp(e, 0.841), r * 1.02, trim)
            m.rod("Upper arm", a.lerp(e, 0.725), e, r * 0.758, skin)
    elif section == "Forearm":
        if long:
            m.ball("Elbow", e, (r * 0.971,) * 3, top)
            tube(
                m,
                "Forearm",
                e,
                w,
                r,
                top,
                [
                    (-0.09, 0.93),
                    (0.05, 1.012),
                    (0.31, 1.065),
                    (0.58, 1.11),
                    (0.66, 1.152),
                    (0.77, 1.11),
                    (0.828, 0.97),
                    (0.856, 0.787),
                ],
            )
            tube(
                m,
                "Wrist rib",
                e,
                w,
                r,
                trim,
                [
                    (0.796, 0.771),
                    (0.808, 0.851),
                    (0.836, 0.877),
                    (0.97, 0.796),
                    (1.01, 0.752),
                    (1.022, 0.655),
                ],
            )
        else:
            m.ball("Elbow", e, (r * 0.758,) * 3, skin)
            m.curve(
                "Forearm", [e, e.lerp(w, 0.416), w], r * 0.758, skin, [1, 1.05, 0.751]
            )
    else:
        m.ball("Wrist", w, (r * 0.586,) * 3, skin)
        center = w + Vector((0, -0.009, -0.02))
        m.ball("Hand", center, (0.030, 0.022, 0.031), skin)
        for i, length in enumerate((0.033, 0.037, 0.034, 0.027)):
            x = (i - 1.5) * s * 0.0122
            m.curve(
                "Finger",
                [
                    center + Vector((x, 0, -0.009)),
                    center + Vector((x * 1.13, -0.004, -0.022)),
                    center + Vector((x * 1.11, -0.003, -length - 0.005)),
                    center + Vector((x, 0.002, -length - 0.013)),
                ],
                0.0094,
                skin,
                [0.97, 1, 0.916, 0.715],
            )
            m.ball(
                "Fingertip",
                center + Vector((x, 0.002, -length - 0.013)),
                (0.00685,) * 3,
                skin,
                12,
            )
        m.ball(
            "Thumb",
            center + Vector((-s * 0.025, -0.009, -0.005)),
            (0.011, 0.013, 0.021),
            skin,
        ).rotation_euler.y = s * 0.58


def tube(m, name, start, end, r, color, rings):
    axis = end - start
    sleeve = m.lathe(
        name, start, [(t * axis.length, r * width) for t, width in rings], color
    )
    sleeve.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
    sleeve.modifiers.new("Fold", "SUBSURF").render_levels = 2


def waist_apron(m, b):
    w = b.width
    d = 0.79 * w
    cloth = b.cloth["trim"]
    m.lathe(
        "Apron tie",
        (0, 0, b.waist),
        [
            (-0.017, w * 1.06, d * 1.061),
            (-0.014, w * 1.10, d * 1.093),
            (0.011, w * 1.10, d * 1.097),
            (0.016, w * 1.055, d * 1.068),
        ],
        cloth,
    )
    # Fan the hem slightly away from the thighs.
    verts = []
    faces = []
    n = 24
    for i, t in enumerate((0, 0.015, 0.16, 0.66, 0.989, 1)):
        for j in range(n + 1):
            a = (j / n - 0.5) * 2.78
            x = w * sin(a) * (1.103 + 0.128 * t)
            y = -d * cos(a) * (1.105 + 0.21 * t) - 0.003 * t * cos(a * 9)
            z = b.waist - 0.003 - t * 0.165 + 0.007 * t * (a / 1.4) ** 4
            verts.append((x, y, z))
            if j and i:
                k = i * (n + 1) + j
                faces.append((k - 1, k, k - n - 1, k - n - 2))
    apron = m.mesh("Apron", verts, faces, (0, 0, 0), cloth)
    apron.modifiers.new("Folded cloth", "SOLIDIFY").thickness = 0.004
    apron.modifiers.new("Folded edge", "SUBSURF").render_levels = 2
    for side in (-1, 1):
        m.curve(
            "Knot",
            [
                (0, d * 1.086, b.waist),
                (side * 0.045, d * 1.24, b.waist + 0.012),
                (side * 0.046, d * 1.29, b.waist - 0.004),
                (0, d * 1.111, b.waist),
                (side * 0.031, d * 1.20, b.waist - 0.079),
            ],
            0.006,
            cloth,
        )
