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
                (0.011, w * 1.022, d * 1.022),
                (0.013, w, d),
            ],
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
                    0.021,
                    top,
                )
                m.curve(
                    "Cord",
                    [
                        (s * 0.018, -0.079, high - 0.009),
                        (s * 0.016, -d * 1.075, high - 0.035),
                        (s * 0.02, -d * 1.05, high - 0.083),
                    ],
                    0.0035,
                    CREAM,
                )
                m.cyl("Tip", (s * 0.02, -d * 1.05, high - 0.085), 0.004, 0.011, GOLD)
            m.box(
                "Front pocket",
                (0, -d * 0.981, low + 0.052),
                (0.135, 0.017, 0.071),
                top,
                0.012,
            )
            for s in (-1, 1):
                m.rod(
                    "Pocket binding",
                    (s * 0.049, -d * 1.055, low + 0.088),
                    (s * 0.068, -d, low + 0.047),
                    0.0038,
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
    if style in ("bakery", "overalls"):
        apron = style == "bakery"
        cloth = trim if apron else pants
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
        if apron:
            m.box(
                "Apron",
                (0, -d * 0.967, low - 0.046),
                (0.216, 0.032, 0.178),
                cloth,
                0.015,
            )
        m.box(
            "Pouch",
            (0, -d - 0.014, low + (-0.055 if apron else 0.083)),
            (0.092, 0.013, 0.055),
            cloth,
            0.006,
        )
    if style in ("jacket", "knit", "polo", "bakery"):
        x, y, z = 0.049, -d * 0.978, high - 0.064
        if style == "bakery":
            x, y, z = 0, -d - 0.015, low + h * 0.571
        for s in (-1, 1):
            m.ball(
                "Sprout",
                (x + s * 0.007, y, z + s * 0.002),
                (0.006, 0.004, 0.012),
                top if style == "bakery" else CREAM,
            ).rotation_euler.y = s * 0.71


def leg(m, b, s):
    x = s * b.hip
    pants = b.colors[2]
    shoe = b.cloth["shoe"]
    w = b.hip * 0.958
    rolled = b.style in ("hoodie", "jacket", "overalls")
    ankle = 0.081
    cuff = 0.119 if rolled else 0.089
    # Meet on a broad flat inseam at the pelvis. Keep the shins separate.
    rows = [
        (cuff, w * 0.80, w * 0.94),
        (cuff + 0.019, w * 0.852, w * 1.01),
        (b.knee, w * 0.902, w * 1.034),
        (b.waist - 0.105, w * 0.973, w * 1.19),
        (b.waist - 0.074, w * 1.03, w * 1.24),
        (b.waist - 0.057, w * 1.17, w * 1.37),
        (b.waist - 0.018, w * 1.48, w * 1.43),
        (b.waist + 0.007, w * 1.41, w * 1.36),
    ]
    vertices = []
    faces = []
    n = 40
    for i, (z, rx, ry) in enumerate(rows):
        for j in range(n):
            theta = tau * j / n
            dx = rx * cos(theta)
            if i >= 4:
                center = max(0.011, b.hip + 0.98 * w - rx)
                dx = max(-0.001, center + dx * s) * s - x
            vertices.append((dx, sin(theta) * ry, z))
            if i:
                a = (i - 1) * n + j
                k = (i - 1) * n + (j + 1) % n
                faces.append((a, k, k + n, a + n))
    faces.extend(
        [tuple(reversed(range(n))), tuple(range(len(vertices) - n, len(vertices)))]
    )
    m.mesh("Trousers", vertices, faces, (x, 0, 0), pants).modifiers.new(
        "Soft fold", "SUBSURF"
    ).render_levels = 2
    if rolled:
        m.cyl(
            "Cuff",
            (x, 0, cuff),
            w * 0.984,
            0.038,
            "7692AE" if b.style in ("hoodie", "jacket") else pants,
        )
    m.cyl("Sock", (x, 0, ankle), w * 0.697, 0.084, CREAM)
    m.box("Sole", (x, -0.027, 0.013), (w * 1.889, 0.167, 0.026), CREAM, 0.012)
    m.box("Sneaker", (x, -0.026, 0.043), (w * 1.855, 0.161, 0.062), shoe, 0.031)
    m.ball("Tongue", (x, -0.014, 0.062), (w * 0.829, 0.051, 0.037), shoe)
    for i in range(2):
        m.rod(
            "Lace",
            (x - 0.024, -0.066 + i * 0.014, 0.078 + i * 0.009),
            (x + 0.024, -0.066 + i * 0.014, 0.078 + i * 0.009),
            0.004,
            CREAM,
        )
    m.box("Heel tab", (x, 0.046, 0.063), (0.032, 0.013, 0.051), b.colors[0], 0.006)
    for sign in (-1, 1):
        m.rod(
            "Shoe welt",
            (x + sign * w * 0.922, -0.004, 0.033),
            (x + sign * w * 0.922, -0.034, 0.052),
            0.004,
            b.colors[0],
        )


def arm(m, b, s, section):
    a, e, w = b.arm(s)
    top, trim, _ = b.colors
    r = b.arm_r
    skin = b.look["skin"]
    long = b.style in ("hoodie", "jacket", "knit", "cardigan")
    if section == "Upper":
        m.ball("Shoulder", a, (r,) * 3, top)
        stop = e if long else a.lerp(e, 0.703)
        m.rod("Sleeve", a, stop, r, top)
        if not long:
            m.rod("Sleeve turn", stop, a.lerp(e, 0.841), r * 1.02, trim)
            m.rod("Upper arm", a.lerp(e, 0.725), e, r * 0.758, skin)
    elif section == "Forearm":
        m.ball("Elbow", e, (r * (1 if long else 0.758),) * 3, top if long else skin)
        m.curve(
            "Forearm",
            [e, e.lerp(w, 0.436), e.lerp(w, 0.855) if long else w],
            r if long else r * 0.758,
            top if long else skin,
            [1, 1.05 if long else 0.98, 0.899 if long else 0.724],
        )
        if long:
            m.rod("Wrist rib", e.lerp(w, 0.81), w, r * 0.863, trim)
    else:
        m.ball("Wrist", w, (r * 0.563,) * 3, skin)
        center = w + Vector((0, -0.009, -0.023))
        m.ball("Hand", center, (0.029, 0.021, 0.035), skin)
        for i, length in enumerate((0.03, 0.039, 0.042, 0.035)):
            x = (i - 1.5) * s * 0.012
            p = center + Vector((x * 1.18, -0.006, -length - 0.006))
            m.rod("Finger", center + Vector((x, 0, -0.012)), p, 0.0075, skin)
            m.ball("Tip", p, (0.0075,) * 3, skin, 12)
        m.ball(
            "Thumb",
            center + Vector((-s * 0.025, -0.012, -0.005)),
            (0.012, 0.012, 0.021),
            skin,
        ).rotation_euler.y = s * 0.524
