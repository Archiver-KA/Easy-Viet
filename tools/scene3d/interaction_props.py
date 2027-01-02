"""Small independent object hierarchies for the contact studies."""

from math import cos, sin, tau

from bakery import plant
from interactions import ANCHOR, BOOK, KEYSTEP, RADIUS, WIDTH, desk
from shapes import Model
from studio import link

CREAM = "FFF1CF"
TEAL = "28685F"
JADE = "73A28C"
RED = "CD5636"
GOLD = "F3AD41"
OAK = "CA8753"
INK = "28374A"


def node(m, name):
    ob = link(m.group, name, None, (0, 0, 0))
    ob.empty_display_size = 0.016
    ob.rotation_mode = "QUATERNION"
    return ob


def group(m, start, name):
    pieces = list(m.group.objects)[start:]
    root = node(m, name)
    for ob in pieces:
        ob.parent = root
    return root


def tea(m, z):
    m.cyl("Coaster", (0, -ANCHOR["tea"], z + 0.002), 0.046, 0.004, OAK)
    m.ring("Edge", (0, -ANCHOR["tea"], z + 0.004), 0.041, 0.0009, CREAM)
    start = len(m.group.objects)
    r = RADIUS
    m.lathe(
        "Celadon",
        (0, 0, 0),
        [
            (-0.031, 0.021),
            (-0.027, 0.022),
            (-0.026, 0.025),
            (-0.022, r),
            (0.030, r),
            (0.031, 0.026),
            (0.030, 0.024),
            (-0.024, 0.023),
        ],
        TEAL,
        48,
    )
    for h in (-0.021, 0.023, 0.028):
        m.ring("Gilt", (0, 0, h), r, 0.00074, GOLD)
    m.cyl("Tea", (0, 0, 0.024), 0.0245, 0.003, "944422")
    for i in range(5):
        a = i * tau / 5
        m.ball(
            "Plum blossom",
            (0.006 * cos(a), -r, 0.006 * sin(a)),
            (0.004, 0.0009, 0.004),
            CREAM,
        )
    m.ball("Pollen", (0, -0.0275, 0), (0.003, 0.001, 0.003), GOLD)
    group(m, start, "Cup")


def sticks(m, z):
    y = -ANCHOR["sticks"]
    m.lathe(
        "Porcelain",
        (0, y, z),
        [
            (0, 0.03),
            (0.004, 0.032),
            (0.009, 0.042),
            (0.023, 0.056),
            (0.039, 0.063),
            (0.041, 0.063),
            (0.041, 0.059),
            (0.02, 0.045),
        ],
        CREAM,
        48,
    )
    for h, r in [(0.005, 0.034), (0.032, 0.0605), (0.037, 0.0625)]:
        m.ring("Blue line", (0, y, z + h), r, 0.0013, "426987")
    m.cyl("Broth", (0, y, z + 0.035), 0.058, 0.004, "CA712C")
    for i in range(8):
        a = i * tau / 8
        m.ring(
            "Noodles",
            (0.023 * cos(a), y + 0.023 * sin(a), z + 0.038 + i * 0.00045),
            0.022,
            0.0014,
            "FFE1A3",
        )
        leaf = m.ball(
            "Basil",
            (0.04 * cos(a), y + 0.04 * sin(a), z + 0.043),
            (0.006, 0.011, 0.003),
            ("579244", "85AD46")[i % 2],
        )
        leaf.rotation_euler.z = a - 0.76
        m.ball(
            "Chilli",
            (0.031 * cos(a + 0.2), y + 0.031 * sin(a + 0.2), z + 0.044),
            (0.004, 0.004, 0.002),
            RED,
        )
    start = len(m.group.objects)
    m.ball("Fish ball", (0, 0, 0), (0.013, 0.012, 0.013), "F3A43F")
    m.ball("Chive", (0.001, 0, 0.0125), (0.006, 0.002, 0.0015), TEAL)
    group(m, start, "Bite")
    for suffix in (".L", ".R"):
        start = len(m.group.objects)
        m.lathe(
            "Bamboo stick",
            (0, 0, 0),
            [(0, 0.0015), (0.002, 0.002), (0.146, 0.003)],
            "67332A",
            16,
        )
        m.cyl("Lacquer", (0, 0, 0.139), 0.0032, 0.014, RED)
        for h in (0.131, 0.137):
            m.ring("Inlay", (0, 0, h), 0.0031, 0.0006, GOLD)
        group(m, start, "Stick" + suffix)


def jacket(m, x, y, z, w, h):
    m.box("Cloth cover", (x, y, z), (w, h, 0.004), TEAL, 0.002)
    m.box("Plate", (x, y, z + 0.002), (w * 0.73, h * 0.68, 0.001), JADE, 0.0004)
    m.cyl("Sun", (x + 0.12 * w, y + 0.115 * h, z + 0.003), 0.118 * w, 0.001, GOLD)
    for i in range(3):
        m.ball(
            "Hill",
            (
                x + (i - 1) * w * 0.15,
                y - h * (0.075 + i * 0.04),
                z + 0.004 + i * 0.0006,
            ),
            (0.20 * w, 0.094 * h, 0.0007),
            (TEAL, "395C4C", "E6B260")[i],
        )
    m.box(
        "Ribbon",
        (x - w * 0.30, y - 0.42 * h, z + 0.0025),
        (0.05 * w, h * 0.17, 0.001),
        RED,
        0.0004,
    )


def read_book(m, z):
    x = -WIDTH / 2
    y = -ANCHOR["read"]
    m.box("Back cover", (x, y, z + 0.001), (WIDTH, 0.13, 0.002), TEAL)
    m.box("Paper", (x, y, z + 0.004), (WIDTH - 0.003, 0.124, 0.004), CREAM, 0.002)
    for i in range(5):
        m.box(
            "Line",
            (x, y + 0.012 + 0.007 * i, z + 0.0062),
            (0.065 - i * 0.003, 0.002, 0.0004),
            "BD996F",
        )
    m.cyl("Illustration", (x, y - 0.026, z + 0.0065), 0.019, 0.001, GOLD)
    m.ball("Leaf", (x + 0.012, y - 0.012, z + 0.007), (0.01, 0.006, 0.001), TEAL)
    start = len(m.group.objects)
    jacket(m, x, 0, 0.004, WIDTH, 0.13)
    m.box("Endpaper", (x, 0, 0.001), (0.09, 0.124, 0.002), "F6D49C")
    for i in range(3):
        m.ball("Petal", (x, 0.016 * (i - 1), -0.0025), (0.014, 0.007, 0.0005), CREAM)
    group(m, start, "Cover")


def keyboard(m, z):
    y = -ANCHOR["type"]
    m.box("Keyboard", (0, y, z + 0.004), (0.21, 0.074, 0.008), INK, 0.004)
    for row in range(-2, 3):
        for col in range(-8, 8):
            if row == -2 and -3 <= col < 3:
                continue
            active = row == 0 and col in (-5, -4, 3, 4)
            start = len(m.group.objects)
            at = (
                (0, 0, -0.002)
                if active
                else ((col + 0.5) * KEYSTEP, y + row * KEYSTEP, z + 0.009)
            )
            m.box(
                "Keycap",
                at,
                (0.011, 0.011, 0.004),
                GOLD if active else JADE if col in (-8, 7) else CREAM,
                0.0014,
            )
            if active:
                group(
                    m,
                    start,
                    "Key" + (".L" if col > 0 else ".R") + str(int(col in (-5, 4))),
                )
    m.box("Space", (0, y - 0.024, z + 0.009), (0.071, 0.011, 0.004), CREAM, 0.0014)
    m.box("Stand", (0, -0.390, z + 0.004), (0.124, 0.06, 0.008), INK)
    m.box("Post", (0, -0.392, z + 0.046), (0.026, 0.016, 0.091), INK)
    m.box("Screen", (0, -0.392, z + 0.111), (0.258, 0.012, 0.146), "51897E", 0.006)
    m.box("Stripe", (0, -0.398, z + 0.057), (0.252, 0.002, 0.022), TEAL, 0.001)
    for s in (-1, 1):
        m.ball(
            "Sprout", (0.009 * s, -0.399, z + 0.112), (0.006, 0.001, 0.013), CREAM
        ).rotation_euler.y = s * 0.76


def give(m, z):
    start = len(m.group.objects)
    m.box("Spine", (0, 0, 0.007), (BOOK, 0.188, 0.014), TEAL, 0.004)
    m.box("Text block", (0, -0.004, 0.007), (BOOK - 0.004, 0.184, 0.011), CREAM, 0.003)
    jacket(m, 0, 0, 0.012, BOOK, 0.188)
    group(m, start, "Book")


def room(m, z, kind):
    m.box("Plaster", (0, 0.365, 0.72), (3, 0.04, 2), "F5D4AB")
    for i in range(-16, 17):
        m.box(
            "Panelling",
            (i * 0.058, 0.328, z - 0.08),
            (0.057, 0.027, 0.38),
            "79A297",
            0.004,
        )
    m.box("Rail", (0, 0.311, z + 0.11), (2, 0.04, 0.017), TEAL)
    m.box("Shelf", (0, 0.223, z + 0.017), (2, 0.17, 0.024), OAK)
    for i in range(6):
        h = 0.13 + 0.025 * sin(i * 1.7)
        x = 0.232 + i * 0.039
        m.box(
            "Journal",
            (x, 0.21, z + 0.03 + h / 2),
            (0.036, 0.093, h),
            (TEAL, "B4593A", CREAM, JADE, GOLD, "924A39")[i],
            0.004,
        )
        for offset in (0.045, 0.053):
            m.box("Band", (x, 0.162, z + offset), (0.031, 0.002, 0.004), CREAM)
    for x in (-0.29, 0.54):
        plant(m, x, 0.206, z + 0.03, 0.060)
    for x in (0,) if kind == "give" else (-0.505, 0.31):
        m.box("Frame", (x, 0.327, z + 0.346), (0.25, 0.024, 0.29), "AA653D")
        m.box("Print", (x, 0.311, z + 0.346), (0.228, 0.012, 0.264), CREAM)
        m.ball("Sun", (x, 0.302, z + 0.369), (0.068, 0.004, 0.068), GOLD)
        for i in range(3):
            m.ball(
                "Hills",
                (x + (i - 1) * 0.031, 0.298 - i * 0.003, z + 0.296 - 0.02 * i),
                (0.075, 0.004, 0.039),
                (JADE, TEAL, RED)[i],
            )
    if kind == "give":
        return
    m.box("Desk", (0, -0.304, z - 0.023), (1.56, 0.432, 0.042), "E4AD73", 0.015)
    m.box("Mat", (0, -0.236, z - 0.0009), (0.418, 0.244, 0.0018), "F6D9A8", 0.0008)
    plant(m, 0.29, -0.206, z, 0.038)
    for i, c in enumerate((TEAL, RED, CREAM)):
        m.box(
            "Notebook",
            (-0.31, -0.27, z + 0.008 + i * 0.016),
            (0.118, 0.15, 0.016),
            c,
            0.004,
        ).rotation_euler.z = 0.12 * i


OBJECTS = {
    "tea": tea,
    "sticks": sticks,
    "type": keyboard,
    "read": read_book,
    "give": give,
}


def props(scene, b, kind):
    m = Model(scene.collection)
    start = len(m.group.objects)
    z = desk(b) if kind != "give" else 0.624
    room(m, z, kind)
    OBJECTS[kind](m, z)
    root = node(m, "Workspace")
    root.scale = ((b.height if kind != "give" else 1),) * 3
    for obj in list(m.group.objects)[start:]:
        if obj != root and not obj.parent:
            obj.parent = root
