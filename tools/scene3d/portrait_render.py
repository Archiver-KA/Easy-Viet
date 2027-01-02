"""Render registered strips of 3D thumbnails on a shared orthographic camera."""

import argparse
from math import radians
from pathlib import Path

import bpy
from ensemble import camera
from motion import still
from people import catalog
from portrait_library import settings


def strip(scene, bodies, out, pose, theme):
    portrait = pose is not None
    # Uniform physical height on the body strip, uniform head radius on portraits.
    width, height, span = (252, 252, 0.53) if portrait else (188, 400, 0.94705)
    count = len(bodies)
    for i, (key, b) in enumerate(bodies.items()):
        obj = scene.objects[key]
        obj.rotation_euler.z = 0 if portrait else radians(9)
        if portrait:
            scale = span / (3.36 * b.r * b.height)
            z = 1.0 - (1 - 0.947 * b.r) * b.height * scale
        else:
            scale = 1
            z = 0
        obj.scale = (scale,) * 3
        obj.location = ((i - (count - 1) / 2) * span, 0, z)
    camera(scene, width * count, height, count * span, 1 if portrait else 0.936)
    scene.frame_set(pose["frame"] if portrait else 13)
    name = (
        (("" if theme == "signature" else theme + "-") + pose["id"])
        if portrait
        else theme
    )
    pic = still(scene, out / (name + ".png"))
    for i, key in enumerate(bodies):
        tile = pic.crop((width * i, 0, width * (i + 1), height))
        box = tile.getchannel("A").getbbox()
        if not box or (
            not portrait
            and (min(box[:2]) < 2 or box[2] > width - 2 or box[3] > height - 2)
        ):
            raise ValueError(f"{name} {key} {box}")
        tile.save(out / f"{key}-{name}.webp", quality=91, method=5)


def render(out, theme):
    cfg = settings()
    bodies = catalog(cfg["wardrobe"][theme]["preset"])
    bpy.ops.wm.open_mainfile(filepath=str(out / (theme + ".blend")), use_scripts=False)
    scene = bpy.context.scene
    scene.cycles.samples = 5
    scene.cycles.max_bounces = 1
    # Even illumination at both ends of the strip.
    for name in ("key", "fill", "rim"):
        ob = scene.objects[name]
        ob.location.x *= 2
        ob.location.y *= 2
        ob.location.z = 1 + 2 * (ob.location.z - 1)
        ob.data.energy *= 4
        ob.data.size *= 2
    strip(scene, bodies, out, None, theme)
    for pose in cfg["expressions"]:
        strip(scene, bodies, out, pose, theme)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("themes", nargs="*")
    args = parser.parse_args()
    for theme in args.themes or settings()["wardrobe"]:
        render(args.out.resolve(), theme)
