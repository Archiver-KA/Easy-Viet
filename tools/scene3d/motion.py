"""Offline close-up. Keep the same camera for the set and both actors."""

import argparse
import subprocess
import tempfile
from pathlib import Path

import bpy
from cafe import CAFE, brief, build
from contract import read, require
from mathutils import Vector
from PIL import Image
from rig import END, FPS, GREETING, setup


def prepare(*, choreograph=True):
    config = read(CAFE / "scene.json")
    slide = brief(config)
    require(
        slide["type"] == "IntroSceneSlide"
        and [line["speakerId"] for line in slide["dialogue"]] == ["alex", "co_lan"],
        "unexpected greeting",
    )
    scene, layers, _ = build(config, 1, 16)
    setup(scene, layers, choreograph=choreograph)
    scene.name = "Café"
    for actor in ("co_lan", "alex"):
        # Keep the collection instances for staging, plus direct access in Pose Mode.
        edit = bpy.data.scenes.new("Edit • " + actor)
        edit.collection.children.link(scene.objects[actor].instance_collection)
        edit.frame_end = END
        edit.render.fps = FPS
    cam = scene.camera
    cam.data.ortho_scale = 2.56
    cam.location = Vector((0.05, -0.32, 1.17)) + cam.matrix_world.to_3x3() @ Vector(
        (0, 0, 10)
    )
    scene.render.resolution_x = 720
    scene.render.resolution_y = 432
    scene.render.use_persistent_data = True
    scene.frame_set(12)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
    return scene, layers


def still(scene, path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    with Image.open(path) as img:
        return img.convert("RGBA")


def frames(scene, layers, out, work, *, stills=(12, 50, 98)):
    layers["active"].hide_render = True
    backdrop = still(scene, out / "backdrop.png")
    layers["active"].hide_render = False
    layers["static"].hide_render = layers["front"].hide_render = True
    scene.render.film_transparent = True
    scene.cycles.samples = 4
    scene.cycles.max_bounces = 1
    scene.cycles.denoising_prefilter = "FAST"
    scene.cycles.denoising_quality = "FAST"
    for frame in range(1, scene.frame_end + 1):
        scene.frame_set(frame)
        actors = still(scene, work / "actors.png")
        merged = Image.alpha_composite(backdrop, actors).convert("RGB")
        merged.save(work / f"{frame:03d}.png", compress_level=1)
        if frame == 12:
            merged.save(out / "poster.webp", quality=88, method=6)
        if frame in stills:
            actors.save(out / f"actors-{frame}.png")


def encode(work, out, *, end=END, second="offer", speech=None):
    for name, first, count in [
        ("hello", 1, GREETING),
        (second, GREETING + 1, end - GREETING),
        ("cafe", 1, end),
    ]:
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-framerate",
                str(FPS),
                "-start_number",
                str(first),
                "-i",
                str(work / "%03d.png"),
                *(["-i", str(speech)] if speech and first == 1 else []),
                "-frames:v",
                str(count),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "17",
                "-preset",
                "medium",
                *(["-c:a", "aac", "-b:a", "96k"] if speech and first == 1 else ["-an"]),
                "-movflags",
                "+faststart",
                str(out / (name + ".mp4")),
            ],
            check=True,
        )


def check_tools(out):
    require(bpy.app.version == (4, 4, 0), "requires bpy 4.4.0")
    require(not out.exists(), "use a new directory")
    version = subprocess.check_output(["ffmpeg", "-version"], text=True)
    require(
        version.split()[2].split("-")[0] == "7.1.5" and "--enable-libx264" in version,
        "requires ffmpeg 7.1.5 with libx264",
    )


def run(out):
    check_tools(out)
    scene, layers = prepare()
    out.mkdir(parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "cafe-motion.blend"), compress=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        work = Path(tmp)
        frames(scene, layers, out, work)
        encode(work, out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output.resolve())
