"""Check the standard study fixture after export in a fresh Python process."""

import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from contract import (
    BAND,
    HEIGHT,
    LAYERS,
    PAD_X,
    PAD_Y,
    STUDIO,
    WIDTH,
    digest,
    load,
    read,
    require,
)
from mathutils import Vector
from PIL import Image
from render import check


def verify(out):
    profile, _, props, shot = load(STUDIO / "study.json")
    info = read(out / "inspection.json")
    require(
        info["source"] == profile["source"] and info["shot"] == shot["id"],
        "wrong fixture",
    )
    for name in ["studio.json", "props.json", "study.json"]:
        require(info["inputs"][name] == digest(STUDIO / name), name)
    expected = {"atlas.png", "study.png"} | {
        f"{layer}.{extension}" for layer in LAYERS for extension in ("png", "webp")
    }
    require(set(info["images"]) == expected, "image set")
    require(
        info["band"] == list(BAND)
        and info["viewport"] == [WIDTH, HEIGHT]
        and info["offset"] == [PAD_X, PAD_Y]
        and info["layers"] == list(LAYERS),
        "atlas geometry",
    )
    for filename, data in info["images"].items():
        require(
            Path(filename).name == filename
            and digest(out / filename) == data["sha256"],
            filename,
        )
    k = info["scale"]
    w, h = [d * k for d in BAND]
    atlas = Image.open(out / "atlas.png")
    require(atlas.mode == "RGBA" and atlas.size == (w, 3 * h), "atlas")
    preview = Image.new("RGBA", (w, h))
    for i, key in enumerate(LAYERS):
        img = Image.open(out / (key + ".png"))
        require(img.mode == "RGBA" and img.size == (w, h), key)
        check(key, img)
        require(img.tobytes() == atlas.crop((0, i * h, w, (i + 1) * h)).tobytes(), key)
        webp = Image.open(out / (key + ".webp")).convert("RGBA")
        require(
            webp.size == img.size
            and webp.getchannel("A").tobytes() == img.getchannel("A").tobytes(),
            key + " WebP alpha",
        )
        preview.alpha_composite(img)
    crop = preview.crop(
        (PAD_X * k, PAD_Y * k, (WIDTH + PAD_X) * k, (HEIGHT + PAD_Y) * k)
    )
    require(crop.tobytes() == Image.open(out / "study.png").tobytes(), "registration")

    bpy.ops.wm.open_mainfile(filepath=str(out / "study.blend"), use_scripts=False)
    scene = bpy.context.scene
    scene.frame_set(profile["buddy"]["frame"])
    require(scene.camera.data.type == "ORTHO", "camera")
    require(len(info["objects"]) == len(shot["instances"]), "instance count")
    for item, source in zip(info["objects"], shot["instances"]):
        require(
            all(item[key] == value for key, value in source.items()),
            "instance identity",
        )
        instance = scene.objects[item["id"]]
        require(
            instance in list(bpy.data.collections[item["layer"]].objects), item["id"]
        )
        if item["asset"] == "buddy":
            rig = bpy.data.objects[profile["buddy"]["rig"]]
            require(
                rig.parent == instance and rig.pose.bones["Head"].matrix[2][2] > 0.3,
                "rig pose",
            )
            points = {
                n: rig.matrix_world @ rig.pose.bones[n].head
                for n in profile["buddy"]["anchors"]
            }
            require(
                (points["Root"] - Vector(item["at"])).length < 0.01, "floor contact"
            )
        else:
            require(
                instance.instance_collection.name == "V6." + item["asset"], item["id"]
            )
            rule = props[item["asset"]]
            require(all(abs(v - rule["scale"]) < 1e-6 for v in instance.scale), "scale")
            points = {
                n: instance.matrix_world @ Vector(v)
                for n, v in rule.get("anchors", {}).items()
            }
        for name, point in points.items():
            u, v, _ = world_to_camera_view(scene, scene.camera, point)
            x, y = item["anchors"][name]["xy"]
            require(
                abs((x + PAD_X) * k - u * w) < 0.01
                and abs((y + PAD_Y) * k - (1 - v) * h) < 0.01,
                name,
            )
    print("OK: images, registration, sources, collections, pose and projection")


if __name__ == "__main__":
    verify(Path(sys.argv[1]).resolve())
