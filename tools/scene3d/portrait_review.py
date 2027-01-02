"""Bundle the Blender references, review page and compressed RGBA exports."""

import argparse
import json
from base64 import b64encode
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from contract import require
from people import catalog
from PIL import Image
from portrait_library import settings

HERE = Path(__file__).parent


def package(out):
    cfg = settings()
    actors = [
        {k: b.person[k] for k in ("id", "age", "name", "heightCm")}
        for b in catalog().values()
    ]
    actors.append({"id": "buddy", "name": "Buddy"})
    images = {}
    for actor in actors:
        for theme in cfg["wardrobe"]:
            prefix = actor["id"] + "-"
            names = [prefix + theme]
            names.extend(
                prefix + ("" if theme == "signature" else theme + "-") + p["id"]
                for p in cfg["expressions"]
            )
            for i, name in enumerate(names):
                path = out / (name + ".webp")
                with Image.open(path) as im:
                    require(
                        im.mode == "RGBA" and im.height == (252 if i else 400), name
                    )
                    x, y, r, b = im.getchannel("A").getbbox()
                    require(
                        min(x, y, im.width - r) > 0 and (i or b < im.height),
                        f"cropped {name}",
                    )
                images[name] = b64encode(path.read_bytes()).decode("ascii")
    require(len(set(images.values())) == len(images), "duplicate renders")
    cfg["actors"] = actors
    text = json.dumps(cfg, ensure_ascii=False, indent=2)
    (out / "catalog.json").write_text(text + "\n", encoding="utf8")
    data = json.dumps(dict(cfg, images=images), ensure_ascii=False).replace(
        "<", r"\u003c"
    )
    page = (
        (HERE / "portrait_review.html")
        .read_text(encoding="utf8")
        .replace("__LIBRARY__", data)
    )
    (out / "index.html").write_text(page, encoding="utf8")
    out.with_suffix(".html").write_text(page, encoding="utf8")
    with ZipFile(out.with_suffix(".zip"), "w", compression=ZIP_DEFLATED) as archive:
        for name in [
            "index.html",
            "catalog.json",
            "buddy.blend",
            *[k + ".blend" for k in cfg["wardrobe"]],
            *[k + ".png" for k in cfg["wardrobe"]],
        ]:
            archive.write(out / name, out.name + "/" + name)
        for name in images:
            archive.write(out / (name + ".webp"), out.name + "/webp/" + name + ".webp")
        guide = (HERE / "PORTRAITS.md").read_text(encoding="utf8")
        archive.writestr(
            out.name + "/README.md",
            "\n".join(
                line for line in guide.splitlines() if "../../assets/" not in line
            )
            + "\n",
        )
    print(len(images), "WebPs packaged")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    package(parser.parse_args().out.resolve())
