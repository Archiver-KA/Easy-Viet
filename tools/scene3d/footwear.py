"""Low-top sneakers, with a curved last in the local foot frame."""

from math import copysign, cos, sin, tau

from mathutils import Matrix, Vector


def sneaker(m, b, s):
    start = len(m.group.objects)
    upper = b.cloth["shoe"]
    rubber = "FFFAEF"
    welt = "D9C7AD"
    lining = "F4E5D1"

    def last(name, profile, color):
        # Ease the toe up from the ground, slope the vamp towards the front
        # and narrow the quarter towards the heel.
        vertices = []
        faces = []
        n = 48
        for i, (rx, front, back, toe, heel) in enumerate(profile):
            for j in range(n):
                a = tau * j / n
                ca, sa = cos(a), sin(a)
                u = copysign(abs(sa) ** 0.90, sa)
                factor = (u + 1) * 0.5
                x = (
                    rx
                    * copysign(abs(ca) ** 0.91, ca)
                    * (1 - 0.089 * u + 0.07 * sin(a) ** 2)
                )
                y = -front + (front + back) * factor
                z = (
                    toe
                    + (heel - toe) * factor
                    + 0.005 * max(0, (-y - 0.093) / 0.036) ** 2
                )
                vertices.append((x, y, z))
                if i:
                    k = (i - 1) * n + j
                    nxt = (i - 1) * n + (j + 1) % n
                    faces.append((k, nxt, nxt + n, k + n))
        faces.extend(
            [tuple(reversed(range(n))), tuple(range(len(vertices) - n, len(vertices)))]
        )
        obj = m.mesh(name, vertices, faces, (0, 0, 0), color)
        obj.modifiers.new("Last", "SUBSURF").render_levels = 2

    last(
        "Sole",
        [
            (0.040, 0.093, 0.045, 0, 0),
            (0.045, 0.124, 0.050, 0, 0),
            (0.047, 0.127, 0.052, 0.003, 0.003),
            (0.047, 0.127, 0.052, 0.006, 0.006),
            (0.046, 0.126, 0.051, 0.008, 0.008),
        ],
        welt,
    )
    last(
        "Midsole",
        [
            (0.045, 0.125, 0.050, 0.005, 0.005),
            (0.048, 0.128, 0.052, 0.006, 0.006),
            (0.048, 0.129, 0.053, 0.010, 0.010),
            (0.048, 0.128, 0.053, 0.020, 0.026),
            (0.047, 0.127, 0.052, 0.023, 0.029),
            (0.044, 0.124, 0.050, 0.024, 0.031),
        ],
        rubber,
    )
    last(
        "Sneaker",
        [
            (0.046, 0.125, 0.050, 0.019, 0.025),
            (0.047, 0.126, 0.051, 0.026, 0.032),
            (0.046, 0.124, 0.050, 0.036, 0.047),
            (0.045, 0.119, 0.049, 0.043, 0.061),
            (0.043, 0.107, 0.048, 0.048, 0.075),
            (0.040, 0.074, 0.046, 0.053, 0.082),
            (0.038, 0.044, 0.045, 0.065, 0.086),
            (0.036, 0.032, 0.041, 0.075, 0.083),
        ],
        upper,
    )
    m.lathe(
        "Padded collar",
        (0, 0, 0.08),
        [
            (-0.012, 0.034, 0.042),
            (-0.003, 0.039, 0.045),
            (0.003, 0.038, 0.044),
            (0.007, 0.036, 0.041),
            (0.008, 0.032, 0.038),
            (0.006, 0.03, 0.036),
        ],
        lining,
    )
    tongue = m.ball("Tongue", (0, -0.058, 0.067), (0.026, 0.042, 0.009), lining)
    tongue.rotation_euler.x = 0.45
    for side in (-1, 1):
        m.curve(
            "Facing",
            [
                (side * 0.025, -0.087, 0.049),
                (side * 0.024, -0.065, 0.061),
                (side * 0.022, -0.040, 0.070),
                (side * 0.024, -0.026, 0.075),
            ],
            0.006,
            upper,
            [0.43, 1, 1, 0.61],
        )
    for i in range(4):
        y = -0.084 + i * 0.0132
        z = 0.053 + i * 0.0064
        w = 0.024 - i * 0.0009
        for side in (-1, 1):
            m.ball(
                "Eyelet", (side * w, y, z + 0.001), (0.0048, 0.004, 0.0047), welt, 12
            )
        m.curve(
            "Lace",
            [
                (-w, y, z),
                (-w * 0.8, y - 0.001, z + 0.005),
                (0, y - 0.002, z + 0.009),
                (w * 0.8, y - 0.001, z + 0.005),
                (w, y, z),
            ],
            0.0033,
            rubber,
        )
    # Follow the rounded perimeter between the vamp and toe box.
    for side in (-1, 1):
        m.curve(
            "Toe seam",
            [
                (side * x, y, z)
                for x, y, z in [
                    (0.0, -0.116, 0.048),
                    (0.018, -0.111, 0.048),
                    (0.032, -0.099, 0.047),
                    (0.041, -0.080, 0.045),
                    (0.045, -0.062, 0.041),
                ]
            ],
            0.00115,
            lining,
            [1, 1, 1, 0.95, 0.05],
        )
    root = Matrix.Translation(Vector((s * b.ankle, 0, 0))) @ Matrix.Rotation(
        s * 0.16, 4, "Z"
    )
    for obj in list(m.group.objects)[start:]:
        obj.location = root @ obj.location
        obj.rotation_euler = (root.to_3x3() @ obj.rotation_euler.to_matrix()).to_euler()
