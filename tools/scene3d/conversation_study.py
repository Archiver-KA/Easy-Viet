"""Bake and render the offline take, including a separate captioned copy."""

import argparse
import json
import subprocess
from base64 import b64encode
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import bpy
from conversation import PLAN, first_beat, load_plan, make, milestones
from motion import still
from people import catalog

HERE = Path(__file__).resolve().parent


def pictures(scene, out):
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 10
    for f, name in [(22, "conversation"), (95, "transfer")]:
        scene.frame_set(f)
        still(scene, out / (name + ".png"))


def captions(plan):
    def stamp(frame):
        seconds, ms = divmod(round((frame - 1) * 1000 / plan["fps"]), 1000)
        minutes, seconds = divmod(seconds, 60)
        return f"{minutes // 60:02}:{minutes % 60:02}:{seconds:02},{ms:03}"

    result = []
    for i, t in enumerate(plan["turns"], 1):
        a = stamp(t["beats"][0][1])
        b = stamp(t["beats"][-1][2] + 1)
        result.append(f"{i}\n{a} --> {b}\n{t['speaker'].title()} · {t['text']}\n")
    return "\n".join(result)


def encode(plan, frames, out):
    (out / "conversation.srt").write_text(captions(plan), encoding="utf8")
    style = "FontName=DejaVu Sans,FontSize=16,BackColour=&H55182613,BorderStyle=3,Outline=2,Shadow=0,MarginV=17"
    for name, filters in [
        ("clean.mp4", []),
        (
            "conversation.mp4",
            ["-vf", f"subtitles=conversation.srt:force_style='{style}'"],
        ),
    ]:
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-loglevel",
                "error",
                "-y",
                "-framerate",
                str(plan["fps"]),
                "-start_number",
                "1",
                "-i",
                str(frames.resolve() / "%03d.png"),
                "-frames:v",
                str(plan["end"]),
                *filters,
                "-an",
                "-c:v",
                "libx264",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                name,
            ],
            cwd=out,
            check=True,
        )


def movie(scene, plan, out):
    scene.cycles.samples = 2
    scene.cycles.max_bounces = 1
    scene.render.resolution_percentage = 48
    with TemporaryDirectory() as tmp:
        for f in range(1, plan["end"] + 1):
            scene.frame_set(f)
            still(scene, Path(tmp) / f"{f:03}.png")
        encode(plan, Path(tmp), out)


def package(plan, out):
    cast = [{k: b.person[k] for k in ("name", "age")} for b in catalog().values()]
    data = json.dumps(
        {
            **plan,
            "markers": milestones(plan),
            "cast": cast,
            "audition": first_beat(plan, "minh"),
        },
        ensure_ascii=False,
    ).replace("<", r"\u003c")
    html = (
        (HERE / "conversation_review.html")
        .read_text(encoding="utf8")
        .replace("__DATA__", data)
    )
    (out / "index.html").write_text(html, encoding="utf8")
    for name, mime in [("clean.mp4", "video/mp4"), ("cast-minh.png", "image/png")]:
        encoded = b64encode((out / name).read_bytes()).decode("ascii")
        html = html.replace(f'src="{name}"', f'src="data:{mime};base64,{encoded}"')
    out.with_suffix(".html").write_text(html, encoding="utf8")
    with ZipFile(out.with_suffix(".zip"), "w", compression=ZIP_DEFLATED) as archive:
        for name in (
            "index.html",
            "conversation.blend",
            "conversation.srt",
            "conversation.mp4",
            "clean.mp4",
            "conversation.png",
            "transfer.png",
            "cast-minh.blend",
            "cast-minh.png",
        ):
            archive.write(out / name, out.name + "/" + name)
        archive.write(PLAN, out.name + "/conversation.json")
        guide = (HERE / "CONVERSATION.md").read_text(encoding="utf8")
        archive.writestr(
            out.name + "/README.md",
            guide.replace("../../assets/reference/conversation-v1/", ""),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--stills", action="store_true")
    options.add_argument("--package", action="store_true")
    args = parser.parse_args()
    out = args.out.resolve()
    plan = load_plan()
    if args.package:
        package(plan, out)
    else:
        out.mkdir(parents=True, exist_ok=True)
        scene = make(plan)
        scene.render.filepath = "//conversation.png"
        bpy.ops.wm.save_as_mainfile(
            filepath=str(out / "conversation.blend"), compress=True
        )
        pictures(scene, out)
        if not args.stills:
            movie(scene, plan, out)
