"""One continuous trouser shell, skinned from the waist to both ankles."""

from math import cos, pi, sin

from rig import SIDES


def trousers(m, b, rig):
    # A ring around each leg fans into half of the hip. Both halves share
    # the same U-shaped strip across the inseam and the centreline above it.
    vertices = []
    faces = []
    centers = {}
    weights = {}

    def vertex(x, y, z, s, weight):
        if abs(x) < 1e-8:
            key = round(y, 7), round(z, 7)
            if key in centers:
                return centers[key]
            centers[key] = len(vertices)
            weight = 0
        idx = len(vertices)
        vertices.append((s * x, y, z))
        weights[idx] = (s, weight)
        return idx

    w = b.hip
    c = b.crotch
    cuff = b.cuff
    for s in (-1, 1):

        def join(lower, upper, closed, side=s):
            for j in range(0 if closed else 1, len(upper)):
                f = (lower[j - 1], lower[j], upper[j], upper[j - 1])
                faces.append(f if side > 0 else f[::-1])

        # Each ring records the leg centre, radii, depth offset and leg influence.
        rows = [
            (cuff, b.ankle, w * 0.70, w * 0.79, 0, 1),
            (cuff + 0.004, b.ankle, w * 0.80, w * 0.87, 0, 1),
            (cuff + 0.022, b.ankle, w * 0.83, w * 0.91, 0.001, 1),
            (cuff + 0.035, b.ankle, w * 0.785, w * 0.879, 0.002, 1),
            ((b.knee + cuff) / 2, w + 0.009, w * 0.86, w * 0.94, 0.004, 1),
            (b.knee, w + 0.006, w * 0.881, w * 0.992, -0.005, 1),
            ((b.knee + c) * 0.5, w + 0.003, w * 0.94, w * 1.066, 0, 1),
            (c - 0.021, w + 0.002, w * 0.967, w * 1.114, 0.002, 0.97),
            (c - 0.006, w + 0.001, w * 0.986, w * 1.158, 0.003, 0.82),
        ]
        if "Shin.L" in rig.pose.bones:
            rows.insert(5, (b.knee - 0.022, w + 0.007, w * 0.882, w * 0.966, -0.002, 1))
            rows.insert(7, (b.knee + 0.022, w + 0.005, w * 0.903, w * 1.018, -0.003, 1))
        prev = []
        for i, (z, x, rx, ry, dy, weight) in enumerate(rows):
            ring = []
            for j in range(32):
                a = (j - 12) * pi / 16
                ring.append(vertex(x + rx * cos(a), dy + ry * sin(a), z, s, weight))
            if i:
                join(prev, ring, True)
            else:
                faces.append(tuple(ring[::-1] if s > 0 else ring))
            prev = ring
        # Gather the inner part of each leg into the saddle under the pelvis.
        ring = []
        for j in range(32):
            a = (j - 12) * pi / 16
            if j <= 24:
                t = (j - 12) * pi / 24
                x = w * ((1 + cos(a)) * 0.65 + 2 * cos(t) * 0.35)
                if j == 0 or j == 24:
                    x = 0
                y = w * (sin(a) * 0.79 + sin(t) * 0.415)
                z = c + 0.021 + 0.009 * cos(t)
            else:
                t = (28 - j) * pi / 8
                x = 0
                y = w * 0.974 * sin(t)
                z = c + 0.021 * (1 - cos(t))
            ring.append(vertex(x, y + 0.003, z, s, 0.59))
        join(prev, ring, True)
        prev = ring
        for level, rx, ry, dy, weight in [
            (0.46, 2.04, 1.32, 0.005, 0.31),
            (0.70, 2.025, 1.403, 0.004, 0.08),
            (0.94, 1.888, 1.358, 0, 0),
            (1.07, 1.775, 1.30, 0, 0),
            (1.12, 1.688, 1.23, 0, 0),
        ]:
            ring = []
            for j in range(25):
                a = (j - 12) * pi / 24
                ring.append(
                    vertex(
                        w * rx * cos(a),
                        dy + w * ry * sin(a),
                        c + b.rise * level,
                        s,
                        weight,
                    )
                )
            join(prev, ring, False)
            prev = ring
        if s < 0:
            first = ring[1:-1][::-1]
        else:
            faces.append(tuple(ring + first))
    cloth = m.mesh("Trousers", vertices, faces, (0, 0, 0), b.colors[2])
    cloth.parent = rig
    root = cloth.vertex_groups.new(name="Root")
    legs = {
        s: cloth.vertex_groups.new(name="Leg" + suffix) for s, suffix in SIDES.items()
    }
    articulated = "Shin.L" in rig.pose.bones
    shins = (
        {
            s: cloth.vertex_groups.new(name="Shin" + suffix)
            for s, suffix in SIDES.items()
        }
        if articulated
        else {}
    )
    for idx, (s, weight) in weights.items():
        if weight:
            flex = (
                max(0, min(1, 0.5 + (b.knee - vertices[idx][2]) / 0.065))
                if articulated
                else 0
            )
            if flex:
                shins[s].add([idx], weight * flex, "REPLACE")
            if flex < 1:
                legs[s].add([idx], weight * (1 - flex), "REPLACE")
        if weight < 1:
            root.add([idx], 1 - weight, "REPLACE")
    deform = cloth.modifiers.new("Hip and legs", "ARMATURE")
    deform.object = rig
    deform.use_deform_preserve_volume = True
    cloth.modifiers.new("Drape", "SUBSURF").render_levels = 2


def hem(m, b, s):
    x = s * b.ankle
    w = b.hip
    if b.rolled:
        color = "7289A0" if b.style in ("hoodie", "jacket") else b.colors[2]
        m.lathe(
            "Cuff",
            (x, 0, b.cuff),
            [
                (z, w * rx, w * rx * 1.09)
                for z, rx in [
                    (-0.012, 0.77),
                    (-0.011, 0.857),
                    (-0.008, 0.907),
                    (0.013, 0.91),
                    (0.016, 0.895),
                    (0.017, 0.818),
                ]
            ],
            color,
        )
    m.cyl("Sock", (x, 0, 0.087), 0.032, 0.076, "FFEDD6")
