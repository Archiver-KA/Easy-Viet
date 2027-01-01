"""Frame-local gestures for the 13-bone café skeleton. Frames are one-based."""

from math import cos, pi, radians

from contract import require
from mathutils import Euler


def ease(frame, start, stop):
    t = max(0, min(1, (frame - start) / (stop - start)))
    return (1 - cos(pi * t)) * 0.5


def pulse(frame, start, peak, end):
    return ease(frame, start, peak) - ease(frame, peak, end)


def rotate(pose, frame, x=0, y=0, z=0):
    basis = pose.bone.matrix_local.to_3x3()
    rot = Euler(tuple(map(radians, (x, y, z)))).to_matrix()
    pose.rotation_quaternion = (basis.transposed() @ rot @ basis).to_quaternion()
    pose.keyframe_insert("rotation_quaternion", frame=frame, group=pose.name)


def wave_cycle(t):
    lift = ease(t, 1, 10) - ease(t, 27, 39)
    sweep = lift * cos((t - 10) * pi / 6.5)
    return lift, sweep


def wave(bones, suffix, f, t):
    sign = 1 if suffix == ".L" else -1
    lift, sweep = wave_cycle(t)
    rotate(bones["Upper" + suffix], f, x=12 * (1 - lift), y=sign * -8 * (1 - lift))
    rotate(
        bones["Forearm" + suffix],
        f,
        x=145 * (1 - lift),
        y=sign * (15 * sweep + 24 * (1 - lift)),
    )
    rotate(bones["Hand" + suffix], f, y=sign * 9 * sweep)
    return lift


def blink_eyes(eyes, centers, blink, f):
    for eye, center in zip(eyes, centers):
        eye.scale.z = 1 - 0.93 * blink
        if eye.name.startswith("Light"):
            eye.scale.x = eye.scale.y = 1 - 0.96 * blink
            eye.location.z = center.z - 0.008 * blink
            eye.keyframe_insert("location", frame=f)
        eye.keyframe_insert("scale", frame=f)


def reach(bones, suffix, target, pole, f):
    """Analytic two-link IK. Keep the hand parallel to its rest orientation."""

    solve_limb(bones, suffix, target, pole, f, ("Upper", "Forearm", "Hand"))


def solve_limb(bones, suffix, target, pole, f, parts, end_rotation=None):
    """Solve in the parent frame, including the end effector orientation."""
    upper, lower, hand = [bones[n + suffix] for n in parts]
    a, b, c = (p.bone.head_local for p in (upper, lower, hand))
    axis = target - a
    u, v, d = (b - a).length, (c - b).length, axis.length
    require(
        abs(u - v) < d < u + v,
        f"unreachable {parts[-1]} at frame {f}: {d} outside {abs(u - v)}..{u + v}",
    )
    axis.normalize()
    along = (u * u - v * v + d * d) / (2 * d)
    direction = pole - axis * pole.dot(axis)
    require(direction.length > 1e-5, "ambiguous bend direction")
    elbow = a + axis * along + direction.normalized() * (u * u - along * along) ** 0.5
    q1 = (b - a).rotation_difference(elbow - a)
    q2 = (c - b).rotation_difference(target - elbow)
    for pose, change in [
        (upper, q1),
        (lower, q1.inverted() @ q2),
        (
            hand,
            q2.inverted() @ end_rotation if end_rotation is not None else q2.inverted(),
        ),
    ]:
        basis = pose.bone.matrix_local.to_quaternion()
        q = basis.inverted() @ change @ basis
        q.make_compatible(pose.rotation_quaternion)
        pose.rotation_quaternion = q
        pose.keyframe_insert("rotation_quaternion", frame=f, group=pose.name)


def expression(group, plan, lan, levels, end):
    """Combine an asymmetric brow raise, smile, blink and speaking shapes."""
    rig = next(o for o in group.objects if o.type == "ARMATURE")
    bones = rig.pose.bones
    eyes = [o for o in group.objects if o.name.split(".")[0] in ("Eyes", "Light")]
    centers = [o.location.copy() for o in eyes]
    brows = [
        (o, o.location.copy()) for o in group.objects if o.name.startswith("Brows")
    ]
    mouth = next(o for o in group.objects if o.name.startswith("Voice"))
    smile = next(o for o in group.objects if o.name.startswith("Smile"))
    direction = 1 if lan else -1
    for f in range(1, end + 1):
        lift = wave(bones, ".L" if lan else ".R", f, f - plan["wave"] + 1)
        nod = pulse(f, *plan["nod"])
        delight = pulse(f, *plan["delight"])
        rotate(
            bones["Head"],
            f,
            x=8 * nod - 3 * lift + delight * (7 if lan else 13),
            y=direction * (4 * lift + 3 * nod - 3 * delight),
            z=direction * (3 * lift - 6 * delight),
        )
        blink = max(pulse(f, b - 2, b, b + 3) for b in plan["blink"])
        blink_eyes(eyes, centers, min(1, blink + 0.24 * delight), f)
        for index, (brow, home) in enumerate(brows):
            brow.location.z = (
                home.z
                + lift * (0.011 + 0.004 * index)
                + 0.009 * delight
                - 0.005 * blink
            )
            brow.keyframe_insert("location", frame=f)
        width, opening = levels.get(f, (0, 0))
        smile.scale.x = 1 + 0.28 * delight - 0.48 * opening
        smile.keyframe_insert("scale", frame=f)
        mouth.scale = (0.04 + width, 0.05 + opening, 0.02 + opening)
        mouth.keyframe_insert("scale", frame=f)
    rig.animation_data.action.name = rig.name + " • Greeting and handoff"
    return bones


def action_library(scene, plan, path):
    """Bake selected bone channels as independent, time-local Blender assets."""
    import bpy

    actions = set()

    def clip(source, name, first, last, names):
        action = bpy.data.actions.new(name)
        paths = {f'pose.bones["{n}"].rotation_quaternion' for n in names}
        for curve in source.fcurves:
            if curve.data_path not in paths:
                continue
            copy = action.fcurves.new(curve.data_path, index=curve.array_index)
            for frame in range(first, last + 1):
                key = copy.keyframe_points.insert(
                    frame - first + 1, curve.evaluate(frame), options={"FAST"}
                )
                key.interpolation = "LINEAR"
            copy.update()
        if len(action.fcurves) != len(names) * 4:
            raise ValueError("incomplete bone tracks: " + name)
        action.asset_mark()
        action.asset_data.description = "Easy Viet • café rig • 24 fps • " + ", ".join(
            names
        )
        actions.add(action)

    for actor, cues in plan["actors"].items():
        group = scene.objects[actor].instance_collection
        source = next(
            o for o in group.objects if o.type == "ARMATURE"
        ).animation_data.action
        wave_side, grip_side = (".L", ".R") if actor == "co_lan" else (".R", ".L")

        def arm(side):
            return [part + side for part in ["Upper", "Forearm", "Hand"]]

        clip(
            source, "Wave" + wave_side, cues["wave"], cues["wave"] + 38, arm(wave_side)
        )
        clip(source, "Nod • " + actor, cues["nod"][0], cues["nod"][-1], ["Head"])
        clip(
            source,
            "Give.R" if actor == "co_lan" else "Receive.L",
            plan["greetingEnd"] + 1,
            plan["end"],
            arm(grip_side),
        )
    bpy.data.libraries.write(str(path), actions, fake_user=True, compress=True)
