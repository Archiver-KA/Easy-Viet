"""Independent close-up renders for the local review, separate from atlas layers."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image


def closeups(folder):
    bpy.ops.wm.open_mainfile(filepath=str(folder / "cafe.blend"), use_scripts=False)
    scene = bpy.context.scene
    cam = scene.camera
    direction = cam.matrix_world.to_3x3() @ Vector((0, 0, 1))
    scene.render.resolution_x = 960
    scene.render.resolution_y = 600
    scene.cycles.samples = 12
    scene.render.film_transparent = False
    for name, a, b, z, width in [
        ("greeting", "co_lan", "alex", 1.195, 2.58),
        ("coffee", "prop_caphe_suada", "prop_phin_filter", 0.552, 0.63),
    ]:
        point = (scene.objects[a].location + scene.objects[b].location) * 0.5
        point.z = z
        cam.location = point + direction * 10
        cam.data.ortho_scale = width
        path = folder / (name + ".png")
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        with Image.open(path) as im:
            im.save(path.with_suffix(".webp"), quality=90, method=6)


if __name__ == "__main__":
    closeups(Path(sys.argv[1]).resolve())
