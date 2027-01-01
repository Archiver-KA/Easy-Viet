"""Two posed, independently reusable character models for the greeting."""

from math import radians

from mathutils import Euler, Vector
from shapes import Model

CREAM = "FFF0CA"
GOLD = "EEAD43"
INK = "332135"


def head(m, lan, skin, hair):
    # Work around a common head origin so the expression and hair turn together.
    face = m.lathe(
        "Face",
        (0, 0, 0),
        [
            (-0.201, 0.038, 0.043, -0.029),
            (-0.193, 0.085, 0.096, -0.024),
            (-0.17, 0.127, 0.141, -0.017),
            (-0.128, 0.169, 0.164, -0.009),
            (-0.063, 0.192, 0.179),
            (0.014, 0.196, 0.181),
            (0.09, 0.181, 0.17),
            (0.155, 0.139, 0.132),
            (0.192, 0.072, 0.064),
            (0.202, 0.025, 0.021),
        ],
        skin,
        48,
    )
    mod = face.modifiers.new("Cheeks", "SUBSURF")
    mod.render_levels = 2
    for side in (-1, 1):
        x = side * 0.077
        m.ball("Ear", (side * 0.192, -0.005, -0.041), (0.035, 0.031, 0.047), skin)
        if lan:
            m.ball(
                "Earring", (side * 0.203, -0.028, -0.076), (0.014, 0.012, 0.015), GOLD
            )
        m.ball("Eyes", (x, -0.165, -0.038), (0.017, 0.014, 0.026), INK)
        m.ball("Light", (x - 0.004, -0.177, -0.03), (0.005, 0.004, 0.005), "FFFFEA")
        m.curve(
            "Brows",
            [
                (side * 0.05, -0.177, 0.015),
                (side * 0.08, -0.168, 0.026),
                (side * 0.111, -0.15, 0.019),
            ],
            0.008,
            hair,
            [0.52, 1, 0.26],
        )
        m.ball(
            "Blush", (side * 0.119, -0.139, -0.076), (0.027, 0.006, 0.012), "E58B72"
        ).rotation_euler.z = side * 0.73
    m.ball("Nose", (0, -0.177, -0.07), (0.015, 0.015, 0.014), skin)
    m.curve(
        "Smile",
        [(-0.043, -0.164, -0.102), (0, -0.171, -0.121), (0.043, -0.164, -0.102)],
        0.006,
        "873E37",
        [0.44, 1, 0.44],
    )
    m.ball("Crown", (0, 0.022, 0.078), (0.21, 0.197, 0.146), hair, 32)
    m.ball("Back hair", (0, 0.102, -0.005), (0.202, 0.123, 0.184), hair)
    if lan:
        m.ball("Low bun", (0, 0.221, -0.036), (0.147, 0.123, 0.13), hair, 32)
        for s in (-1, 1):
            m.curve(
                "Part",
                [
                    (-0.033, -0.115, 0.169),
                    (s * 0.088, -0.129, 0.13),
                    (s * 0.171, -0.081, 0.07),
                    (s * 0.186, 0.016, -0.019),
                    (s * 0.142, 0.147, -0.092),
                ],
                0.066,
                hair,
                [0.83, 1, 0.84, 0.48, 0.5],
            )
            m.curve(
                "Silver streak",
                [
                    (s * 0.135, -0.158, 0.114),
                    (s * 0.192, -0.115, 0.072),
                    (s * 0.211, -0.041, 0.03),
                ],
                0.007,
                "A48372",
                [0.2, 1, 0.2],
            )
        m.rod("Hairpin", (-0.156, 0.224, -0.094), (0.169, 0.224, 0.032), 0.008, GOLD)
        m.ball("Jade pin", (0.174, 0.224, 0.036), (0.019, 0.017, 0.024), "55B4A6")
    else:
        for i in range(3):
            m.curve(
                "Sweep",
                [
                    (0.139, -0.051, 0.132),
                    (0.081, -0.102, 0.173 - i * 0.024),
                    (-0.063 - i * 0.023, -0.106, 0.169 - i * 0.033),
                    (-0.194, -0.065, 0.071 - i * 0.018),
                ],
                0.072,
                hair,
                [0.57, 1.15, 1, 0.27],
            )
        m.curve(
            "Part",
            [(0.11, -0.082, 0.16), (0.172, -0.082, 0.109), (0.19, -0.063, 0.008)],
            0.052,
            hair,
            [0.73, 1, 0.35],
        )
        m.curve(
            "Cowlick",
            [(-0.04, 0, 0.185), (-0.062, 0.02, 0.247), (-0.119, 0.02, 0.255)],
            0.024,
            hair,
            [1, 0.66, 0.06],
        )


def build_person(group, lan, height):
    m = Model(group)
    skin = "E8A073" if lan else "F5B27D"
    hair = "493036" if lan else "64392C"
    blouse = "FFA437" if lan else "4685AB"
    trousers = "33425B" if lan else "C4915C"
    apron = "126659"
    for s in (-1, 1):
        x = s * 0.109
        m.lathe(
            "Trouser leg",
            (x, 0, 0),
            [
                (0.101, 0.088, 0.089),
                (0.112, 0.095, 0.094),
                (0.303, 0.081, 0.085),
                (0.458, 0.087, 0.098),
                (0.594, 0.106, 0.106),
                (0.71, 0.098, 0.09),
            ],
            trousers,
        )
        foot = (x, -0.035, 0.066)
        m.box(
            "Sole",
            (x, -0.035, 0.032),
            (0.173, 0.29, 0.064),
            "694735" if lan else CREAM,
            0.03,
        )
        m.box(
            "Shoes", foot, (0.171, 0.286, 0.115), "8A432F" if lan else "FAEFDB", 0.052
        )
        m.ball(
            "Heel",
            (x, 0.019, 0.095),
            (0.078, 0.089, 0.068),
            "8A432F" if lan else "FAEFDB",
        )
        if not lan:
            for j in range(2):
                m.box(
                    "Laces",
                    (x, -0.08 + j * 0.032, 0.125),
                    (0.083, 0.013, 0.011),
                    "B7C9C2",
                    0.005,
                )
            m.cyl("Cuff", (x, 0, 0.157), 0.096, 0.056, "E3B981")
    m.lathe(
        "Shirt",
        (0, 0, 0),
        [
            (0.61, 0.175, 0.114),
            (0.627, 0.203, 0.135),
            (0.697, 0.205, 0.145),
            (0.82, 0.179, 0.13),
            (0.953, 0.207, 0.15),
            (1.041, 0.226, 0.145),
            (1.088, 0.193, 0.119),
            (1.128, 0.104, 0.086),
        ],
        blouse,
    )
    m.cyl("Neck", (0, 0, 1.129), 0.077, 0.155, skin)
    if lan:
        m.lathe(
            "Apron skirt",
            (0, 0, 0),
            [
                (0.486, 0.244, 0.174),
                (0.503, 0.247, 0.175),
                (0.732, 0.207, 0.152),
                (0.836, 0.189, 0.139),
            ],
            apron,
        )
        m.box("Bib", (0, -0.137, 0.925), (0.259, 0.054, 0.286), apron, 0.027)
        m.box("Pocket", (0, -0.175, 0.655), (0.217, 0.021, 0.122), "248274")
        m.box("Hem", (0, -0.184, 0.703), (0.211, 0.01, 0.013), GOLD)
        for s in (-1, 1):
            m.curve(
                "Apron tie",
                [
                    (s * 0.113, -0.144, 0.998),
                    (s * 0.13, -0.092, 1.105),
                    (s * 0.15, 0.021, 1.108),
                    (s * 0.12, 0.112, 0.991),
                ],
                0.018,
                apron,
            )
            m.ball("Brass", (s * 0.102, -0.165, 1.028), (0.01, 0.007, 0.01), GOLD)
        m.ring("Scarf", (0, 0, 1.128), 0.094, 0.031, "CE4531")
        for i in (-1, 1):
            m.ball(
                "Scarf tails",
                (-0.074 + i * 0.021, -0.145, 1.066),
                (0.024, 0.022, 0.072),
                "E14931",
            ).rotation_euler.y = i * -0.43
    else:
        m.box("Backpack", (0, 0.176, 0.873), (0.39, 0.249, 0.50), "DC762D", 0.09)
        m.box("Back pocket", (0, 0.303, 0.839), (0.316, 0.087, 0.211), "F3A03B", 0.043)
        for s in (-1, 1):
            m.curve(
                "Strap",
                [
                    (s * 0.147, 0.196, 1.038),
                    (s * 0.16, 0.004, 1.114),
                    (s * 0.165, -0.118, 1.01),
                    (s * 0.159, -0.111, 0.83),
                    (s * 0.18, 0.088, 0.725),
                ],
                0.029,
                "DF7931",
            )
            lapel = m.box(
                "Collar",
                (s * 0.073, -0.128, 1.064),
                (0.109, 0.022, 0.084),
                "72AECA",
                0.01,
            )
            lapel.rotation_euler.y = -s * 0.57
        for z in (0.754, 0.835, 0.916, 1.0):
            m.ball("Buttons", (0, -0.148, z), (0.01, 0.012, 0.01), CREAM)
    for side in (-1, 1):
        start = len(group.objects)
        shoulder, elbow, wrist, palm, waving = arm_pose(lan, side)
        m.curve("Arm", [shoulder, elbow, wrist], 0.057, skin, [1.17, 1, 0.76])
        cuff = Vector(shoulder).lerp(Vector(elbow), 0.75)
        m.rod("Sleeve", shoulder, cuff, 0.087, blouse)
        m.ball("Shoulder", shoulder, (0.087, 0.088, 0.087), blouse)
        m.rod("Sleeve hem", cuff, Vector(cuff).lerp(Vector(elbow), 0.55), 0.088, CREAM)
        m.ball("Hand", palm, (0.055, 0.043, 0.06), skin)
        if waving:
            x, y, z = palm
            for i, h in enumerate((0.068, 0.093, 0.101, 0.083)):
                dx = (i - 1.5) * 0.024
                m.curve(
                    "Finger",
                    [
                        (x + dx, y, z + 0.014),
                        (x + dx * 1.3, y, z + h - 0.009),
                        (x + dx * 1.34, y + 0.003, z + h),
                    ],
                    0.014,
                    skin,
                    [1, 0.94, 0.39],
                )
            m.ball(
                "Thumb",
                (x - side * 0.049, y - 0.013, z + 0.016),
                (0.027, 0.024, 0.039),
                skin,
            ).rotation_euler.y = -side * 0.72
        for part in list(group.objects)[start:]:
            part["arm_side"] = side
    start = len(group.objects)
    head(m, lan, skin, hair)
    rot = Euler((radians(-10), 0, radians(-7 if lan else 8)))
    for obj in list(group.objects)[start:]:
        obj["head_part"] = True
        obj.location = rot.to_matrix() @ obj.location + Vector((0, 0, 1.353))
        obj.rotation_euler = (
            rot.to_matrix() @ obj.rotation_euler.to_matrix()
        ).to_euler()
    # Preserve the age reference height while using simplified diorama proportions.
    group["height_m"] = height
    group["scale_for_height"] = height / (1.58 if lan else 1.61)


def arm_pose(lan, side):
    waving = side == 1 if lan else side == -1
    shoulder = (side * 0.188, 0, 1.0)
    if waving:
        elbow = (side * 0.323, -0.043, 0.856)
        wrist = (side * 0.435, -0.16, 1.034)
        palm = (side * 0.445, -0.171, 1.078)
    elif lan:
        elbow = (-0.296, -0.023, 0.81)
        wrist = (-0.211, -0.14, 0.723)
        palm = (-0.173, -0.164, 0.716)
    else:
        elbow = (0.298, -0.045, 0.813)
        wrist = (0.191, -0.167, 0.952)
        palm = (0.164, -0.171, 0.989)
    return shoulder, elbow, wrist, palm, waving
