"""Build a relocatable Blender asset library and metric inventory."""

import argparse
import json
from math import pi, radians
from pathlib import Path

import bpy
from contract import BUDDY, STUDIO, load, require
from ensemble import camera, setup
from mathutils import Matrix, Vector
from PIL import Image
from room_parts import PARTS
from shapes import Model


def write_json(path, data):
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf8",
    )


def bounds(points):
    axes = list(zip(*points))
    return [[round(op(axis), 6) for axis in axes] for op in (min, max)]


def make(scene):
    _, _, props, _ = load(STUDIO / "study.json")
    native = [k for k, (_, _, fn, _) in PARTS.items() if fn is None]
    with bpy.data.libraries.load(str(BUDDY / "Buddy7.blend")) as (_, dst):
        dst.collections = ["V6." + k for k in native]
    groups = {}
    for key, (_, _, fn, _) in PARTS.items():
        scale = 1
        if fn:
            group = bpy.data.collections.new("EV.Room." + key)
            fn(Model(group))
        else:
            group = bpy.data.collections["V6." + key]
            group.name = "EV.Room." + key
            scale = props[key]["scale"]
        # Only transform the appended objects, never the source Buddy file.
        scene.collection.children.link(group)
        groups[key] = group
        for obj in group.objects:
            require(obj.parent is None, key)
            obj.location *= scale
            obj.scale *= scale
            if key == "window":
                obj.location -= Vector((-1.948, -0.17, 1.58))
                obj.matrix_basis = Matrix.Rotation(-pi / 2, 4, "Z") @ obj.matrix_basis
            if key == "clock":
                obj.location -= Vector((1.28, 1.547, 2.093))
    bpy.context.view_layer.update()
    manifest = {}
    for key, group in groups.items():
        name, mount, fn, top = PARTS[key]
        # Use all mesh vertices, including curve bevels. Align the lowest point to its support.
        dg = bpy.context.evaluated_depsgraph_get()
        points = []
        for obj in group.objects:
            if obj.type == "LIGHT":
                continue
            ev = obj.evaluated_get(dg)
            mesh = ev.to_mesh()
            points.extend(ev.matrix_world @ v.co for v in mesh.vertices)
            ev.to_mesh_clear()
        low, high = bounds(points)
        if mount in ("floor", "surface"):
            for obj in group.objects:
                obj.location.z -= low[2]
            high[2] = round(high[2] - low[2], 6)
            low[2] = 0
        if top:
            top = (*top[:2], high[2], *top[3:])
        source = (
            "Buddy V7"
            if not fn
            else (
                "Classroom"
                if key in {"window", "books", "globe", "clock", "pencils"}
                else "Studio"
            )
        )
        group.asset_mark()
        group.asset_data.description = name + " · " + source
        for tag in ("Easy Viet", mount, source):
            group.asset_data.tags.new(tag)
        group["key"] = key
        group["mount"] = mount
        if top:
            group["surface"] = top
        manifest[key] = {
            "name": name,
            "collection": group.name,
            "source": source,
            "mount": mount,
            "bounds": [low, high],
            "surface": top,
        }
        scene.collection.children.unlink(group)
    return groups, manifest


def view(scene, span, w, h, z=0, pitch=28, yaw=36):
    camera(scene, w, h, span, z, pitch)
    cam = scene.camera
    cam.rotation_euler.z = radians(yaw)
    cam.location = Vector((0, 0, z)) + cam.rotation_euler.to_matrix() @ Vector(
        (0, 0, 16)
    )
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.region_3d.view_perspective = "CAMERA"
            space.overlay.show_overlays = False
            space.shading.color_type = "MATERIAL"


def library(folder):
    scene = setup()
    scene.name = "Easy Viet • Nội thất"
    scene.timeline_markers.clear()
    groups, manifest = make(scene)
    folder.mkdir(parents=True, exist_ok=True)
    write_json(folder / "inventory.json", manifest)
    tile = 320
    cols, rows = 6, 4
    view(scene, cols, cols * tile, rows * tile)
    rot = scene.camera.rotation_euler.to_matrix()
    for i, (key, g) in enumerate(groups.items()):
        lo, hi = map(Vector, manifest[key]["bounds"])
        centre = (lo + hi) * 0.5
        dims = hi - lo
        extent = max(
            sum(abs(col[j]) * dims[j] for j in range(3)) for col in list(rot.col)[:2]
        )
        fac = 0.88 / extent
        pos = rot @ Vector((i % cols - 2.5, 1.5 - i // cols, 0)) - centre * fac
        Model(scene.collection).instance(g, "Preview." + key, pos, fac)
    scene.world.color = (0.59, 0.62, 0.66)
    scene.view_settings.exposure = -0.45
    scene.cycles.samples = 7
    scene.render.filepath = str(folder / "catalog.png")
    bpy.ops.render.render(write_still=True)
    with Image.open(scene.render.filepath) as grid:
        for i, (k, g) in enumerate(groups.items()):
            x, y = i % cols * tile, i // cols * tile
            card = grid.crop((x, y, x + tile, y + tile))
            box = card.getchannel("A").getbbox()
            require(
                box and min(box[0], box[1], tile - box[2], tile - box[3]) > 3,
                "thumbnail " + k,
            )
            with bpy.context.temp_override(id=g):
                path = folder / "preview.png"
                card.save(path)
                bpy.ops.ed.lib_id_load_custom_preview(filepath=str(path))
                path.unlink()
    scene.render.filepath = "//catalog.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "library.blend"), compress=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    library(parser.parse_args().folder.resolve())
