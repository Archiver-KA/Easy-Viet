"""Render the two returns at matching Blender frames, at half speed for review."""

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy

from contract import require
from visit import STILL, VISIT, render

PREVIOUS = VISIT.parents[2] / "reference/visit-v1"


def closeup(folder, frames):
    bpy.ops.wm.open_mainfile(filepath=str(folder / "visit.blend"), use_scripts=False)
    scene = bpy.context.scene
    r = scene.render
    require(
        (scene.frame_start, scene.frame_end, r.fps, r.fps_base) == (1, 144, 24, 1)
        and (r.resolution_x, r.resolution_y, r.resolution_percentage)
        == (1280, 896, 100),
        "Expected a 24 fps, 1280 × 896 lakeside visit",
    )
    # Same camera and pixel rectangle in both takes. Keep both elbows in view.
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = 200 / 1280, 584 / 1280
    r.border_min_y, r.border_max_y = 348 / 896, 796 / 896
    r.use_simplify = True
    r.simplify_subdivision_render = 1
    scene.cycles.samples = 2
    scene.cycles.max_bounces = 1
    frames.mkdir()
    for f in range(STILL, scene.frame_end + 1):
        scene.frame_set(f)
        render(scene, frames / f"{f:03}.png")


def compare(folder):
    with TemporaryDirectory() as tmp:
        args = ["ffmpeg", "-y", "-loglevel", "error"]
        for path, label in [(PREVIOUS, "before"), (folder, "after")]:
            frames = Path(tmp) / label
            closeup(path, frames)
            args.extend(
                [
                    "-framerate",
                    "12",
                    "-start_number",
                    str(STILL),
                    "-i",
                    str(frames / "%03d.png"),
                ]
            )
        filters = (
            "hstack=inputs=2,pad=iw:ih+56:0:56:0x153c35,"
            "drawbox=x=383:y=0:w=2:h=ih:c=0x153c35:t=fill,"
            "drawtext=font='DejaVu Sans':text='Trước · 15':fontsize=23:fontcolor=white:x=192-tw/2:y=16,"
            "drawtext=font='DejaVu Sans':text='Sau · 16':fontsize=23:fontcolor=0xffcc91:x=576-tw/2:y=16"
        )
        subprocess.run(
            [
                *args,
                "-filter_complex",
                filters,
                "-an",
                "-c:v",
                "libx264",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(folder / "elbows.mp4"),
            ],
            check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    compare(parser.parse_args().folder.resolve())
