"""Offline review renders for the Easy Viet cast."""

from math import radians

import bpy
from contract import STUDIO, load
from mathutils import Vector
from people import build_person, catalog
from shapes import Model
from studio import studio


def setup():
    profile, catalogue, _, _ = load(STUDIO / "study.json")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    profile["camera"]["targetM"] = [0, 0, 0.98]
    studio(scene, profile, catalogue, 1, 8)
    scene.frame_end = 72
    scene.render.fps = 24
    scene.render.film_transparent = True
    scene.cycles.max_bounces = 2
    scene.cycles.denoising_prefilter = "FAST"
    scene.cycles.denoising_quality = "FAST"
    scene.render.use_persistent_data = True
    scene.view_settings.exposure = -0.26
    for name, at, energy, size in [
        ("key", (-2.1, -3, 3.4), 360, 3.1),
        ("fill", (2.4, -2, 2.4), 106, 3.25),
        ("rim", (1.3, 1.2, 3.2), 180, 2.6),
    ]:
        ob = scene.objects[name]
        ob.location = at
        ob.rotation_euler = (
            (Vector((0, 0, 1)) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        )
        ob.data.energy = energy
        ob.data.size = size
    for name, frame in [("Rest", 1), ("Wave", 14), ("Nod", 50), ("T", 72)]:
        scene.timeline_markers.new(name, frame=frame)
    return scene


def camera(scene, w, h, span, z, pitch=0):
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    cam = scene.camera
    cam.data.ortho_scale = span
    cam.rotation_euler = (radians(90 - pitch), 0, 0)
    cam.location = Vector((0, 0, z)) + cam.rotation_euler.to_matrix() @ Vector(
        (0, 0, 10)
    )


def add(scene, body, x=0):
    group = build_person(scene, body)
    return Model(scene.collection).instance(group, body.person["id"], (x, 0, 0))


def assemble(cast):
    scene = setup()
    scene.name = "Easy Viet • Cast"
    actors = {}
    for i, (key, b) in enumerate(cast.items()):
        ob = actors[key] = add(scene, b, (i - (len(cast) - 1) * 0.5) * 1.65)
        edit = bpy.data.scenes.new("Edit • " + b.person["name"])
        edit.collection.children.link(ob.instance_collection)
        edit.frame_end = 72
        edit.render.fps = 24
        edit.unit_settings.system = "METRIC"
    span = max(2.1, 1.65 * len(cast))
    camera(scene, round(330 * span), 666, span, 0.94)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.overlay.show_overlays = False
            area.spaces.active.shading.color_type = "MATERIAL"
    scene.frame_set(1)
    return scene, actors


def render(out, cast, scene, actors):
    from motion import still

    for ob in actors.values():
        ob.hide_render = True
        ob.location.x = 0
    for key, b in cast.items():
        ob = actors[key]
        ob.hide_render = False
        for view, yaw, w, h, span, frame in [
            ("front", 0, 456, 760, 1.16, 1),
            ("angle", b.yaw, 456, 760, 1.16, 1),
            ("pose", 0, 636, 636, 1.18, 72),
        ]:
            ob.rotation_euler.z = radians(yaw)
            camera(scene, w, h, span * b.height, 0.52 * b.height)
            scene.frame_set(frame)
            pic = still(scene, out / (key + "-" + view + ".png"))
            x, y, r, d = pic.getchannel("A").getbbox()
            if min(x, y, w - r, h - d) < 2:
                raise ValueError("cropped: " + key + " " + view)
        portrait(scene, ob, b, out / (key + "-face.png"))
        shoes(scene, ob, b, out / (key + "-shoes.png"))
        ob.hide_render = True


def shoes(scene, actor, b, path):
    from motion import still

    # Use the T pose so hands do not overlap the shoe detail on short figures.
    scene.frame_set(72)
    actor.rotation_euler.z = radians(31)
    camera(scene, 480, 480, 0.408 * b.height, 0.119 * b.height, 18)
    pic = still(scene, path)
    left, _, right, base = pic.getchannel("A").getbbox()
    if min(left, 480 - right, 480 - base) < 2:
        raise ValueError(f"Cropped detail {path.name}")


def portrait(scene, actor, b, path):
    from motion import still

    scene.frame_set(1)
    actor.rotation_euler.z = 0
    camera(scene, 512, 512, 3.33 * b.r * b.height, (1 - 0.96 * b.r) * b.height)
    scene.cycles.samples = 16
    still(scene, path)
    scene.cycles.samples = 8


def movie(out, cast):
    import subprocess
    from pathlib import Path
    from tempfile import TemporaryDirectory

    from motion import still
    from PIL import Image, ImageDraw

    scene = setup()
    scene.cycles.samples = 5
    scene.cycles.max_bounces = 1
    camera(scene, 864, 490, 3.56, 0.925, 4)
    base = Image.new("RGBA", (864, 490), "#FFF3E1")
    draw = ImageDraw.Draw(base)
    for x, key, angle in [(-1.16, "bin", 17), (-0.08, "vy", 0), (1.18, "phuc", -16)]:
        b = cast[key]
        actor = add(scene, b, x)
        actor.rotation_euler.z = radians(angle)
        cx = 432 + 864 * x / 3.56
        r = 55 * b.height
        draw.ellipse((cx - r, 461, cx + r, 479), fill="#EFDDC9")
    with TemporaryDirectory() as tmp:
        for frame in range(1, 61):
            scene.frame_set(frame)
            path = Path(tmp) / f"{frame:03}.png"
            shot = still(scene, path)
            Image.alpha_composite(base, shot).convert("RGB").save(path)
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-framerate",
                "24",
                "-start_number",
                "1",
                "-i",
                str(Path(tmp) / "%03d.png"),
                "-c:v",
                "libx264",
                "-crf",
                "17",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-an",
                str(out / "wave.mp4"),
            ],
            check=True,
        )


def save(out, cast):
    scene, actors = assemble(cast)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "cast.blend"), compress=True)
    render(out, cast, scene, actors)


def main():
    import argparse
    from pathlib import Path

    from cast_review import publish

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--motion", action="store_true")
    parser.add_argument("--outfit", help="Apply one preset to the selected people")
    parser.add_argument("--only", nargs="+", help="List of person IDs")
    args = parser.parse_args()
    out = args.out.resolve()
    cast = catalog(args.outfit)
    if args.only:
        if set(args.only) - cast.keys():
            parser.error("unknown person")
        cast = {k: cast[k] for k in args.only}
    if args.motion and not {"vy", "phuc", "bin"} <= cast.keys():
        parser.error("motion needs vy, phuc and bin")
    out.mkdir(exist_ok=True, parents=True)
    save(out, cast)
    if args.motion:
        movie(out, cast)
    publish(out, cast)


if __name__ == "__main__":
    main()
