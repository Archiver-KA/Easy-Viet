"""A frame-based conversation take, independent of lesson data or audio."""

import itertools
from functools import partial
from math import cos, sin

from mathutils import Matrix, Vector

from articulation import fabric_and_hair
from closeup import expression, face_keys, role
from contract import SOURCE, number, read, require, vector
from exchange import DIRECTIONS, END, GIVE, TAKE, YAW, arms, build, fit_collar
from gestures import ease, pulse, rotate
from rig import SIDES, attach
from shapes import Model

PLAN = SOURCE / "cast-v1/conversation.json"


def load_plan():
    plan = read(PLAN)
    validate(plan)
    return plan


def validate(plan):
    n = plan["end"]
    start = plan["transferStart"]
    require(
        plan["fps"] == 24
        and type(n) is int
        and type(start) is int
        and 1 < start <= n - END + 1,
        "transfer window",
    )
    require(set(plan["actors"]) == set(DIRECTIONS), "cast")

    def ordered(values):
        return all(type(x) is int and 0 < x <= n for x in values) and all(
            a < b for a, b in itertools.pairwise(values)
        )

    validate_turns(plan["turns"], DIRECTIONS, ordered)
    for track in plan["actors"].values():
        for k, size in [("look", 4), ("nod", 3)]:
            require(all(len(v) == size and ordered(v) for v in track[k]), k)
        require(ordered(track["blink"]), "blink")
        pairs = track["smile"]
        require(
            pairs
            and ordered([f for f, _ in pairs])
            and all(number(x) and 0 <= x <= 1 for _, x in pairs),
            "smile",
        )
    p = plan["point"]
    require(
        p["actor"] == "minh"
        and type(p["side"]) is int
        and p["side"] in (-1, 1)
        and len(p["window"]) == 4
        and ordered(p["window"])
        and p["window"][-1] < start,
        "point",
    )
    require(
        vector(p["target"])
        and vector(p["wrist"])
        and (Vector(p["target"]) - Vector(p["wrist"])).xy.length > 0.1,
        "point target",
    )
    require(plan["actors"]["vy"]["nod"], "missing response")
    require(ordered([f for f, _ in milestones(plan)]), "milestone order")


def first_beat(plan, actor):
    turn = next(t for t in plan["turns"] if t["speaker"] == actor)
    word, a, b = turn["beats"][0]
    return word, (a + b) // 2


def window(f, cue):
    a, b, c, d = cue
    return ease(f, a, b) - ease(f, c, d)


def blend(f, keys):
    value = keys[0][1]
    for (a, u), (b, v) in itertools.pairwise(keys):
        value += (v - u) * ease(f, a, b)
    return value


def mouth_cue(plan, key, f):
    for turn in plan["turns"]:
        if key != turn["speaker"]:
            continue
        for text, a, b in turn["beats"]:
            if a < f < b:
                height = pulse(f, a, (a + b) / 2, b)
                rounded = any(c in text.lower() for c in "oôơuủ")
                return (0.64 if rounded else 1), height
    return 0, 0


def cues(plan, key, f):
    track = plan["actors"][key]
    return {
        "look": max((window(f, item) for item in track["look"]), default=0),
        "nod": max((pulse(f, *item) for item in track["nod"]), default=0),
        "blink": max((pulse(f, x - 2, x, x + 3) for x in track["blink"]), default=0),
        "smile": blend(f, track["smile"]),
        "point": window(f, plan["point"]["window"])
        if key == plan["point"]["actor"]
        else 0,
        "mouth": mouth_cue(plan, key, f),
    }


def make_mouth(group, rig, b):
    m = Model(group)
    parts = []
    for name, z, depth, width, height, color in [
        ("Speech", -0.607, -0.756, 0.133, 0.086, "612635"),
        ("Tongue", -0.645, -0.775, 0.078, 0.032, "EB7C69"),
    ]:
        obj = m.ball(
            name,
            (0, b.r * depth, 1 - b.r + b.r * z),
            (width * b.rx, 0.023 * b.r, height * b.r),
            color,
            24,
        )
        attach(obj, rig, "Head")
        parts.append(obj)
    return parts


def face_sample(rig, b, controls, mouth, d, f, c):
    look, smile, blink = c["look"], c["smile"], c["blink"]
    width, height = c["mouth"]
    rotate(
        rig.pose.bones["Head"],
        f,
        x=11 * look + 9 * c["nod"] - 2 * d + height * 1.1,
        y=d * (1.2 + 2 * smile + 3 * c["point"]),
        z=d * (4 - 12 * look),
    )
    expression(controls, b, d, f, look, smile, blink)
    for obj, part, _, _ in controls:
        if part == "Smile":
            obj.scale *= 1 - ease(height, 0, 0.3)
            obj.keyframe_insert("scale", frame=f)
        if part == "Brow":
            obj.location.z += b.r * (0.049 * c["point"] + 0.027 * height)
            obj.keyframe_insert("location", frame=f)
    for index, obj in enumerate(mouth):
        obj.scale = (width * min(1, height * 3), min(1, height * 3), height)
        obj.location.z = 1 - b.r + b.r * (-0.607 - 0.038 * height * index)
        obj.keyframe_insert("scale", frame=f)
        obj.keyframe_insert("location", frame=f)


def fold(obj):
    """Bend the non-pointing fingers in an arc, preserving their lengths."""
    base = obj.data.shape_keys.key_blocks["Open"].data
    folded = obj.shape_key_add(name="Fold", from_mix=False)
    y0 = sum(v.co.y for v in base[:12]) / 12
    z0 = base[0].co.z
    radius = (z0 - base[-1].co.z) / 2.85
    for src, dst in zip(base, folded.data):
        angle = (z0 - src.co.z) / radius
        distance = radius - (src.co.y - y0)
        dst.co.y = y0 + radius - distance * cos(angle)
        dst.co.z = z0 - distance * sin(angle)


def perform(group, rig, b, plan):
    key = b.person["id"]
    d = DIRECTIONS[key]
    fabric_and_hair(group, b, walking=False)
    fit_collar(group)
    controls = face_keys(group, b)
    mouth = make_mouth(group, rig, b)
    fingers = [o for o in group.objects if role(o) == "Finger"]
    local = Matrix.Rotation(-d * YAW, 3, "Z")
    point = plan["point"]
    at = Vector(point["wrist"])
    rotation = None
    if key == point["actor"]:
        side = point["side"]
        for obj in fingers:
            if obj.parent_bone == "Grip" + SIDES[side] and obj["digit"] != 0:
                fold(obj)
        # Account for the offset from wrist to index when aiming at the bun.
        delta = Vector(point["target"]) - at
        aim = delta
        for _ in range(5):
            z = -aim.normalized()
            y = Vector((0, 0, side)).cross(z).normalized()
            x = y.cross(z)
            basis = Matrix((x, y, z)).transposed()
            aim = delta - basis @ Vector((-0.0208 * side, -0.017, 0)) * b.height
        rotation = (local @ basis).to_quaternion()
    for f in range(1, plan["end"] + 1):
        t = max(1, min(END, f - plan["transferStart"] + 1))
        c = cues(plan, key, f)
        face_sample(rig, b, controls, mouth, d, f, c)
        arms(
            b,
            rig.pose.bones,
            fingers,
            d,
            local,
            f,
            t,
            pointing=c["point"],
            side=point["side"],
            point_at=at,
            point_rotation=rotation,
        )
    rig.animation_data.action.name = rig.name + " • Conversation"
    group["rigVersion"] = "full-body-v1"


def milestones(plan):
    offset = plan["transferStart"] - 1
    return [
        (1, "Lắng nghe"),
        (plan["point"]["window"][1], "Chỉ khay bánh"),
        (plan["actors"]["vy"]["nod"][0][1], "Gật đầu"),
        (plan["transferStart"], "Mời bánh"),
        (offset + TAKE, "Cùng đỡ khay"),
        (offset + GIVE + 1, "Rút tay"),
        (plan["turns"][-1]["beats"][0][1], "Cảm ơn"),
    ]


def make(plan):
    validate(plan)
    scene = build(partial(perform, plan=plan), plan["transferStart"] - 1, plan["end"])
    scene.name = "Tiệm bánh • Hội thoại"
    scene.timeline_markers.clear()
    for f, label in milestones(plan):
        scene.timeline_markers.new(label, frame=f)
    for turn in plan["turns"]:
        scene.timeline_markers.new(
            turn["speaker"].title() + " • " + turn["text"], frame=turn["beats"][0][1]
        )
    for f, span in [(1, 2.14), (25, 1.925), (53, 2.04), (95, 1.965), (141, 2.15)]:
        scene.camera.data.ortho_scale = span
        scene.camera.data.keyframe_insert("ortho_scale", frame=f)
    scene.camera.location.z += 0.065
    scene.frame_set(22)
    scene.cycles.samples = 10
    return scene


def validate_turns(turns, actors, ordered):
    require({t["speaker"] for t in turns} == set(actors), "missing speaker")
    times = []
    for turn in turns:
        require(turn["beats"], "missing beats")
        require(
            " ".join(w for w, a, b in turn["beats"])
            == turn["text"].rstrip(".?!").replace(",", ""),
            "caption mismatch",
        )
        for word, a, b in turn["beats"]:
            require(word.split() == [word], "one syllable per beat")
            require(ordered((a, b)) and b - a >= 2, "short beat")
            times.extend((a, b))
    require(times and ordered(times), "overlapping turns")
