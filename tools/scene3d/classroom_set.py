"""Cutaway classroom. The open faces are +X and -Y, Z is up, units are metres."""

import itertools
from math import cos, pi, sin, tau

from bakery import plant
from interaction_props import CREAM, GOLD, INK, JADE, RED, TEAL
from mathutils import Vector

WOOD = "C77E43"
MAPLE = "F1BB7B"
MILK = "FFF7DD"
CLAY = "DB7048"
PINE = "27564F"
SLATE = "294F50"
SKY = "9CDAD7"
MOSS = "7DAD65"
NAVY = "426589"
LILAC = "A493CC"
COLORS = (TEAL, GOLD, CLAY, CREAM, NAVY, MOSS, LILAC)


def books(m, x, y, z, n):
    for i in range(n):
        h = 0.235 + 0.071 * cos(i * 2.35)
        dx = x + i * 0.059
        m.box(
            "Binding",
            (dx, y, z + h / 2),
            (0.057, 0.17, h),
            COLORS[(2 * i + 1) % 7],
            0.009,
        )
        for a in (0.032, 0.051, h - 0.032):
            m.box(
                "Spine stamp",
                (dx, y - 0.085, z + a),
                (0.049, 0.004, 0.008),
                CREAM,
                0.002,
            )


def pencil_pot(m, x, y, z):
    m.cyl("Pencil cup", (x, y, z + 0.055), 0.047, 0.11, TEAL)
    for i in range(7):
        a = i * 2.4
        start = Vector((x, y, z + 0.014))
        axis = Vector((0.053 * cos(a), 0.053 * sin(a), 0.155 + 0.024 * cos(a * 2)))
        m.rod("Pencil", start, start + axis, 0.0067, COLORS[i])
        m.rod("Wood", start + axis, start + axis * 1.06, 0.0055, MAPLE)
        m.rod("Graphite", start + axis * 1.06, start + axis * 1.09, 0.003, INK)


def chalkboard(m):
    x = -0.395
    m.box("Board frame", (x, 1.535, 1.605), (2.30, 0.106, 1.32), WOOD, 0.044)
    m.box("Board bevel", (x, 1.474, 1.605), (2.207, 0.035, 1.238), MAPLE, 0.018)
    m.box("Green slate", (x, 1.451, 1.605), (2.15, 0.019, 1.18), "245854", 0.009)
    m.box("Chalk ledge", (x, 1.405, 1.006), (2.30, 0.156, 0.061), WOOD, 0.016)
    m.box("Eraser", (0.41, 1.394, 1.069), (0.202, 0.10, 0.063), MAPLE)
    m.box("Felt", (0.41, 1.394, 1.042), (0.205, 0.10, 0.018), INK)
    for i, c in enumerate([MILK, GOLD, SKY]):
        m.rod(
            "Chalk",
            (-1 + i * 0.16, 1.37, 1.049),
            (-0.9 + i * 0.16, 1.37, 1.049),
            0.012,
            c,
        )

    def line(points, color=MILK, r=0.009):
        m.curve("Chalk drawing", [(x + a, 1.434, b) for a, b in points], r, color)

    def circle(a, b, r, c):
        o = m.ring("Chalk circle", (0, 0, 0), r, 0.009, c)
        o.location = (x + a, 1.434, b)
        o.rotation_euler.x = pi / 2

    # A small Vietnamese landscape drawn on the slate.
    circle(-0.485, 1.884, 0.111, "FFDB82")
    for i in range(9):
        a = tau * i / 9
        line(
            [(-0.485 + cos(a) * k, 1.884 + sin(a) * k) for k in [0.154, 0.202]],
            "FFDB82",
            0.007,
        )
    line(
        [
            (-0.95, 1.37),
            (-0.75, 1.62),
            (-0.55, 1.51),
            (-0.22, 1.79),
            (0.05, 1.59),
            (0.19, 1.48),
        ],
        "BEE7C6",
    )
    line(
        [
            (-0.95, 1.32),
            (-0.35, 1.48),
            (-0.05, 1.42),
            (0.25, 1.39),
            (0.63, 1.45),
            (0.95, 1.35),
        ]
    )
    for dx, dz in [(-0.49, 1.21), (-0.17, 1.27), (0.32, 1.20), (0.56, 1.29)]:
        line([(dx - 0.128, dz), (dx, dz - 0.01), (dx + 0.077, dz)], SKY, 0.007)
    for pts in [
        [(0.22, 1.52), (0.23, 1.68)],
        [(0.64, 1.52), (0.63, 1.68)],
        [(0.18, 1.51), (0.66, 1.51)],
        [(0.102, 1.64), (0.23, 1.77), (0.43, 1.924), (0.62, 1.77), (0.743, 1.64)],
        [(0.39, 1.51), (0.39, 1.66), (0.48, 1.66), (0.48, 1.51)],
    ]:
        for a, b in itertools.pairwise(pts):
            line([a, b], CREAM)
    for a, b in [(0.04, 1.97), (0.76, 1.917), (0.80, 1.758)]:
        line(
            [
                (a - 0.075, b),
                (a - 0.028, b),
                (a, b - 0.036),
                (a + 0.033, b),
                (a + 0.079, b),
            ],
            MILK,
            0.007,
        )


def window(m):
    # Recessed sky panel with hills, cloud clusters and mullions.
    def plank(label, x, y, z, w, h, c):
        m.box(label, (x, y, z), (0.052, w, h), c, 0.014)

    plank("Inset", -1.922, -0.17, 1.58, 1.99, 1.61, WOOD)
    plank("Sky", -1.884, -0.17, 1.58, 1.87, 1.49, "B8E6E6")
    for i in range(4):
        y = -0.86 + 0.45 * i
        m.ball(
            "Hills",
            (-1.84, y, 1.006),
            (0.019, 0.30, 0.24 + 0.061 * sin(3.8 * i)),
            (MOSS, "7EB9A1")[i % 2],
        )
        if i % 2 == 0:
            for j in range(3):
                m.ball(
                    "Cloud",
                    (-1.845, y + 0.117 * j, 1.81 + i * 0.083),
                    (0.018, 0.132, 0.055 + 0.038 * (j == 1)),
                    MILK,
                )
    for y in (-1.119, -0.492, 0.154, 0.78):
        plank("Mullion", -1.797, y, 1.58, 0.049, 1.58, CREAM)
    for z in (0.829, 1.72, 2.333):
        plank("Rail", -1.796, -0.17, z, 1.969, 0.047, CREAM)
    m.box("Sill", (-1.782, -0.17, 0.83), (0.32, 2.17, 0.092), MAPLE, 0.025)
    m.rod("Curtain pole", (-1.693, -1.362, 2.424), (-1.693, 1.02, 2.424), 0.023, WOOD)
    for s in (-1, 1):
        for i in range(5):
            y = -0.17 + s * (0.73 + i * 0.087)
            m.lathe(
                "Drape",
                (-1.73 + 0.035 * (i % 2), y, 0.925),
                [
                    (0, 0.058, 0.064),
                    (0.37, 0.046, 0.05, s * 0.074),
                    (0.54, 0.044, 0.046, s * 0.084),
                    (1.21, 0.054, 0.067),
                    (1.49, 0.054, 0.064),
                ],
                ("E78154", "F89762")[i % 2],
                20,
            )
            m.ring("Tab", (0, 0, 0), 0.048, 0.012, WOOD).rotation_euler.y = pi / 2
            m.group.objects[-1].location = (-1.696, y, 2.428)
        m.box(
            "Tie", (-1.64, -0.17 + s * 1.00, 1.428), (0.077, 0.443, 0.085), GOLD, 0.027
        )
    for y, size in [(-0.651, 0.075), (0.31, 0.10)]:
        plant(m, -1.713, y, 0.881, size)


def clock(m):
    x, y, z = 1.28, 1.51, 2.093
    for r, dy, c in [(0.276, 0, CLAY), (0.24, -0.058, CREAM)]:
        m.cyl("Clock", (x, y + dy, z), r, 0.074, c, 0.013, 64).rotation_euler.x = pi / 2
    for i in range(12):
        t = tau * i / 12
        m.ball(
            "Dial",
            (x + 0.2 * cos(t), 1.41, z + 0.2 * sin(t)),
            (0.012, 0.009, 0.012),
            PINE,
        )
    for dx, dz in [(0.118, 0.081), (-0.076, 0.081)]:
        m.rod("Hand", (x, 1.40, z), (x + dx, 1.4, z + dz), 0.014, PINE)
    m.ball("Pin", (x, 1.38, z), (0.027, 0.02, 0.027), CLAY)


def shell(m):
    m.box("Backdrop", (0, 0, -0.285), (200, 200, 0.1), "F6DEC3", 0)
    m.box("Base", (0, 0, -0.113), (4.20, 3.62, 0.218), PINE, 0.081)
    m.box("Oak edge", (0, 0, -0.037), (4.16, 3.58, 0.095), MAPLE, 0.038)
    for i in range(14):
        for j in range(3):
            boundaries = [-2.02, -1.21 + 0.38 * (i % 3), 0.28 + 0.38 * (i % 3), 2.02]
            a, b = boundaries[j : j + 2]
            m.box(
                "Board",
                ((a + b) / 2, -1.624 + 0.249 * i, -0.008),
                (b - a - 0.004, 0.245, 0.036),
                ("D79A62", "E5A86A", "EFB97B", "EAB072")[(i + j * 3) % 4],
                0.006,
            )
    m.box("Window wall", (-2, 0, 1.316), (0.139, 3.49, 2.65), "FFE7BD", 0.052)
    m.box("Slate wall", (0, 1.659, 1.316), (4.11, 0.146, 2.65), "F9D7A4", 0.052)
    for x, y, w, d in [(-2, -0.083, 0.156, 3.322), (0, 1.659, 4.137, 0.163)]:
        m.box("Coping", (x, y, 2.645), (w, d, 0.078), CREAM, 0.029)
    for i in range(25):
        m.box(
            "Wainscot",
            (-1.914, -1.65 + i * 0.134, 0.386),
            (0.048, 0.132, 0.764),
            JADE,
            0.009,
        )
    for i in range(30):
        m.box(
            "Wainscot",
            (-1.863 + i * 0.132, 1.545, 0.386),
            (0.13, 0.057, 0.764),
            JADE,
            0.009,
        )
    for z in (0.062, 0.751):
        m.box("Trim", (-1.87, -0.06, z), (0.095, 3.32, 0.076), TEAL, 0.012)
        m.box("Trim", (0.05, 1.503, z), (3.95, 0.085, 0.076), TEAL, 0.012)
    # Woven oval with inset borders.
    for i, (r, c) in enumerate(
        [
            (1, "F6CC89"),
            (0.964, CLAY),
            (0.922, CREAM),
            (0.876, "80B6A5"),
            (0.822, "6DA997"),
        ]
    ):
        m.lathe(
            "Rug",
            (-0.34, -0.25, 0.012 + i * 0.0017),
            [(0, 1.482 * r, 1.232 * r), (0.002, 1.482 * r, 1.232 * r)],
            c,
            80,
        )
    m.box("Corner post", (-1.90, 1.512, 1.315), (0.095, 0.097, 2.63), MAPLE, 0.016)
    for i in range(3):
        x = 1.045 + i * 0.287
        z = 1.37 + 0.04 * sin(i * 3.5)
        m.box(
            "Student art", (x, 1.561, z), (0.24, 0.011, 0.314), MILK, 0.005
        ).rotation_euler.y = (i - 1) * 0.085
        m.box("Tape", (x, 1.55, z + 0.151), (0.084, 0.01, 0.042), GOLD)
        m.ball(
            "Flower disk",
            (x, 1.545, z + 0.025),
            (0.076, 0.009, 0.076),
            (CLAY, GOLD, SKY)[i],
        )
        m.rod("Stem", (x, 1.53, z - 0.115), (x, 1.53, z + 0.01), 0.007, PINE)
        m.ball(
            "Leaf", (x - 0.03, 1.53, z - 0.07), (0.041, 0.008, 0.02), MOSS
        ).rotation_euler.y = 0.52
    window(m)
    chalkboard(m)
    clock(m)
    plant(m, 1.73, 1.157, 0.011, 0.177)
    # Low wall shelf of picture books.
    for z in (0.131, 0.74):
        m.box("Shelf", (-1.691, -0.238, z), (0.427, 2.12, 0.058), MAPLE, 0.017)
    for y in (-1.27, -0.26, 0.79):
        m.box("Upright", (-1.697, y, 0.424), (0.404, 0.058, 0.603), WOOD)
    for i in range(11):
        y = -1.183 + i * 0.081
        h = 0.378 + 0.058 * cos(i * 1.53)
        m.box("Large book", (-1.67, y, 0.16 + h / 2), (0.249, 0.078, h), COLORS[i % 7])
        m.box("Mark", (-1.544, y, 0.232), (0.008, 0.059, 0.028), CREAM, 0.002)
    m.box("Linen basket", (-1.645, 0.223, 0.338), (0.295, 0.734, 0.35), "E39559", 0.035)
    m.box("Basket grip", (-1.492, 0.223, 0.371), (0.016, 0.224, 0.068), WOOD)
    plant(m, -1.49, 1.127, 0.01, 0.196)


def globe(m, x, y, z):
    m.cyl("Globe base", (x, y, z + 0.024), 0.139, 0.048, PINE, 0.013)
    m.rod("Globe support", (x, y, z + 0.035), (x, y, z + 0.155), 0.025, WOOD)
    center = Vector((x, y, z + 0.345))
    m.ball("Ocean", center, (0.22,) * 3, "4E9FA6", 48)
    for t, h, dx, dy in [
        (-1.66, 0.45, 0.124, 0.076),
        (-1.45, 0.13, 0.076, 0.081),
        (-1.67, -0.33, 0.064, 0.114),
        (-0.48, 0.32, 0.098, 0.138),
        (-0.29, -0.51, 0.117, 0.068),
        (-0.72, 0.69, 0.07, 0.048),
    ]:
        normal = Vector((cos(t) * cos(h), sin(t) * cos(h), sin(h)))
        obj = m.ball(
            "Continent",
            center + 0.189 * normal,
            (dx, dy, 0.039),
            MOSS if h < 0.18 else "A6C668",
        )
        obj.rotation_euler = normal.to_track_quat("Z", "Y").to_euler()
    m.ring("Meridian", (0, 0, 0), 0.254, 0.012, GOLD).rotation_euler = (
        pi / 2,
        0.27,
        0.31,
    )
    m.group.objects[-1].location = center
    axis = Vector((0.26, 0.08, 0.962))
    m.rod("Globe axis", center - axis * 0.277, center + axis * 0.277, 0.011, WOOD)


def foreground(m):
    x, y = 1.155, -1.15
    for s in (-1, 1):
        for t in (-1, 1):
            m.cyl("Foot", (x + s * 0.52, y + t * 0.145, 0.082), 0.042, 0.143, WOOD)
    m.box("Cabinet back", (x, y + 0.18, 0.364), (1.24, 0.048, 0.45), TEAL)
    for z in (0.149, 0.574):
        m.box("Shelf", (x, y, z), (1.28, 0.438, 0.066), MAPLE, 0.019)
    for offset in (-0.596, -0.056, 0.596):
        m.box("Side", (x + offset, y, 0.355), (0.055, 0.416, 0.436), WOOD, 0.012)
    books(m, 0.68, y - 0.086, 0.183, 7)
    m.box("Tray", (1.439, y - 0.047, 0.315), (0.521, 0.32, 0.27), CLAY, 0.03)
    m.box("Handle", (1.439, y - 0.212, 0.357), (0.169, 0.019, 0.044), CREAM)
    globe(m, 1.39, -1.151, 0.61)
    for i, c in enumerate([TEAL, CREAM, RED]):
        m.box(
            "Workbook", (0.813, -1.152, 0.641 + i * 0.063), (0.36, 0.265, 0.062), c
        ).rotation_euler.z = 0.08 * (i - 1)
    plant(m, 0.813, -1.15, 0.798, 0.069)
    plant(m, 1.727, -0.61, 0.01, 0.154)
