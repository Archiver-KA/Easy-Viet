"""Phase four. Stage a shared grip and a two-speaker performance."""

import argparse
import tempfile
from math import radians
from pathlib import Path

import bpy
from cafe import CAFE, LESSON, brief
from contract import digest, read, require
from gestures import action_library, expression
from handoff import STAGE, transfer
from mathutils import Euler, Vector
from motion import check_tools, encode, frames, prepare
from rig import FPS, GREETING


def plan_for_shot(path=CAFE / "performance.json"):
    plan = read(path)
    slide = brief(read(CAFE / "scene.json"))
    require(
        plan["version"] == 1 and plan["lessonHash"] == digest(LESSON),
        "lesson version mismatch",
    )
    require(plan["fps"] == FPS and plan["greetingEnd"] == GREETING, "invalid timebase")
    require(set(plan["actors"]) == {"alex", "co_lan"}, "wrong cast")
    for cues in plan["actors"].values():
        require(1 <= cues["wave"] <= GREETING - 38, "wave outside greeting")
        require(
            cues["blink"] and all(1 <= b <= plan["end"] for b in cues["blink"]),
            "invalid blink",
        )
        for name in ("nod", "delight"):
            a, b, c = cues[name]
            require(1 <= a < b < c <= plan["end"], "invalid expression")
    t = plan["transfer"]
    require(
        GREETING
        < t["reach"]
        < t["contact"]
        < t["release"]
        < t["settle"]
        <= plan["end"]
        <= 240,
        "invalid transfer",
    )
    last = 0
    for turn, line in zip(plan["turns"], slide["dialogue"], strict=True):
        require(turn["speaker"] == line["speakerId"], "wrong speaker")
        require(last < turn["start"] < turn["end"] <= GREETING, "turn overlap")
        last = turn["end"]
        require(
            " ".join(s[0] for s in turn["syllables"])
            == line["textVi"].lower().strip("."),
            "wrong words",
        )
        previous = turn["start"] - 1
        for word, a, b in turn["syllables"]:
            require(previous < a < b <= last, "bad syllable")
            previous = b
    return plan


def stage(plan, levels):
    scene, layers = prepare(choreograph=False)
    scene.frame_end = plan["end"]
    scene.timeline_markers.clear()
    for turn in plan["turns"]:
        for word, start, _ in turn["syllables"]:
            scene.timeline_markers.new(turn["speaker"] + " • " + word, frame=start)
    for name, f in plan["transfer"].items():
        scene.timeline_markers.new(name, frame=f)
    # Keep the negative space between the faces free of brewing equipment.
    for ob in bpy.data.collections["Saigon"].objects:
        if ob.name.startswith("Brewing"):
            ob.location.x -= 0.39
            ob.location.y += 0.22
    cam = scene.camera
    cam.data.ortho_scale = 2.19
    cam.rotation_euler = Euler((radians(66), 0, radians(45)))
    cam.location = STAGE @ Vector(
        (0, -0.13, 1.255)
    ) + cam.rotation_euler.to_matrix() @ Vector((0, 0, 10))
    for actor in plan["actors"]:
        lan = actor == "co_lan"
        ob = scene.objects[actor]
        ob.location = STAGE @ Vector((-0.442 if lan else 0.405, 0, 0))
        ob.rotation_euler.z = radians(45 + (65 if lan else -65))
        bpy.data.scenes["Edit • " + actor].frame_end = plan["end"]
        expression(
            ob.instance_collection,
            plan["actors"][actor],
            lan,
            levels.get(actor, {}),
            plan["end"],
        )
    bpy.context.view_layer.update()
    transfer(scene, layers, plan)
    scene.frame_set(12)
    return scene, layers


def master(plan, voices, out):
    from speech import dialogue

    speech = out / "dialogue.wav" if voices else None
    scene, layers = stage(plan, dialogue(plan, voices, speech))
    action_library(scene, plan, out / "gestures.blend")
    if speech:
        editor = scene.sequence_editor_create()
        editor.strips.new_sound("Vietnamese • local preview", str(speech), 1, 1)
        scene.render.use_sequencer = False
        bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(
        filepath=str(out / "cafe-performance.blend"), compress=True
    )
    return scene, layers, speech


def run(out, voices):
    check_tools(out)
    plan = plan_for_shot()
    out.mkdir(parents=True)
    scene, layers, speech = master(plan, voices, out)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        work = Path(tmp)
        frames(scene, layers, out, work, stills=(12, 45, 110, 148))
        encode(work, out, end=plan["end"], second="handoff", speech=speech)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--voices",
        type=Path,
        help="Optional directory with one mono 24 kHz PCM16 WAV per speaker.",
    )
    args = parser.parse_args()
    run(args.output.resolve(), args.voices)
