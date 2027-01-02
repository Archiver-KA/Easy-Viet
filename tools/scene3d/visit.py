"""Bake a table visit in the linked lakeside room. Coordinates are in metres."""

import argparse
import itertools
import shutil
import subprocess
from functools import partial
from math import pi, radians, sin, sqrt
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector as V

import interaction_props
from articulation import fabric_and_hair, move_root, sit_offset
from closeup import face_keys, role
from contract import STUDIO, number, read, require, vector
from conversation import face_sample, make_mouth, mouth_cue, validate_turns
from exchange import fit_collar
from gestures import ease, pulse, rotate, solve_limb
from interaction_study import wrap
from interactions import desk, down, rz, tea
from people import build_person, catalog
from rig import SIDES
from room_batch import PLAN, SOURCE, compile_batch
from room_library import view
from room_scenes import assemble, save
from room_styles import style
from shapes import Model
from studio_motion import seat_height

VISIT = STUDIO / "visit.json"
STILL = 111


def validate(plan):
    """Limit edits to the calibrated approach, supported room and silent cues."""
    try:
        require(
            set(plan)
            == {"version", "room", "fps", "frames", "tableHeight", "seats", "turns"}
            and (plan["version"], plan["room"], plan["fps"], plan["frames"])
            == (1, "lotus-day", 24, 144)
            and all(type(plan[k]) is int for k in ("version", "frames", "fps")),
            "visit format",
        )
        require(
            number(plan["tableHeight"]) and 0.71 <= plan["tableHeight"] <= 0.73,
            "table height",
        )
        require(set(plan["seats"]) == {"vy", "minh"}, "cast")
        for key, seat in plan["seats"].items():
            require(
                set(seat) == {"at", "yaw"}
                and vector(seat["at"])
                and number(seat["yaw"]),
                "seat",
            )
            x, y, z = seat["at"]
            d = 1 if key == "vy" else -1
            radius = V((x, y)).length
            target = 0.735 if d == 1 else 0.847
            require(
                z == 0
                and abs(d * seat["yaw"] - 61) <= 1
                and abs(radius - target) < 0.005
                and (rz(radians(-seat["yaw"])) @ V(seat["at"])).y > radius - 0.003,
                "seat alignment",
            )

        def ordered(values):
            return all(
                type(f) is int and 1 <= f <= plan["frames"] for f in values
            ) and all(a < b for a, b in itertools.pairwise(values))

        validate_turns(plan["turns"], plan["seats"], ordered)
        require(plan["turns"][-1]["beats"][-1][2] < STILL, "speech during closing cue")
    except (KeyError, TypeError, AttributeError, OverflowError) as err:
        raise ValueError("Malformed visit") from err


def stance(b, seat, f):
    """Plant alternating feet in world space, then lower the pelvis between them."""
    end = V(seat["at"])
    yaw = radians(seat["yaw"])
    host = b.person["id"] == "vy"
    h = b.height
    stand = end + rz(yaw) @ V((0, -0.207, 0))
    sit = 1 if host else ease(f, 40, 60)
    start = V((1.19, -0.48, 0))
    midway = V((0.614, -0.248, 0))
    pos = start.lerp(midway, min(1, (f - 1) / 20))
    pos = pos.lerp(stand, ease(f, 20, 40)).lerp(end, sit)
    entry = radians(-111)
    turn = 1 if host else ease(f, 18, 40)
    heading = entry + (yaw - entry) * turn
    hip = b.waist - 0.056
    z = sit_offset(b).z * sit
    if not host:
        z -= (1 - sit) * (
            0.014
            + 0.021 * pulse(f, 5, 11, 16)
            + 0.027 * pulse(f, 14, 20, 26)
            + 0.039 * pulse(f, 23, 29, 35)
        )
    feet = {}
    for s in SIDES:
        lateral = V((s * b.ankle * h, 0, 0))
        at = stand + rz(yaw) @ lateral
        angle = yaw
        if not host:
            # Right foot is on the far side of the walk, nearest the seat.
            a = 1 if s == -1 else 11
            first, last = ease(f, a, a + 9), ease(f, a + 20, a + 29)
            origin = start + rz(entry) @ (lateral + V((0, -s * 0.087, 0)))
            step = V((0.837, -0.21, 0)) if s == -1 else V((0.574, -0.094, 0))
            at = origin.lerp(step, first).lerp(at, last)
            angle = entry + (yaw - entry) * last
            at.z = (0.034 if s == 1 else 0.055) * sin(pi * (first + last)) ** 2
        foot = rz(-heading) @ (at - pos) / h
        foot.z += 0.068
        # Keep both chains reachable even during double support.
        dist = (foot.xy - V((s * b.hip, 0))).length
        z = min(z, foot.z + sqrt((hip - 0.068) ** 2 - dist**2) - hip - 0.004)
        feet[s] = (foot, rz(angle - heading))
    return pos, heading, V((0, 0, z)), feet


def drink(b, f, height):
    pose = tea(b, max(1, 1 + (f - 77) * 47 / 67))
    delta = height / b.height - desk(b) - 0.025 * (ease(f, 88, 109) - ease(f, 121, 143))
    for grip in pose.hands.values():
        grip.wrist.z += delta
    pose.props["Cup"][0].z += delta
    return pose


def fit_tea_sleeves(group, b, *, seated=False, cuff_limit=None):
    """Taper towards the wrist in rest space, leaving the elbow full."""
    taper = 0.45 if seated else 0.435
    if cuff_limit:
        taper = max(taper, 1 - cuff_limit / b.arm_r)
    for obj in group.objects:
        if role(obj) == "Wrist rib":
            # The rib is a tube along its own Z axis. Keep its length.
            obj.scale.x *= 0.63
            obj.scale.y *= 0.63
        elif role(obj) == "Flexible sleeve" or (seated and role(obj) == "Flexible arm"):
            # Work in rest space before the armature bends the fabric.
            side = next(
                s
                for s, suffix in SIDES.items()
                if "Forearm" + suffix in obj.vertex_groups
            )
            _, elbow, wrist = b.arm(side)
            axis = wrist - elbow
            for v in obj.data.vertices:
                t = (v.co - elbow).dot(axis) / axis.length_squared
                center = elbow + t * axis
                v.co = v.co.lerp(center, taper * ease(t, 0.05, 0.62))


def perform(group, rig, b, plan):
    key = b.person["id"]
    host = key == "vy"
    direction = 1 if host else -1
    fabric_and_hair(group, b, walking=False)
    fit_collar(group)
    controls = face_keys(group, b)
    mouth = make_mouth(group, rig, b)
    if host:
        fit_tea_sleeves(group, b)
        for o in group.objects:
            if role(o) in ("Finger", "Thumb"):
                wrap(o, b, 1 if o.parent_bone.endswith(".L") else -1)
    bones = rig.pose.bones
    for f in range(1, plan["frames"] + 1):
        _, heading, offset, feet = stance(b, plan["seats"][key], f)
        move_root(bones["Root"], f, offset)
        blink = max(
            pulse(f, t - 2, t, t + 3)
            for t in ([30, 89, 135] if host else [17, 53, 107])
        )
        nod = pulse(f, 39, 49, 65) if host else pulse(f, 73, 83, 98)
        look = 0.31 * pulse(f, 77, 111, 143) if host else 0.5 * pulse(f, 26, 44, 65)
        face_sample(
            rig,
            b,
            controls,
            mouth,
            direction,
            f,
            {
                "look": look,
                "smile": 0.72,
                "blink": blink,
                "nod": nod,
                "point": 0,
                "mouth": mouth_cue(plan, key, f),
            },
        )
        turn = -heading * 180 / pi + (
            54 + 6 * ease(f, 15, 52) if host else -81 + 22 * ease(f, 25, 53)
        )
        rotate(
            bones["Head"],
            f,
            x=13 * look + 8 * nod - direction * 6 * (1 - ease(f, 34, 60)),
            y=direction * 2,
            z=turn,
        )
        height = plan["tableHeight"]
        if host:
            pose = drink(b, f, height)
        for s, suffix in SIDES.items():
            foot, angle = feet[s]
            solve_limb(
                bones,
                suffix,
                foot - offset,
                V((s * 0.065, -1, 0)),
                f,
                ("Leg", "Shin", "Foot"),
                angle,
            )
            if host:
                grip = pose.hands[s]
                wrist = grip.wrist - offset
                rotation = grip.rot
            else:
                reach = ease(f, 12, 68)
                hand = V((s * 0.067, -0.239, height / b.height + 0.041 - offset.z))
                wrist = V(
                    (
                        s * 0.151,
                        -0.065 + s * 0.052 * sin(f * pi / 10),
                        b.shoulder - 0.224,
                    )
                ).lerp(hand, reach)
                wrist.z += 0.106 * sin(reach * pi) + 0.049 * pulse(f, 12, 23, 37)
                # Tip the hands forward as the cuffs approach the tabletop.
                settle = ease(f, 54, 68)
                wrist.z += 0.00927 * settle
                rotation = down(
                    (1 - reach) * pi / 2 + 0.345 * reach + 0.12 * settle
                ) @ rz(s * pi * reach)
                rotate(bones["Thumb" + suffix], f, x=82)
            solve_limb(
                bones,
                suffix,
                wrist,
                # A fixed outward/downward pole lets each elbow follow the cup.
                V((s * 1.45, 0.65, -1.37)) if host else V((s * 1.36, 0.38, -1)),
                f,
                ("Upper", "Forearm", "Hand"),
                rotation,
            )
    rig.animation_data.action.name = "Visit • " + key


def furniture(scene, plan, inv):
    # Leave linked meshes untouched. Scale the vase independently of its parent.
    table = scene.objects["Part.tea"]
    table.scale = (0.928, 0.928, plan["tableHeight"] / inv["table"]["bounds"][1][2])
    scene.objects["Part.vase"].scale = tuple(0.62 / v for v in table.scale)
    scene.objects["Part.c"].hide_render = True
    for key, x in [("a", 1.269), ("b", -1.269)]:
        scene.objects["Part." + key].location = V((x, 0, 1.685))
    scene.objects["Sun"].location = V((0.272, -0.012, 1.287))
    scene.objects["Sun"].scale *= 0.67
    base = next(o for o in table.instance_collection.objects if role(o) == "Foot")
    narrow = base.copy()
    table.instance_collection.objects.unlink(base)
    table.instance_collection.objects.link(narrow)
    narrow.scale.x *= 0.67
    narrow.scale.y *= 0.67


def service(scene, plan, model, actor, b):
    # Both hands and cup sample the same path in the seated actor's local frame.
    station = interaction_props.node(model, "Service")
    station.rotation_mode = "XYZ"
    station.rotation_euler.z = actor.rotation_euler.z
    station.location = actor.location
    station.scale = (b.height,) * 3
    start = len(model.group.objects)
    interaction_props.tea(model, plan["tableHeight"] / b.height)
    for o in list(model.group.objects)[start:]:
        if not o.parent:
            o.parent = station
    cup = scene.objects["Cup"]
    for f in range(1, scene.frame_end + 1):
        cup.location = drink(b, f, plan["tableHeight"]).props["Cup"][0]
        cup.keyframe_insert("location", frame=f)


def build(folder, plan):
    validate(plan)
    spec = compile_batch(read(PLAN))[plan["room"]]
    spec["items"] = [
        o for o in spec["items"] if o["asset"] in ("floor", "wall", "lantern")
    ]
    spec["items"].append({"id": "tea", "asset": "table", "at": [0, 0, 0]})
    spec["items"].append(
        {"id": "vase", "asset": "flowers", "on": "tea", "at": [0, 0.193, 0]}
    )
    for key, seat in plan["seats"].items():
        spec["items"].append({"id": key, "asset": "stool", **seat})
    folder.mkdir(exist_ok=True, parents=True)
    for name in ("library.blend", "inventory.json"):
        shutil.copyfile(SOURCE / name, folder / name)
    inv = read(folder / "inventory.json")
    scene, groups = assemble(folder, spec, include_actor=False)
    style(scene, groups["static"], spec)
    scene.name = "Hẹn bên hồ"
    view(scene, 3.20, 1280, 896, 0.855, 16, 0)
    scene.frame_end = plan["frames"]
    scene.render.fps = plan["fps"]
    for turn in plan["turns"]:
        scene.timeline_markers.new(
            turn["speaker"] + " • " + turn["text"], frame=turn["beats"][0][1]
        )
    furniture(scene, plan, inv)
    cast = catalog()
    model = Model(groups["active"])
    for key, seat in plan["seats"].items():
        b = cast[key]
        group = build_person(scene, b, performance=partial(perform, plan=plan))
        edit = bpy.data.scenes.new("Edit • " + key)
        edit.collection.children.link(group)
        edit.frame_end = scene.frame_end
        actor = model.instance(group, key, seat["at"], yaw=radians(seat["yaw"]))
        if key == "minh":
            for f in range(1, 61):
                pos, yaw, _, _ = stance(b, seat, f)
                actor.location = pos
                actor.rotation_euler.z = yaw
                actor.keyframe_insert("location", frame=f)
                actor.keyframe_insert("rotation_euler", frame=f)
        else:
            service(scene, plan, model, actor, b)
        # Fit the cushion under the rear of the seat, allowing for its curved rim.
        stool = scene.objects["Part." + key]
        stool.location += rz(radians(seat["yaw"])) @ V((0, 0.112, 0))
        stool.scale.x = stool.scale.y = 0.79
        stool.scale.z = (seat_height(scene, actor) + 0.009) / inv["stool"]["bounds"][1][
            2
        ]
    scene.frame_set(STILL)
    save(folder, "visit", scene)
    return scene


def render(scene, path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def movie(scene, folder):
    scene.cycles.samples = 2
    scene.cycles.max_bounces = 1
    scene.render.use_simplify = True
    scene.render.simplify_subdivision_render = 1
    scene.render.resolution_percentage = 50
    with TemporaryDirectory() as tmp:
        for f in range(1, scene.frame_end + 1, 2):
            scene.frame_set(f)
            render(scene, Path(tmp) / f"{f // 2:03d}.png")
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-framerate",
                str(scene.render.fps // 2),
                "-i",
                str(Path(tmp) / "%03d.png"),
                "-c:v",
                "libx264",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                "-an",
                "-movflags",
                "+faststart",
                str(folder / "visit.mp4"),
            ],
            check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--movie", action="store_true")
    args = parser.parse_args()
    folder = args.folder.resolve()
    scene = build(folder, read(VISIT))
    if args.draft:
        scene.render.resolution_percentage = 50
        scene.cycles.samples = 2
        scene.cycles.max_bounces = 1
    render(scene, folder / "visit.png")
    if args.movie:
        movie(scene, folder)
        shutil.copyfile(VISIT, folder / "visit.json")
