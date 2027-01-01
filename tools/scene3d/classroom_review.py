"""Build the local viewer, portable HTML and optional review bundle."""

import argparse
import base64
import json
import subprocess
import tempfile
from math import pi, sin
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

HERE = Path(__file__).resolve().parent


def pages(folder):
    web = folder / "web"
    data = json.loads((web / "review.json").read_text())
    template = (HERE / "classroom_review.html").read_text(encoding="utf8")

    def page(path):
        payload = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
        path.write_text(template.replace("__REVIEW__", payload), encoding="utf8")

    page(web / "index.html")
    files = [web / "original.png", web / "motion.webp"]
    for p in data["profiles"]:
        files.extend(web / str(p["width"]) / (k + ".webp") for k in p["layers"])
    data["files"] = {
        path.relative_to(web).as_posix(): "data:image/"
        + path.suffix[1:]
        + ";base64,"
        + base64.b64encode(path.read_bytes()).decode("ascii")
        for path in files
    }
    page(folder.with_suffix(".html"))
    return files


def video(folder):
    web = folder / "web"
    data = json.loads((web / "review.json").read_text())
    m = data["motion"]
    p = next(p for p in data["profiles"] if p["width"] == m["width"])
    path = web / str(p["width"])
    with Image.open(path / "static.webp") as im:
        base = im.convert("RGBA")
    with Image.open(path / "front.webp") as im:
        front = im.convert("RGBA")
    x, y, r, b = m["box"]
    width, height = r - x, b - y
    count = data["frames"] // data["stride"]
    rate = data["fps"] // data["stride"]
    with tempfile.TemporaryDirectory() as tmp, Image.open(web / "motion.webp") as sheet:
        for n in range(count):
            canvas = base.copy()
            u, v = (n % m["cols"]) * width, (n // m["cols"]) * height
            active = sheet.crop((u, v, u + width, v + height))
            t = 2 * pi * n / (count - 1)
            for k, piece, box in [
                ("active", active, m["box"]),
                ("front", front, p["layers"]["front"]["box"]),
            ]:
                dx, dy = data["travel"][k]
                scale = m["width"] / (data["view"][2] - data["view"][0])
                canvas.alpha_composite(
                    piece,
                    (
                        box[0] + round(scale * dx * sin(t)),
                        box[1] + round(scale * dy * sin(t / 2)),
                    ),
                )
            canvas.convert("RGB").save(Path(tmp) / f"{n:02d}.png")
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-framerate",
                str(rate),
                "-i",
                str(Path(tmp) / "%02d.png"),
                "-vf",
                "tpad=start_mode=clone:start_duration=0.5:stop_mode=clone:stop_duration=1.5",
                "-an",
                "-c:v",
                "libx264",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(folder / "demo.mp4"),
            ],
            check=True,
        )


def bundle(folder, files):
    with ZipFile(folder.with_suffix(".zip"), "w", ZIP_DEFLATED) as z:
        for path in [
            *files,
            folder / "web/index.html",
            folder / "web/review.json",
            folder / "classroom.blend",
            folder / "classroom.png",
            folder / "atlas.png",
            folder / "demo.mp4",
        ]:
            z.write(path, path.relative_to(folder))
        if (folder / "benchmark.json").exists():
            z.write(folder / "benchmark.json", "benchmark.json")
        z.write(
            HERE.parents[1] / "assets/source/studio-v1/classroom.json", "classroom.json"
        )
        z.writestr(
            "README.md",
            (HERE / "CLASSROOM.md")
            .read_text(encoding="utf8")
            .replace("../../assets/reference/classroom-v1/", ""),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument(
        "--bundle",
        action="store_true",
        help="also encode MP4 with ffmpeg and zip the review assets",
    )
    args = parser.parse_args()
    folder = args.folder.resolve()
    files = pages(folder)
    if args.bundle:
        video(folder)
        bundle(folder, files)
