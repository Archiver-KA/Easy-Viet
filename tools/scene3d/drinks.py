"""Small café collections. Pivot on the table, measurements in metres."""

from math import cos, sin, tau

from shapes import Model

RIM = "C4D2D3"
STEEL = "769092"
MILK = "FFE3B0"
COFFEE = "693420"


def drink(collection, iced):
    m = Model(collection)
    # Stylized opaque drink, pale rolled glass edges and a clear highlight.
    m.cyl("Coaster", (0, 0, 0.004), 0.066, 0.008, "985339")
    m.ring("Coaster bead", (0, 0, 0.008), 0.058, 0.002, "E7A451")
    m.cyl("Thick glass base", (0, 0, 0.014), 0.036, 0.012, "B8D3C9")
    m.lathe(
        "Condensed milk",
        (0, 0, 0),
        [(0.017, 0.034), (0.02, 0.036), (0.042, 0.038)],
        MILK,
    )
    h = 0.154 if iced else 0.101
    m.lathe(
        "Coffee",
        (0, 0, 0),
        [(0.041, 0.038), (0.083, 0.042), (h, 0.046)],
        "B86831" if iced else COFFEE,
    )
    m.cyl("Crema", (0, 0, h), 0.046, 0.007, "DD9450" if iced else "AB6738")
    m.cyl("Coffee surface", (0, 0, h + 0.003), 0.042, 0.003, COFFEE)
    m.ring("Glass lip", (0, 0, h + 0.004), 0.046, 0.003, "DBEEDE")
    m.curve(
        "Reflection",
        [(-0.018, -0.034, 0.042), (-0.02, -0.036, 0.075), (-0.023, -0.04, h - 0.009)],
        0.002,
        "FFF2CD",
        [0.35, 1, 0.7],
    )
    if iced:
        for j in range(5):
            t = j * tau / 5
            ice = m.box(
                "Ice",
                (0.029 * cos(t), 0.029 * sin(t), 0.161 + 0.003 * (j % 2)),
                (0.024, 0.025, 0.021),
                "FAD59D",
                0.005,
            )
            ice.rotation_euler = (0.28, 0.16, t)
        m.rod("Bamboo straw", (0.001, 0, 0.148), (0.039, 0.022, 0.248), 0.005, "F3C266")
        m.ball(
            "Straw opening", (0.039, 0.022, 0.248), (0.0038, 0.0038, 0.0016), "80422D"
        )
    else:
        m.cyl("Filter plate", (0, 0, 0.11), 0.064, 0.008, RIM)
        m.ring("Plate edge", (0, 0, 0.114), 0.062, 0.002, STEEL)
        m.cyl("Phin", (0, 0, 0.148), 0.047, 0.07, STEEL)
        m.cyl("Brushed metal", (0, 0, 0.149), 0.048, 0.057, RIM)
        m.curve(
            "Grip",
            [(0.044, 0, 0.13), (0.071, 0, 0.133), (0.074, 0, 0.164), (0.044, 0, 0.168)],
            0.005,
            STEEL,
        )
        m.lathe(
            "Lid",
            (0, 0, 0),
            [(0.182, 0.052), (0.187, 0.052), (0.192, 0.042), (0.194, 0.014)],
            RIM,
        )
        m.cyl("Knob", (0, 0, 0.201), 0.011, 0.015, "663C2B")
    collection.asset_mark()
    collection["placement"] = "surface"
    collection["pivot"] = "base"
