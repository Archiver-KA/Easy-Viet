"""Render through the same camera and retain indirect light across passes."""

import argparse
from pathlib import Path

import bpy
from classroom import plan
from contract import LAYERS, require


def visible(scene, layer):
    for key in LAYERS:
        for obj in scene.collection.children[key].objects:
            obj.visible_camera = layer in (key, "reference")
    scene.render.film_transparent = layer not in ("static", "reference")


def still(scene, path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def render(folder, passes):
    cfg = plan()
    bpy.ops.wm.open_mainfile(
        filepath=str(folder / "classroom.blend"), use_scripts=False
    )
    scene = bpy.context.scene
    require(scene.camera.data.type == "ORTHO", "projection")
    scene.frame_set(cfg["poster"])
    scene.cycles.samples = 10
    for key in passes:
        if key in ("motion", "floor"):
            continue
        visible(scene, key)
        still(scene, folder / (key + ".png"))
    if "floor" in passes:
        visible(scene, "static")
        for key in ("active", "front"):
            scene.collection.children[key].hide_render = True
        scene.render.use_border = True
        scene.render.use_crop_to_border = False
        scene.render.border_min_x = 0.26
        scene.render.border_max_x = 0.75
        scene.render.border_min_y = 0.075
        scene.render.border_max_y = 0.56
        still(scene, folder / "floor.png")
        scene.render.use_border = False
        for key in ("active", "front"):
            scene.collection.children[key].hide_render = False
    if "motion" in passes:
        visible(scene, "active")
        scene.render.resolution_percentage = 75
        scene.cycles.samples = 5
        for f in range(1, cfg["frames"] + 1, cfg["stride"]):
            scene.frame_set(f)
            still(scene, folder / "frames" / f"{f:02d}.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("passes", nargs="*")
    args = parser.parse_args()
    render(
        args.folder.resolve(), args.passes or [*LAYERS, "reference", "floor", "motion"]
    )
