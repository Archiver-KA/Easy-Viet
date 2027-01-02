"""Package the silent movie and its Vietnamese dialogue in one offline player."""

import argparse
import base64
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from contract import read
from visit import STILL, validate


def review(folder):
    plan = read(folder / "visit.json")
    validate(plan)
    data = json.dumps({**plan, "still": STILL}, ensure_ascii=False).replace(
        "<", r"\u003c"
    )
    html = Path(__file__).with_suffix(".html").read_text(encoding="utf8")
    movie = base64.b64encode((folder / "visit.mp4").read_bytes()).decode("ascii")
    page = html.replace("__VIDEO__", movie).replace("__PLAN__", data)
    (folder / "index.html").write_text(page, encoding="utf8")
    folder.with_suffix(".html").write_text(page, encoding="utf8")
    with ZipFile(folder.with_suffix(".zip"), "w", ZIP_DEFLATED) as archive:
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
    review(parser.parse_args().folder.resolve())
