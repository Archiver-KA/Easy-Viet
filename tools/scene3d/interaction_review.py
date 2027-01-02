"""Render small 12 fps study clips and package the offline review."""

import argparse
import json
import subprocess
from base64 import b64encode
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import bpy
from interactions import FRAMES, PLAN, plans
from people import catalog

HERE = Path(__file__).parent


def encode(frames, out):
    for key in plans():
        files = list((frames / key).glob("*.png"))
        if len(files) != FRAMES // 2:
            raise ValueError("incomplete render " + key)
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-y",
                "-framerate",
                "12",
                "-i",
                str(frames / key / "%03d.png"),
                "-an",
                "-c:v",
                "libx264",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(out / (key + ".mp4")),
            ],
            check=True,
        )
    with TemporaryDirectory() as tmp:
        index = Path(tmp) / "index.txt"
        index.write_text("".join(f"file '{key}.mp4'\n" for key in plans()))
        # Relative file names keep FFmpeg's default safe concat mode.
        for key in plans():
            (Path(tmp) / (key + ".mp4")).symlink_to((out / (key + ".mp4")).resolve())
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "concat",
                "-i",
                str(index),
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                str(out / "interactions.mp4"),
            ],
            check=True,
        )


def render(out):
    with TemporaryDirectory() as tmp:
        for key in plans():
            bpy.ops.wm.open_mainfile(
                filepath=str(out / (key + ".blend")), use_scripts=False
            )
            scene = bpy.context.scene
            scene.cycles.samples = 2
            scene.cycles.max_bounces = 1
            scene.render.resolution_percentage = 50
            for i in range(FRAMES // 2):
                scene.frame_set(i * 2 + 1)
                scene.render.filepath = str(Path(tmp) / key / f"{i:03d}.png")
                bpy.ops.render.render(write_still=True)
        encode(Path(tmp), out)


def package(out):
    cast = catalog()
    items = []
    for key, t in plans().items():
        people = [cast[k].person for k in t["actors"]]
        items.append(
            {
                **t,
                "names": " & ".join(p["name"] for p in people),
                "ages": " · ".join(f"{p['name']} {p['age']} tuổi" for p in people),
                "video": key + ".mp4",
                "photo": key + ".png",
            }
        )
    template = (HERE / "interaction_review.html").read_text(encoding="utf8")

    def html():
        return template.replace(
            "__TAKES__", json.dumps(items, ensure_ascii=False).replace("<", r"\u003c")
        )

    (out / "index.html").write_text(html(), encoding="utf8")
    files = ["index.html", "props.blend", "sockets.json", "interactions.mp4"]
    for item in items:
        files.extend((item["video"], item["photo"], item["id"] + ".blend"))
        for field, mime in [("photo", "image/png"), ("video", "video/mp4")]:
            data = b64encode((out / item[field]).read_bytes()).decode("ascii")
            item[field] = f"data:{mime};base64,{data}"
    out.with_suffix(".html").write_text(html(), encoding="utf8")
    with ZipFile(out.with_suffix(".zip"), "w", compression=ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(out / name, out.name + "/" + name)
        archive.write(PLAN, out.name + "/interactions.json")
        guide = (HERE / "INTERACTIONS.md").read_text(encoding="utf8")
        archive.writestr(
            out.name + "/README.md",
            guide.replace("../../assets/reference/interactions-v1/", ""),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--package-only", action="store_true")
    args = parser.parse_args()
    folder = args.out.resolve()
    if not args.package_only:
        render(folder)
    package(folder)
