"""An outdoor timber coffee counter on a tiled Sài Gòn sidewalk."""

from math import cos, pi, sin, tau
from random import Random

from mathutils import Vector

CREAM = "FFF0D6"
CORAL = "CA4930"
YELLOW = "F3AD43"
HONEY = "DC8744"
DARK = "643325"
WOOD = "92482D"
JADE = "176858"
DEEP = "123F3D"
BRASS = "D89134"


def sign(m):
    # Raised porcelain cup emblem with two coils of steam.
    x, y, z = -1.685, 0.138, 1.978
    m.rod("Bracket", (x, 1.3, z + 0.35), (x, y, z + 0.35), 0.022, DEEP)
    m.rod("Chain", (x, y, z + 0.24), (x, y, z + 0.35), 0.014, BRASS)
    m.rod("Enamel", (x, y - 0.044, z), (x, y + 0.04, z), 0.319, JADE)
    m.curve(
        "Gilding",
        [
            (x + 0.291 * cos(i * tau / 24), y - 0.045, z + 0.291 * sin(i * tau / 24))
            for i in range(25)
        ],
        0.011,
        "FFC464",
    )
    m.lathe(
        "Cup pictogram",
        (x - 0.018, y - 0.046, z - 0.129),
        [(0, 0.065, 0.015), (0.027, 0.105, 0.017), (0.132, 0.134, 0.017)],
        CREAM,
    )
    m.curve(
        "Handle",
        [
            (x + 0.101, y - 0.047, z - 0.026),
            (x + 0.178, y - 0.047, z - 0.034),
            (x + 0.101, y - 0.047, z - 0.1),
        ],
        0.015,
        CREAM,
    )
    m.box("Saucer", (x - 0.012, y - 0.05, z - 0.147), (0.32, 0.025, 0.022), CREAM)
    for dx in [-0.081, 0.006, 0.076]:
        m.curve(
            "Steam",
            [
                (x + dx, y - 0.05, z + 0.034),
                (x + dx + 0.018, y - 0.05, z + 0.087),
                (x + dx - 0.01, y - 0.05, z + 0.16),
            ],
            0.013,
            "FFCE72",
            [0.5, 1, 0.4],
        )


def facade(m, assets):
    m.box("Ochre plaster", (-0.745, 1.405, 1.33), (4.91, 0.26, 2.66), YELLOW, 0.03)
    m.box("Cap", (-0.745, 1.41, 2.648), (5, 0.34, 0.088), HONEY)
    m.box("Cornice", (-0.745, 1.195, 2.55), (4.94, 0.17, 0.115), CREAM)
    m.box("Wainscot", (-0.745, 1.227, 0.284), (4.93, 0.13, 0.568), JADE)
    m.box("Skirting", (-0.745, 1.151, 0.057), (4.93, 0.098, 0.114), DEEP)
    m.box("Trim", (-0.745, 1.15, 0.57), (4.92, 0.093, 0.061), CREAM)
    for x in (-3.08, -1.49, 1.54):
        m.box("Pilaster", (x, 1.225, 1.31), (0.142, 0.14, 2.555), "FFD27C")
        for h in (0.19, 2.38):
            m.box("Molding", (x, 1.192, h), (0.204, 0.19, 0.156), CREAM)
    # Segmental top of the twin shutters.
    x = -2.31
    m.rod("Fanlight", (x, 1.165, 1.694), (x, 1.27, 1.694), 0.532, DEEP)
    for t in (0.17, 0.34, 0.5, 0.66, 0.83):
        m.rod(
            "Radial muntin",
            (x, 1.131, 1.69),
            (x + 0.53 * cos(pi * t), 1.131, 1.69 + 0.53 * sin(pi * t)),
            0.014,
            "49A189",
        )
    m.curve(
        "Arch",
        [
            (x + 0.565 * cos(pi * i / 18), 1.145, 1.69 + 0.565 * sin(pi * i / 18))
            for i in range(19)
        ],
        0.054,
        CREAM,
    )
    m.box("Frame", (x, 1.181, 1.184), (1.22, 0.154, 1.142), CREAM)
    for s in (-1, 1):
        u = x + s * 0.266
        m.box("Shutter", (u, 1.094, 1.169), (0.516, 0.116, 1.064), JADE)
        for j in range(11):
            m.box(
                "Slat", (u, 1.022, 0.723 + 0.088 * j), (0.432, 0.047, 0.087), "318977"
            ).rotation_euler.x = -0.4
        m.ball("Pull", (x + s * 0.065, 0.986, 1.154), (0.024, 0.024, 0.024), BRASS)
    m.box("Window sill", (x, 1.066, 0.612), (1.342, 0.363, 0.084), CREAM)
    m.instance(assets["succulent"], "Sill succulent", (-2.716, 1.021, 0.654), 0.51)
    m.instance(assets["pot_B"], "Sill pot", (-1.982, 1.03, 0.654), 0.37)
    # Service opening, fluted wood, pale stone and overhead canopy.
    m.box("Recess", (0, 1.199, 1.5), (2.67, 0.167, 1.932), "65392E")
    for j in range(21):
        m.box(
            "Panel", (-1.22 + 0.122 * j, 1.106, 1.495), (0.115, 0.048, 1.62), "794432"
        )
    for z in (1.335, 1.764):
        m.box("Shelf", (0, 0.982, z), (2.54, 0.296, 0.054), HONEY)
    for i in range(8):
        x = -1.088 + i * 0.307
        m.cyl("Tea tin", (x, 0.999, 1.89), 0.087, 0.195, [JADE, CORAL, CREAM][i % 3])
        m.cyl("Lid", (x, 0.999, 1.995), 0.092, 0.031, BRASS)
        m.rod("Seal", (x, 0.913, 1.89), (x, 0.903, 1.89), 0.033, CREAM)
    for i in range(5):
        x = -1.069 + i * 0.209
        m.instance(assets["mug"], "Cups", (x, 0.963, 1.366), 0.66)
    for i in range(4):
        x = 0.205 + i * 0.282
        m.lathe(
            "Roast",
            (x, 0.964, 1.362),
            [(0, 0.086), (0.02, 0.096), (0.2, 0.096), (0.242, 0.071)],
            ["A8552C", "C77435", "8C482C", "B36437"][i],
        )
        m.cyl("Jar lid", (x, 0.964, 1.62), 0.084, 0.035, CREAM)
        m.box("Label", (x, 0.871, 1.477), (0.107, 0.012, 0.083), "FFDDA0")
    m.box("Counter", (0, 0.724, 0.43), (2.745, 0.645, 0.86), JADE, 0.036)
    for j in range(32):
        m.box(
            "Flute",
            (-1.307 + j * 0.084, 0.397, 0.454),
            (0.065, 0.048, 0.76),
            "277964",
            0.022,
        )
    m.box("Kick", (0, 0.407, 0.073), (2.776, 0.097, 0.126), DARK)
    m.box("Edging", (0, 0.708, 0.856), (2.835, 0.763, 0.082), HONEY, 0.031)
    m.box("Stone", (0, 0.696, 0.923), (2.9, 0.79, 0.079), CREAM, 0.029)
    # Grinder, cups and phin.
    m.box("Grinder base", (-1.06, 0.673, 0.999), (0.291, 0.327, 0.075), DEEP)
    m.box("Grinder", (-1.06, 0.73, 1.177), (0.243, 0.207, 0.321), DEEP, 0.038)
    m.cyl("Grinder rim", (-1.06, 0.73, 1.35), 0.137, 0.047, BRASS)
    m.lathe(
        "Hopper",
        (-1.06, 0.73, 1.37),
        [(0, 0.073), (0.112, 0.124), (0.224, 0.124)],
        "4C2923",
    )
    m.cyl("Hopper cap", (-1.06, 0.73, 1.608), 0.134, 0.037, DEEP)
    m.rod("Dial", (-1.06, 0.641, 1.224), (-1.06, 0.591, 1.224), 0.053, BRASS)
    for i in range(3):
        m.instance(
            assets["prop_phin_filter"], "Brewing", (-0.445 + 0.219 * i, 0.622, 0.963)
        )
    m.instance(assets["succulent"], "Basil", (1.153, 0.716, 0.963), 0.669)
    for i in range(3):
        m.cyl("Stack", (0.494 + i * 0.146, 0.59, 1.057), 0.059, 0.19, CREAM)
        for j in range(5):
            m.ring(
                "Rims", (0.494 + i * 0.146, 0.59, 1.123 + j * 0.013), 0.06, 0.005, HONEY
            )
    for j in range(13):
        x = -1.248 + 0.208 * j
        color = CORAL if j % 2 == 0 else CREAM
        m.box(
            "Stripe", (x, 0.669, 2.397), (0.209, 1.193, 0.069), color, 0.015
        ).rotation_euler.x = 0.29
        m.box("Valance", (x, 0.097, 2.163), (0.209, 0.053, 0.141), color)
        m.rod("Scallop", (x, 0.071, 2.095), (x, 0.123, 2.095), 0.104, color)
    sign(m)


def plant(m, x, y, seed):
    rand = Random(seed)
    m.lathe(
        "Terracotta",
        (x, y, 0),
        [(0, 0.176), (0.034, 0.19), (0.363, 0.236), (0.37, 0.251), (0.426, 0.25)],
        CORAL,
    )
    m.ring("Planter trim", (x, y, 0.36), 0.23, 0.011, "FED87A")
    m.cyl("Soil", (x, y, 0.423), 0.228, 0.016, DARK)
    for i in range(24):
        t = i * 2.4
        start = Vector((x + 0.115 * cos(t), y + 0.115 * sin(t), 0.43))
        end = start + Vector((0.245 * cos(t), 0.245 * sin(t), rand.uniform(0.18, 0.48)))
        m.rod("Stem", start, end, 0.008, JADE)
        leaf = m.ball(
            "Leaf",
            start.lerp(end, 0.61),
            (0.081, 0.036, (end - start).length * 0.53),
            [JADE, "3C9659", "89B945"][i % 3],
            12,
        )
        leaf.rotation_euler = (end - start).to_track_quat("Z", "Y").to_euler()
        if i % 3 == 0:
            m.ball("Marigold", end, (0.071, 0.068, 0.066), "FFB324", 12)


def flowers(m):
    rand = Random(286)
    # A flowering tree at the end of the pavement.
    x, y = 2.567, 0.982
    m.lathe(
        "Tree pot",
        (x, y, 0),
        [(0, 0.293), (0.06, 0.316), (0.49, 0.399), (0.563, 0.391)],
        "AB543C",
    )
    m.ring("Planter", (x, y, 0.505), 0.385, 0.033, "E1905C")
    m.cyl("Soil", (x, y, 0.555), 0.358, 0.017, DARK)
    m.curve(
        "Trunk",
        [
            (x, y, 0.5),
            (x - 0.065, y, 1.041),
            (x + 0.106, y, 1.514),
            (x + 0.057, y, 2.319),
        ],
        0.098,
        WOOD,
        [1.17, 1, 0.76, 0.43],
    )
    for i in range(8):
        t = i * 2.399
        w = 0.51 if i < 6 else 0.221
        u, v = x + w * cos(t), y + w * sin(t) * 0.69
        z = 1.941 + rand.uniform(-0.12, 0.26) + (i // 6) * 0.469
        m.curve(
            "Branch",
            [(x + 0.05, y, 1.39), (u, v, z - 0.313), (u, v, z + 0.035)],
            0.039,
            WOOD,
            [1.25, 1, 0.38],
        )
        m.ball(
            "Crown",
            (u, v, z),
            (0.494, 0.432, 0.386),
            ["2B7C50", "428E50", "76A940"][i % 3],
        )
        for j in range(15):
            a = j * 2.399
            p = Vector(
                (u + 0.438 * cos(a), v + 0.377 * sin(a), z + rand.uniform(-0.209, 0.31))
            )
            leaf = m.ball(
                "Foliage",
                p,
                (0.181, 0.131, 0.14),
                ["4D994F", "2C8153", "88B83E", "598F41"][j % 4],
                12,
            )
            leaf.rotation_euler.y = rand.uniform(-0.9, 0.9)
            if j % 3 == 0:
                m.ball(
                    "Hoa giấy",
                    p + Vector((0.01, -0.087, 0.085)),
                    (0.106, 0.09, 0.108),
                    ["ED4666", "FF8065"][j % 2],
                    12,
                )
    for i in range(43):
        u = -3.169 + i * 0.043
        v = 1.133 + rand.uniform(-0.116, 0.14)
        z = 2.633 + rand.uniform(-0.077, 0.119) - 0.94 * max(0, 1 - i / 10) ** 2
        for j in range(2):
            leaf = m.ball(
                "Vine",
                (u, v + j * 0.181, z),
                (0.162, 0.128, 0.142),
                [JADE, "409156", "94B93D"][i % 3],
                12,
            )
            leaf.rotation_euler.y = rand.uniform(-1, 1)
        if i % 2 == 0:
            m.ball(
                "Bougainvillea",
                (u, v - 0.092, z + 0.044),
                (0.097, 0.077, 0.115),
                ["ED4863", "FF7880"][i % 4 == 0],
                12,
            )


def shop(m, assets, props):
    m.box("Studio", (0, 0, -0.252), (60, 60, 0.12), "D3E3D5")
    m.box("Pavement", (0, 0, -0.11), (6.58, 3.135, 0.164), "B26A46", 0.046)
    m.box("Inlay", (0, 0, -0.063), (6.591, 3.137, 0.033), "F8C774")
    for i in range(17):
        for j in range(8):
            x, y = (i - 8) * 0.386, (j - 3.5) * 0.39
            m.box(
                "Paver",
                (x, y, -0.017),
                (0.385, 0.389, 0.034),
                ["EBC695", "F7D9AB", "F0CF9E"][(i + j * 5) % 3],
                0.004,
            )
            if j == 0:
                m.box(
                    "Mosaic", (x, y, 0.001), (0.172, 0.172, 0.004), "BC6139", 0.002
                ).rotation_euler.z = pi / 4
                m.box(
                    "Inset", (x, y, 0.004), (0.097, 0.097, 0.003), CREAM, 0.001
                ).rotation_euler.z = pi / 4
    facade(m, assets)
    flowers(m)
    plant(m, -2.865, -0.903, 8)
    m.instance(
        assets["coffee"],
        "Side table",
        (-2.115, -0.145, -0.01037),
        props["coffee"]["scale"],
    )
    m.instance(
        assets["chair"],
        "Other seat",
        (-2.828, 0.026, -0.01369),
        props["chair"]["scale"],
        -pi / 2,
    )
    m.instance(assets["prop_caphe_suada"], "Second glass", (-2.19, -0.195, 0.4444))
    m.instance(assets["pot_B"], "Flowers", (-1.995, -0.106, 0.4444), 0.31)
    m.instance(assets["snake"], "Plant", (1.847, 0.755, 0), 0.462)
