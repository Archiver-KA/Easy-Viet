"""Verify the complete café delivery and assemble its offline visual review."""

import base64
import json
import sys
from pathlib import Path

import bpy
from cafe import CAFE, LESSON, brief
from contract import BAND, LAYERS, PAD_X, PAD_Y, STUDIO, digest, load, read, require
from mathutils import Vector
from PIL import Image
from render import check
from studio import projection


def verify_room(out):
    room = read(out / "Buddy-Cafe.json")
    require(room["schema"] == "Buddy.V6.room.1" and room["cell_m"] == 0.3, "Buddy room")
    ids = {"user_prop_phin_filter", "user_prop_caphe_suada"}
    require(set(room["static"]) == ids, "Buddy meshes")
    (table,) = [obj for obj in room["items"] if obj["asset"] == "coffee"]
    extra = [obj for obj in room["items"] if obj["asset"] in ids]
    require(
        len(room["items"]) == 47 and {o["asset"] for o in extra} == ids, "Buddy items"
    )
    triangles = 0
    for item in extra:
        require(item["parent"] == table["id"], "detached drink")
        require(abs(item["height"] - 0.583) < 0.001, "drink height")
        for _, _, vertices, indices in room["static"][item["asset"]]["parts"]:
            require(
                len(vertices) % 3 == 0
                and len(vertices) <= 18000
                and len(indices) % 3 == 0,
                "mesh size",
            )
            require(
                0 <= min(indices) <= max(indices) < len(vertices) // 3,
                "triangle indices",
            )
            triangles += len(indices) // 3
    require(0 < triangles <= 30000, "Buddy triangles")
    with bpy.data.libraries.load(str(out / "coffee.blend")) as (src, _):
        require({key[5:] for key in ids} == set(src.collections), "incomplete library")


def verify_images(out, k):
    w, h = (x * k for x in BAND)
    atlas = Image.open(out / "atlas.png")
    require(atlas.size == (w, h * 3) and atlas.mode == "RGBA", "atlas format")
    preview = Image.new("RGBA", (w, h))
    for i, key in enumerate(LAYERS):
        with Image.open(out / (key + ".png")) as im:
            check(key, im)
            require(
                im.tobytes() == atlas.crop((0, h * i, w, h * (i + 1))).tobytes(), key
            )
            with Image.open(out / (key + ".webp")) as encoded:
                require(
                    im.getchannel("A").tobytes()
                    == encoded.convert("RGBA").getchannel("A").tobytes(),
                    "alpha",
                )
            preview.alpha_composite(im)
    center = preview.crop((PAD_X * k, PAD_Y * k, w - PAD_X * k, h - PAD_Y * k))
    require(center.tobytes() == Image.open(out / "cafe.png").tobytes(), "registration")
    for name in ["greeting", "coffee"]:
        require(Image.open(out / (name + ".webp")).size == (960, 600), "closeup")


def verify_scene(out, info, config):
    _, catalog, props, _ = load(STUDIO / "study.json")
    bpy.ops.wm.open_mainfile(filepath=str(out / "cafe.blend"), use_scripts=False)
    s = bpy.context.scene
    require(s.camera.data.type == "ORTHO", "camera")
    for item, source in zip(info["objects"], config["items"], strict=True):
        require(
            item["id"] == source["id"] and item["asset"] == source["asset"],
            "id mismatch",
        )
        obj = s.objects[item["id"]]
        require(obj.name in bpy.data.collections[source["layer"]].objects, "layer")
        require(obj.instance_collection.name == item["collection"], "source collection")
        pin = Vector(item["worldM"])
        require(projection(s, pin) == item["xy"], "projection")
        delta = obj.matrix_world.translation - Vector(item["at"])
        require(delta.xy.length < 0.0001, "location")
        if item["asset"] in props:
            require(
                obj.instance_collection.name == "V6." + item["asset"], "Buddy source"
            )
        if "on" in source:
            table = s.objects[source["on"]]
            surface = catalog["assets"]["coffee"]["bounds"][1][2]
            top = table.matrix_world @ Vector((0, 0, surface))
            require(
                abs(obj.location.z - top.z) < 0.0001
                and (obj.location - top).length < 0.27,
                "table contact",
            )


def review(out):
    config = read(CAFE / "scene.json")
    slide = brief(config)
    info = read(out / "inspection.json")
    require(info["lessonHash"] == digest(LESSON), "lesson changed")
    require(
        all(info[k] == config[k] for k in ("scene", "node", "slide")), "wrong lesson"
    )
    require(info["layoutHash"] == digest(CAFE / "scene.json"), "layout changed")
    verify_images(out, info["scale"])
    verify_room(out)
    verify_scene(out, info, config)

    def url(name):
        return (
            "data:image/webp;base64,"
            + base64.b64encode((out / (name + ".webp")).read_bytes()).decode()
        )

    data = {
        "objects": info["objects"],
        "dialogue": slide["dialogue"],
        "photos": [url("greeting"), url("coffee")],
    }
    html = Path(__file__).with_name("review.html").read_text(encoding="utf8")
    for key in LAYERS:
        html = html.replace("@" + key + "@", url(key))
    html = html.replace(
        "@data@", json.dumps(data, allow_nan=False).replace("<", r"\u003c")
    )
    (out / "index.html").write_text(html, encoding="utf8")
    print(
        "OK: 3 registered layers, 2 close-ups, lesson, anchors, Buddy library and room"
    )


if __name__ == "__main__":
    review(Path(sys.argv[1]).resolve())
