"""Review rendered batches locally. Do not mix stale layers with a new configuration."""

import argparse
import base64
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from contract import LAYERS, STUDIO, read, require
from PIL import Image
from room_batch import compile_batch
from room_review import src

HERE = Path(__file__).resolve().parent


def review(folder, bundle=False):
    config = read(folder / "batch.json")
    jobs = compile_batch(config)
    cast = {p["id"]: p["name"] for p in read(STUDIO / "people.json")}
    cast["buddy"] = "Buddy"
    data = {"config": config, "people": cast, "shots": []}
    files = ["library.blend", "inventory.json", "batch.json"]
    for uid, s in jobs.items():
        item = read(folder / uid / "shot.json")
        require(item["spec"] == s and item["id"] == uid, "render out of date: " + uid)
        layers = {}
        for k in LAYERS:
            file = uid + "/" + k + ".webp"
            content = (folder / file).read_bytes()
            require(len(content) == item["webp"][k], file)
            layers[k] = "data:image/webp;base64," + base64.b64encode(content).decode(
                "ascii"
            )
            files.append(file)
        with Image.open(folder / (uid + ".png")) as im:
            im.thumbnail((240, 240))
            thumb = src(im)
        data["shots"].append(
            {
                "set": s["set"],
                "time": s["time"],
                "bytes": item["webp"],
                "thumb": thumb,
                "layers": layers,
            }
        )
        files.extend(
            [uid + ".png", uid + ".blend", uid + "/atlas.png", uid + "/shot.json"]
        )
    payload = json.dumps(data, ensure_ascii=False).replace("<", r"\u003c")
    page = (
        (HERE / "batch_review.html")
        .read_text(encoding="utf8")
        .replace("__DATA__", payload)
    )
    folder.with_suffix(".html").write_text(page, encoding="utf8")
    if bundle:
        with ZipFile(folder.with_suffix(".zip"), "w", ZIP_DEFLATED) as z:
            z.writestr("index.html", page)
            z.writestr(
                "README.md",
                (HERE / "BATCH.md")
                .read_text(encoding="utf8")
                .replace("../../assets/reference/batch-v1/", ""),
            )
            for name in files:
                z.write(folder / name, name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--bundle", action="store_true")
    args = parser.parse_args()
    review(args.folder.resolve(), args.bundle)
