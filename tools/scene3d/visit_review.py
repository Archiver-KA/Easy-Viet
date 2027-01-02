"""Package the silent movie and its Vietnamese dialogue in one offline player."""

import argparse
import base64
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from contract import read
from visit import STILL, validate


def review(folder, *, compare=False):
    plan = read(folder / "visit.json")
    validate(plan)
    data = json.dumps({**plan, "still": STILL}, ensure_ascii=False).replace(
        "<", r"\u003c"
    )
    html = Path(__file__).with_suffix(".html").read_text(encoding="utf8")
    movie = base64.b64encode((folder / "visit.mp4").read_bytes()).decode("ascii")
    comparison = (
        base64.b64encode((folder / "elbows.mp4").read_bytes()).decode("ascii")
        if compare
        else ""
    )
    page = (
        html.replace("__VIDEO__", movie)
        .replace("__COMPARISON__", comparison)
        .replace("__PLAN__", data)
    )
    (folder / "index.html").write_text(page, encoding="utf8")
    folder.with_suffix(".html").write_text(page, encoding="utf8")
    with ZipFile(folder.with_suffix(".zip"), "w", ZIP_DEFLATED) as archive:
        if compare:
            archive.write(folder / "elbows.mp4", "elbows.mp4")
        for name in (
            "index.html",
            "visit.json",
            "visit.blend",
            "visit.mp4",
            "visit.png",
            "library.blend",
            "inventory.json",
        ):
            archive.write(folder / name, name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--compare", action="store_true")
    args = parser.parse_args()
    review(args.folder.resolve(), compare=args.compare)
