"""Export the editable take and registered camera views for offline review."""

import argparse
import subprocess
from math import radians
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from ensemble import camera
from exchange import DIRECTIONS, END, build
from motion import still
from people import catalog


def pictures(scene, out):
    scene.frame_set(37)
    still(scene, out / "exchange.png")
    camera(scene, 960, 484, 0.88, 1.067, 26)
    scene.camera.location.y -= 0.109
    still(scene, out / "grip.png")
    # Isolate each actor after the main shot. Keep the same lighting for both.
    for o in scene.objects:
        if o.type not in ("LIGHT", "CAMERA"):
            o.hide_render = True
    scene.render.film_transparent = True
    scene.cycles.samples = 8
    for key, d in DIRECTIONS.items():
        actor = scene.objects[key]
        b = catalog()[key]
        actor.hide_render = False
        actor.location = (0, 0, 0)
        camera(scene, 512, 512, 3.33 * b.r * b.height, (1 - 0.96 * b.r) * b.height)
        for f, name, angle in [(68, "smile", -5), (28, "focus", 38)]:
            actor.rotation_euler.z = radians(d * angle)
            scene.frame_set(f)
            still(scene, out / f"{key}-{name}.png")
        actor.hide_render = True


def encode(path, out):
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-y",
            "-framerate",
            "24",
            "-start_number",
            "1",
            "-i",
            str(path / "%03d.png"),
            "-frames:v",
            str(END),
            "-an",
            "-c:v",
            "libx264",
            "-crf",
            "15",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(out / "exchange.mp4"),
        ],
        check=True,
    )


def movie(scene, out):
    scene.cycles.samples = 3
    scene.render.resolution_percentage = 48
    with TemporaryDirectory() as tmp:
        for f in range(1, END + 1):
            scene.frame_set(f)
            still(scene, Path(tmp) / f"{f:03}.png")
        encode(Path(tmp), out)


def export(out, video):
    out.mkdir(parents=True, exist_ok=True)
    scene = build()
    scene.cycles.samples = 12
    scene.render.filepath = "//exchange.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "exchange.blend"), compress=True)
    if video:
        movie(scene, out)
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 12
    pictures(scene, out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--stills", action="store_true")
    args = parser.parse_args()
    export(args.out.resolve(), not args.stills)
