"""Build independent seated Blender shots from a validated batch."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector as V

from articulation import apron_fold, move_root, sit_offset
from closeup import role
from contract import read, require
from ensemble import setup
from gestures import solve_limb
from interaction_props import OBJECTS, node
from interaction_study import perform
from interactions import FRAMES, desk, plans
from people import build_person, catalog
from rig import SIDES
from room_library import view, write_json
from seated import PLAN, all_actions, ankle_distance, fit, jobs, tracks
from shapes import Model
from visit import fit_tea_sleeves, render


def pose_legs(scene, group, rig, b, job):
    """Determine the support plane on the bent garment, before rig scaling."""
    bones = rig.pose.bones
    offset = sit_offset(b)
    move_root(bones["Root"], 1, offset)
    for s, suffix in SIDES.items():
        ankle = V((s * b.ankle, -ankle_distance(b, job), 0.068))
        solve_limb(
            bones,
            suffix,
            ankle - offset,
            V((s * 0.065, -1, 0)),
            1,
            ("Leg", "Shin", "Foot"),
        )
    scene.frame_set(1)
    trousers = next(o for o in group.objects if role(o) == "Trousers")
    obj = trousers.evaluated_get(bpy.context.evaluated_depsgraph_get())
    points = [obj.matrix_world @ v.co for v in obj.data.vertices]
    return min(p.z for p in points if p.y > -0.05) * b.height


def furnish(m, job, b, seat):
    w, d, top = job.table
    cw, cd, cz = job.chair
    h = b.height
    x, y, _ = seat.actor
    wood = "B87548"
    mint = "44887C"
    pale = "F2C586"
    m.box("Floor", (0, 0, -0.045), (30, 30, 0.09), "EAD9C3")
    m.box("Table", (0, -d / 2, top - 0.015), (w, d, 0.03), pale, 0.014)
    for s in SIDES:
        for t in SIDES:
            m.box(
                "Desk leg",
                (s * (w / 2 - 0.05), -0.5 * d + t * (0.5 * d - 0.05), (top - 0.03) / 2),
                (0.046, 0.046, top - 0.03),
                mint,
                0.009,
            )
    # Leave the front edge behind the bend of the knees even on a deep chair.
    cy = y + cd / 2 - 0.066 * h
    m.box("Chair", (x, cy, cz - 0.027), (cw, cd, 0.054), wood, 0.017)
    for s in SIDES:
        for t in SIDES:
            m.box(
                "Chair leg",
                (x + s * (cw / 2 - 0.037), cy + t * (cd / 2 - 0.037), (cz - 0.054) / 2),
                (0.035, 0.035, cz - 0.054),
                wood,
                0.006,
            )
    if seat.seat - cz > 1e-5:
        m.box(
            "Booster",
            (x, cy, (seat.seat + cz) / 2),
            (cw - 0.01, cd - 0.01, seat.seat - cz),
            mint,
            0.017,
        )
    back = max(cy + cd / 2, y + 0.108 * h)
    for s in SIDES:
        m.rod(
            "Back support",
            (x + s * cw * 0.38, cy + cd / 2 - 0.025, cz - 0.025),
            (x + s * cw * 0.38, back, seat.seat + 0.22 * h),
            0.014,
            wood,
        )
    m.box("Back", (x, back, seat.seat + 0.19 * h), (cw, 0.045, 0.123 * h), mint, 0.02)
    if seat.feet > 1e-5:
        m.box(
            "Footrest",
            (x, y - seat.ankle - 0.044 * h, seat.feet / 2),
            (0.32 * h, 0.183 * h, seat.feet),
            "C18D63",
            0.008,
        )


def build(job):
    b = catalog()[job.actor]
    sc = setup()
    sc.name = job.id
    sc.frame_end = FRAMES
    sc.timeline_markers.clear()
    take = plans()[job.action]
    for f, label in take["cues"]:
        sc.timeline_markers.new(label, frame=f)

    def bake(group, rig, body):
        nonlocal seat, poses
        seat = fit(job, body, pose_legs(sc, group, rig, body, job))
        poses = tracks(job, body, seat)
        fit_tea_sleeves(
            group,
            body,
            seated=True,
            cuff_limit=0.023 if job.action == "tea" and body.arm_r > 0.05 else None,
        )
        for o in group.objects:
            if role(o) == "Apron":
                apron_fold(o, body)
                o.data.shape_keys.animation_data_clear()
                o.data.shape_keys.key_blocks["Lap"].value = 1
                o.data.shape_keys.key_blocks["Stride"].value = 0
        poles = {s: V((s * 1.45, 0.65, -1.05)) for s in SIDES}
        perform(group, rig, body, job.action, poses, 0, poles=poles)

    poses = seat = None
    group = build_person(sc, b, performance=bake)
    m = Model(sc.collection)
    m.instance(group, job.actor, seat.actor)
    edit = bpy.data.scenes.new("Edit • " + job.actor)
    edit.collection.children.link(group)
    edit.frame_end = FRAMES
    furnish(m, job, b, seat)
    root = node(m, "Workspace")
    root.location = seat.workspace
    root.scale = (b.height,) * 3
    start = len(m.group.objects)
    OBJECTS[job.action](m, desk(b))
    for obj in list(m.group.objects)[start:]:
        if not obj.parent:
            obj.parent = root
    for f, pose in enumerate(poses, 1):
        for key, (at, rot) in pose.props.items():
            o = sc.objects[key]
            o.location = at
            o.rotation_quaternion = rot
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)
    height = seat.feet + b.height * (1 + sit_offset(b).z)
    view(sc, max(1.27 * height, 1.55 * job.table[0]), 640, 640, height * 0.48, 18, 54)
    sc.render.film_transparent = False
    sc.world.color = (0.69, 0.66, 0.60)
    sc.cycles.samples = 3
    sc.cycles.max_bounces = 1
    sc.frame_set(take["still"])
    return sc, seat


def batch(config, out, preview=True):
    queue = jobs(config)
    require(not out.exists() or not any(out.iterdir()), "use a new or empty folder")
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        folder = Path(tmp)
        report = {}
        for key, job in queue.items():
            scene, seat = build(job)
            print("FIT", key, seat, flush=True)
            report[key] = {
                "actor": job.actor,
                "action": job.action,
                "at": list(seat.actor),
                "seat": seat.seat,
                "booster": seat.seat - job.chair[2],
                "footrest": seat.feet,
                "workspace": list(seat.workspace),
            }
            scene.render.filepath = "//" + key + ".png"
            bpy.ops.wm.save_as_mainfile(
                filepath=str(folder / (key + ".blend")), compress=True
            )
            if preview:
                render(scene, folder / (key + ".png"))
        write_json(folder / "batch.json", config)
        write_json(folder / "fits.json", report)
        if out.exists():
            out.rmdir()
        Path(tmp).rename(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--config", type=Path, default=PLAN)
    parser.add_argument("--no-render", action="store_true")
    parser.add_argument(
        "--all-actions",
        action="store_true",
        help="Sweep the four standard prop depths per shot",
    )
    args = parser.parse_args()
    config = read(args.config)
    if args.all_actions:
        config = all_actions(config)
    batch(config, args.folder.resolve(), not args.no_render)
