"""Modular interiors, metres, +Z up. Wall pieces face -Y, with the back at Y=0."""

from math import cos, pi, sin, tau

from bakery import plant
from classroom_set import (
    CLAY,
    MAPLE,
    MILK,
    SKY,
    WOOD,
    books,
    clock,
    globe,
    pencil_pot,
    window,
)
from interaction_props import CREAM, GOLD, INK, JADE, RED, TEAL
from mathutils import Vector

LINEN = "FFE6BC"
OAK = "B96838"
SAGE = "9ABC96"
HONEY = "EFA750"


def floor(m):
    m.box("Plinth", (0, 0, -0.124), (4, 4, 0.204), TEAL, 0.085)
    m.box("Oak", (0, 0, -0.053), (3.962, 3.962, 0.077), WOOD, 0.036)
    for i in range(16):
        cuts = [-1.905, -1.53 + i % 4 * 0.34, 0.10 + i % 4 * 0.34, 1.905]
        for j in range(3):
            a, b = cuts[j : j + 2]
            m.box(
                "Parquet",
                ((a + b) / 2, (i - 7.5) * 0.238, -0.018),
                (b - a - 0.003, 0.235, 0.036),
                ("E3A66A", "EFB87B", "EAB477", "E0A469")[(i + 3 * j) % 4],
                0.004,
            )


def wall(m):
    m.box("Plaster", (0, 0.063, 1.325), (3.79, 0.126, 2.65), LINEN, 0.034)
    m.box("Top", (0, 0.062, 2.646), (3.795, 0.15, 0.069), CREAM, 0.024)
    for i in range(35):
        m.box(
            "Panel",
            ((i - 17) * 0.108, -0.012, 0.312),
            (0.106, 0.034, 0.622),
            SAGE,
            0.006,
        )
    for z in (0.04, 0.633):
        m.box("Trim", (0, -0.03, z), (3.79, 0.062, 0.072), TEAL, 0.012)


def lantern(m):
    m.rod("Arm", (0, 0, 0), (0, -0.384, 0), 0.016, OAK)
    m.rod("Cord", (0, -0.38, 0), (0, -0.38, -0.20), 0.006, INK)
    m.box("Bracket", (0, -0.016, 0), (0.086, 0.032, 0.13), WOOD)
    profile = [
        (-0.36, 0.066),
        (-0.327, 0.111),
        (-0.236, 0.165),
        (-0.18, 0.174),
        (-0.11, 0.158),
        (-0.027, 0.108),
        (0, 0.069),
    ]
    m.lathe("Silk", (0, -0.38, -0.2), profile, "F77740", 48)
    for i in range(12):
        a = i * tau / 12
        m.curve(
            "Rib",
            [(r * cos(a), -0.38 + r * sin(a), z - 0.2) for z, r in profile],
            0.004,
            "FFD680",
        )
    for z in (-0.568, -0.194):
        m.cyl("Cap", (0, -0.38, z), 0.077, 0.034, GOLD)
    m.cyl("Tassel", (0, -0.38, -0.656), 0.017, 0.139, RED)
    m.ball("Knot", (0, -0.38, -0.606), (0.028,) * 3, GOLD)


def arch(m):
    for x in (-0.463, 0.463):
        m.box("Stile", (x, 0, 0.825), (0.064, 0.379, 1.65), MAPLE, 0.016)
    m.box("Inset", (0, 0.159, 0.836), (0.925, 0.045, 1.636), OAK, 0.01)
    # A semicircular cabinet crown, with a continuous curved outer rim.
    for i in range(40):
        a = pi * i / 40
        b = pi * (i + 1) / 40
        pts = [
            (r * cos(t), y, 1.65 + r * sin(t))
            for y in (-0.19, 0.19)
            for t, r in [(a, 0.43), (a, 0.495), (b, 0.495), (b, 0.43)]
        ]
        m.mesh(
            "Arch",
            pts,
            [
                (0, 1, 2, 3),
                (7, 6, 5, 4),
                (4, 5, 1, 0),
                (5, 6, 2, 1),
                (6, 7, 3, 2),
                (7, 4, 0, 3),
            ],
            (0, 0, 0),
            MAPLE,
            False,
        )
    m.cyl("Arch inset", (0, 0.164, 1.65), 0.454, 0.046, OAK, n=64).rotation_euler.x = (
        pi / 2
    )
    for z in [0.084, 0.473, 0.862, 1.251, 1.64]:
        m.box("Shelf", (0, 0, z), (0.918, 0.395, 0.047), MAPLE, 0.008)
    for i in range(4):
        books(m, -0.38, -0.049, 0.108 + 0.389 * i, 7 + i % 3)
        for j in range(3):
            m.box(
                "Novel",
                (0.254 + i % 3 * 0.028, -0.048, 0.14 + 0.389 * i + 0.065 * j),
                (0.282 - i % 3 * 0.049, 0.208, 0.062),
                (TEAL, CLAY, MILK, GOLD)[(i + j) % 4],
                0.006,
            )
    plant(m, 0, -0.04, 1.664, 0.10)


def legs(m, x, y, z):
    for a in (-1, 1):
        for b in (-1, 1):
            m.rod(
                "Leg",
                (a * x, b * y, z),
                (a * (x + 0.036), b * (y + 0.03), 0.009),
                0.034,
                OAK,
            )


def bench(m):
    legs(m, 0.698, 0.165, 0.235)
    m.box("Frame", (0, 0, 0.22), (1.664, 0.552, 0.152), MAPLE, 0.046)
    m.box("Cushion", (0, -0.015, 0.366), (1.60, 0.537, 0.161), JADE, 0.076)
    m.box("Back", (0, 0.201, 0.521), (1.617, 0.153, 0.484), TEAL, 0.065)
    for i, x in enumerate((-0.512, 0.487)):
        o = m.box(
            "Pillow",
            (x, 0.024, 0.613),
            (0.391, 0.18, 0.382),
            (HONEY, "F19A7B")[i],
            0.089,
        )
        o.rotation_euler = (0.25, (-1) ** i * 0.166, (-1) ** i * 0.079)


def counter(m):
    m.box("Toe", (0, 0, 0.098), (1.34, 0.45, 0.196), OAK, 0.032)
    m.box("Case", (0, 0, 0.486), (1.42, 0.504, 0.812), TEAL, 0.048)
    for i in range(27):
        m.box(
            "Reed",
            ((i - 13) * 0.051, -0.255, 0.504),
            (0.033, 0.032, 0.721),
            JADE,
            0.015,
        )
    m.box("Worktop", (0, 0, 0.90), (1.528, 0.612, 0.088), MAPLE, 0.032)
    m.box("Badge", (0, -0.278, 0.512), (0.38, 0.041, 0.325), CREAM, 0.02)
    for s in [-1, 1]:
        m.box(
            "Pages", (s * 0.068, -0.305, 0.502), (0.13, 0.018, 0.153), TEAL, 0.009
        ).rotation_euler.y = -s * 0.16


def table(m):
    m.cyl("Foot", (0, 0, 0.03), 0.29, 0.06, WOOD, 0.018, 64)
    m.lathe(
        "Pedestal",
        (0, 0, 0.06),
        [(0, 0.151), (0.06, 0.104), (0.29, 0.091), (0.37, 0.19)],
        TEAL,
    )
    m.cyl("Tabletop", (0, 0, 0.453), 0.484, 0.066, MAPLE, 0.022, 64)


def stool(m):
    legs(m, 0.116, 0.116, 0.317)
    m.cyl("Seat", (0, 0, 0.315), 0.228, 0.063, WOOD, 0.018, 48)
    m.cyl("Velvet", (0, 0, 0.38), 0.225, 0.102, "EF9668", 0.038, 48)


def shelf(m):
    m.box("Shelf", (0, -0.149, 0), (1.52, 0.298, 0.06), MAPLE, 0.016)
    for x in (-0.58, 0.58):
        m.rod("Bracket", (x, -0.02, -0.20), (x, -0.215, -0.036), 0.019, OAK)


def rug(m):
    for i, (r, c) in enumerate(
        [(1, TEAL), (0.96, CREAM), (0.924, CLAY), (0.89, CREAM), (0.853, "EBB562")]
    ):
        m.cyl("Weave", (0, 0, 0.002 + i * 0.002), r * 0.85, 0.004, c, 0.001, 96)
    for i in range(16):
        a = i * tau / 16
        m.ball(
            "Petal",
            (0.556 * cos(a), 0.556 * sin(a), 0.011),
            (0.108, 0.041, 0.002),
            CREAM,
        ).rotation_euler.z = a + 0.28


def art(m):
    m.box("Frame", (0, -0.027, 0), (0.651, 0.054, 0.823), MAPLE, 0.016)
    m.box("Paper", (0, -0.054, 0), (0.576, 0.01, 0.747), MILK, 0.004)
    m.cyl("Sun", (0.061, -0.066, 0.123), 0.141, 0.012, CLAY, n=48).rotation_euler.x = (
        pi / 2
    )
    for i, c in enumerate((GOLD, JADE, TEAL)):
        for j in range(32):
            x = (j - 15.5) * 0.014
            h = 0.311 - i * 0.084 + 0.057 * cos(13 * x + i * 3)
            m.box(
                "Dunes",
                (x, -0.076 - i * 0.012, -0.281 + h / 2),
                (0.014, 0.012, h),
                c,
                0,
            )


def stack(m):
    for i, c in enumerate((TEAL, CREAM, RED)):
        for z, h, color in (
            (0.031, 0.052, "FFDFBA"),
            (0.003, 0.006, c),
            (0.059, 0.006, c),
        ):
            m.box(
                "Book", (0, 0, i * 0.062 + z), (0.317, 0.228, h), color, 0.003
            ).rotation_euler.z = (i - 1) * 0.113
        m.box(
            "Spine",
            (
                0.109 * sin((i - 1) * 0.113),
                -0.109 * cos((i - 1) * 0.113),
                i * 0.062 + 0.031,
            ),
            (0.317, 0.012, 0.062),
            c,
            0.005,
        ).rotation_euler.z = (i - 1) * 0.113


def flowers(m):
    m.lathe(
        "Vase",
        (0, 0, 0),
        [(0, 0.069), (0.037, 0.098), (0.122, 0.091), (0.181, 0.043), (0.223, 0.044)],
        SKY,
    )
    for i in range(7):
        a = i * 2.4
        v = Vector((0.133 * cos(a), 0.123 * sin(a), 0.374 + 0.079 * cos(i * 4)))
        m.rod("Stem", (0, 0, 0.172), v, 0.004, TEAL)
        for j in range(6):
            t = tau * j / 6
            m.ball(
                "Petal",
                v + Vector((0.033 * cos(t), 0, 0.033 * sin(t))),
                (0.025, 0.018, 0.026),
                (MILK, "FF946A", GOLD)[i % 3],
                12,
            )
        m.ball("Disk", v + Vector((0, -0.017, 0)), (0.024,) * 3, WOOD, 12)


# Stable IDs, Vietnamese names, placement and usable support rectangle (centre, width, depth).
PARTS = {
    "floor": ("Sàn gỗ", "base", floor, (0, 0, 0, 3.72, 3.72)),
    "wall": ("Tường ốp gỗ", "edge", wall, None),
    "window": ("Cửa sổ đồi xanh", "wall", window, None),
    "lantern": ("Đèn lồng", "wall", lantern, None),
    "arch": ("Kệ sách vòm", "floor", arch, None),
    "bench": ("Ghế băng", "floor", bench, None),
    "counter": ("Quầy sách", "floor", counter, (0, 0, 0.944, 1.50, 0.59)),
    "table": ("Bàn tròn", "floor", table, (0, 0, 0.486, 0.68, 0.68)),
    "stool": ("Ghế đôn", "floor", stool, None),
    "shelf": ("Kệ treo", "wall", shelf, (0, -0.149, 0.03, 1.50, 0.29)),
    "desk": ("Bàn học", "floor", None, (0, 0, 0.7425, 1.87, 0.77)),
    "chair": ("Ghế làm việc", "floor", None, None),
    "rug": ("Thảm hoa", "floor", rug, None),
    "art": ("Tranh đồi nắng", "wall", art, None),
    "books": ("Dãy sách", "surface", lambda m: books(m, -0.177, 0, 0, 7), None),
    "stack": ("Chồng sách", "surface", stack, (0, 0, 0.186, 0.266, 0.19)),
    "plant": ("Chậu lá", "surface", lambda m: plant(m, 0, 0, 0, 0.083), None),
    "pencils": ("Ống bút", "surface", lambda m: pencil_pot(m, 0, 0, 0), None),
    "clock": ("Đồng hồ", "wall", clock, None),
    "globe": ("Quả địa cầu", "surface", lambda m: globe(m, 0, 0, 0), None),
    "flowers": ("Bình hoa", "surface", flowers, None),
    "mug": ("Cốc sứ", "surface", None, None),
    "monitor": ("Màn hình", "surface", None, None),
    "keyboard": ("Bàn phím", "surface", None, None),
}
