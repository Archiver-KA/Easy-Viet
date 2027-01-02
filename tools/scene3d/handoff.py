"""One glass, two grips. All contacts are defined in metres in the shot plane."""

from math import radians

from gestures import ease, pulse, reach
from mathutils import Matrix, Vector
from rig import attach
from shapes import Model

STAGE = Matrix.Rotation(radians(45), 3, "Z")
CONTACT = Vector((0, -0.30, 1.01))
GRIP = {"co_lan": Vector((-0.12, 0, 0)), "alex": Vector((0.117, 0, -0.132))}


def trajectory(t, f):
    offer = ease(f, t["reach"], t["contact"])
    take = ease(f, t["release"], t["settle"])
    glass = (
        CONTACT
        + Vector((-0.234, -0.043, -0.108)) * (1 - offer)
        + Vector((0.205, -0.065, -0.044)) * take
    )
    glass.z += 0.031 * pulse(
        f, t["release"], (t["release"] + t["settle"]) / 2, t["settle"]
    )
    give = (
        glass.copy()
        if f <= t["release"]
        else CONTACT + Vector((-0.235, -0.031, -0.20)) * take
    )
    receive = (
        glass.copy()
        if f >= t["contact"]
        else CONTACT + Vector((0.231, -0.02, -0.192)) * (1 - offer)
    )
    # Withdraw the server's fingers horizontally before lowering the arm.
    if f > t["release"]:
        give.z = CONTACT.z - 0.20 * ease(f, t["release"] + 10, t["settle"])
    return glass, {"co_lan": give + GRIP["co_lan"], "alex": receive + GRIP["alex"]}


def serving(scene, layers):
    group = scene.objects["co_lan"].instance_collection
    old = group.objects["Serving"]
    cup = Model(layers["active"]).instance(
        old.instance_collection, "Shared glass", (0, 0, 0), yaw=radians(79)
    )
    group.objects.unlink(old)
    return cup


def grip(group, rig, local, lan):
    """Build opposed side-grip and upturned receiving palm in wrist space."""
    name = "Hand.R" if lan else "Hand.L"
    for obj in list(group.objects):
        if obj.parent_bone == name and not obj.name.startswith("Wrist"):
            group.objects.unlink(obj)
    wrist = rig.data.bones[name].head_local
    origin = wrist - local @ GRIP[rig["character_id"]]

    def point(x, y, z):
        return origin + local @ Vector((x, y, z))

    model = Model(group)
    start = len(group.objects)
    skin = "E8A073" if lan else "F5B27D"

    def finger(points, r):
        path = [point(*xyz) for xyz in points]
        model.curve("Grip", path, r, skin, [1.15, 1, 0.94, 0.81])
        model.ball("Tip", path[-1], (0.008,) * 3, skin, 12)

    if lan:
        model.rod("Palm", wrist, point(-0.08, 0, 0), 0.041, skin)
        model.ball("Palm", point(-0.08, 0, 0), (0.034, 0.038, 0.048), skin)
        for i in range(4):
            z = 0.032 - 0.021 * i
            finger(
                [
                    (-0.078, -0.016, z),
                    (-0.051, -0.037, z),
                    (-0.028, -0.05, z),
                    (-0.003, -0.053, z),
                ],
                0.011,
            )
        finger(
            [
                (-0.084, 0.01, 0.018),
                (-0.06, 0.042, 0.026),
                (-0.038, 0.052, 0.032),
                (-0.012, 0.055, 0.034),
            ],
            0.015,
        )
    else:
        model.rod("Palm", wrist, point(0.05, 0, -0.124), 0.032, skin)
        model.ball("Palm", point(0.046, 0, -0.119), (0.049, 0.047, 0.028), skin)
        for i in range(4):
            y = 0.032 - 0.021 * i
            finger(
                [
                    (0.041, y, -0.109),
                    (0.009, y, -0.102),
                    (-0.023, y, -0.101),
                    (-0.054 + abs(i - 1.5) * 0.01, y, -0.091),
                ],
                0.011,
            )
        finger(
            [
                (0.082, 0.017, -0.119),
                (0.061, 0.043, -0.095),
                (0.049, 0.047, -0.065),
                (0.046, 0.036, -0.045),
            ],
            0.016,
        )
    for obj in list(group.objects)[start:]:
        attach(obj, rig, name)


def transfer(scene, layers, plan):
    cup = serving(scene, layers)
    for f in range(1, plan["end"] + 1):
        glass, _ = trajectory(plan["transfer"], f)
        cup.location = STAGE @ (glass - Vector((0, 0, 0.097)))
        cup.keyframe_insert("location", frame=f)
    for actor in plan["actors"]:
        lan = actor == "co_lan"
        ob = scene.objects[actor]
        group = ob.instance_collection
        rig = next(o for o in group.objects if o.type == "ARMATURE")
        local = ob.matrix_world.to_3x3().inverted() @ STAGE
        grip(group, rig, local, lan)
        pole = local @ Vector((-0.42 if lan else 0.42, -0.44, -1))
        for f in range(1, plan["end"] + 1):
            _, targets = trajectory(plan["transfer"], f)
            wrist = ob.matrix_world.inverted() @ (STAGE @ targets[actor])
            reach(rig.pose.bones, ".R" if lan else ".L", wrist, pole, f)
