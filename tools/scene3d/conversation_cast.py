"""Audition a single conversational role on every human in the library."""

import argparse
from functools import partial
from pathlib import Path

import bpy
from closeup import face_keys
from conversation import (
    DIRECTIONS,
    cues,
    face_sample,
    first_beat,
    load_plan,
    make_mouth,
)
from ensemble import camera
from people import catalog
from portrait_library import build, prepare_portrait, settings


def audition(group, rig, b, plan, actor):
    prepare_portrait(group, rig, b)
    controls = face_keys(group, b)
    mouth = make_mouth(group, rig, b)
    for frame in range(1, plan["end"] + 1):
        face_sample(
            rig, b, controls, mouth, DIRECTIONS[actor], frame, cues(plan, actor, frame)
        )
    rig.animation_data.action.name = rig.name + " • " + actor.title()
    group["rigVersion"] = "full-body-v1"


def library(plan, actor):
    scene = build("signature", settings(), partial(audition, plan=plan, actor=actor))
    scene.name = "Đối chiếu • Vai " + actor.title()
    for edit in bpy.data.scenes:
        edit.frame_end = plan["end"]
        edit.render.fps = plan["fps"]
        edit.timeline_markers.clear()
        for t in plan["turns"]:
            label = "Nói" if t["speaker"] == actor else "Nghe"
            edit.timeline_markers.new(label + " • " + t["text"], frame=t["beats"][0][1])
        for _, peak, _ in plan["actors"][actor]["nod"]:
            edit.timeline_markers.new("Gật đầu", frame=peak)
    scene.frame_set(first_beat(plan, actor)[1])
    return scene


def strip(scene, path):
    """Align heads for comparison only, leaving the saved metric file intact."""
    bodies = catalog()
    for i, (key, b) in enumerate(bodies.items()):
        actor = scene.objects[key]
        scale = 0.147 / (b.height * b.r)
        actor.scale = (scale,) * 3
        actor.location = (
            (i - (len(bodies) - 1) / 2) * 0.6,
            0,
            1.32 - (1 - b.r) * b.height * scale,
        )
    camera(scene, 240 * len(bodies), 284, 0.6 * len(bodies), 1.29)
    scene.cycles.samples = 5
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--role", choices=DIRECTIONS, default="minh")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    scene = library(load_plan(), args.role)
    scene.render.filepath = "//cast-" + args.role + ".png"
    bpy.ops.wm.save_as_mainfile(
        filepath=str(args.out.resolve() / ("cast-" + args.role + ".blend")),
        compress=True,
    )
    strip(scene, args.out.resolve() / ("cast-" + args.role + ".png"))
