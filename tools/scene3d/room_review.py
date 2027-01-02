"""Local HTML inventory with pointers projected from actual Blender instances."""

import argparse
import base64
import io
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import bpy
from bpy_extras.object_utils import world_to_camera_view
from contract import LAYERS, read, require
from mathutils import Vector
from PIL import Image
from room_scenes import PLAN, layouts

HERE = Path(__file__).resolve().parent


def src(image):
    buffer = io.BytesIO()
    image.save(buffer, "WEBP", quality=91, method=5)
    return "data:image/webp;base64," + base64.b64encode(buffer.getvalue()).decode(
        "ascii"
    )


def room(folder, key, spec, items):
    bpy.ops.wm.open_mainfile(filepath=str(folder / (key + ".blend")), use_scripts=False)
    scene = bpy.context.scene
    scene.frame_set(scene.frame_current)
    points = {}
    for o in spec["items"]:
        k = o["asset"]
        low, high = map(Vector, items[k]["bounds"])
        obj = scene.objects["Part." + o["id"]]
        center = (low + high) * 0.5
        if k == "floor":
            center = Vector((0.74, -1.68, 0))
        if k == "wall":
            center = Vector((1.47, 0, 2.544))
        x, y, z = world_to_camera_view(scene, scene.camera, obj.matrix_world @ center)
        xy = [round((1728 * x - 312) / 11.04, 3), round(100 * (1 - y), 3)]
        require(z > 0 and all(0 < v < 100 for v in xy), o["id"])
        points.setdefault(k, []).append(xy)
    with Image.open(folder / (key + ".png")) as im:
        return {"title": spec["title"], "src": src(im), "points": points}


def review(folder, bundle):
    items = read(folder / "inventory.json")
    with Image.open(folder / "catalog.png") as grid:
        for n, item in enumerate(items.values()):
            x, y = n % 6 * 320, n // 6 * 320
            item["src"] = src(grid.crop((x, y, x + 320, y + 320)))
    rooms = {k: room(folder, k, s, items) for k, s in layouts().items()}
    payload = json.dumps({"items": items, "rooms": rooms}, ensure_ascii=False).replace(
        "<", r"\u003c"
    )
    page = (
        (HERE / "room_review.html")
        .read_text(encoding="utf8")
        .replace("__DATA__", payload)
    )
    folder.with_suffix(".html").write_text(page, encoding="utf8")
    if bundle:
        with ZipFile(folder.with_suffix(".zip"), "w", ZIP_DEFLATED) as z:
            z.writestr("index.html", page)
            z.write(PLAN, "rooms.json")
            z.writestr(
                "README.md",
                (HERE / "ROOMS.md")
                .read_text(encoding="utf8")
                .replace("../../assets/reference/rooms-v1/", ""),
            )
            for p in ["inventory.json", "library.blend", "catalog.png"]:
                z.write(folder / p, p)
            for k in rooms:
                for p in [
                    k + ".png",
                    k + ".blend",
                    k + "/atlas.png",
                    *(k + "/" + layer + ".webp" for layer in LAYERS),
                ]:
                    z.write(folder / p, p)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--bundle", action="store_true")
    args = parser.parse_args()
    review(args.folder.resolve(), args.bundle)
