"""Run with the pinned standalone Python interpreter, never inside a working .blend."""

import argparse
import json
import tempfile
from pathlib import Path

import bpy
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
    require,
)
from PIL import Image
from studio import build, contact


def check(layer, img):
    alpha = img.getchannel("A")
    if layer == "static":
        require(alpha.getextrema() == (255, 255), "background not opaque")
        return
    require(alpha.getextrema() == (0, 255), "incomplete alpha: " + layer)
    x, y, right, bottom = alpha.getbbox()
    w, h = img.size
    require(
        min(x / w, y / h, 1 - right / w, 1 - bottom / h) >= 0.08,
        "unsafe margin: " + layer,
    )


def render_layers(scene, layers, records, out, scale, *, name="study", contacts=None):
    w, h = (d * scale for d in BAND)
    atlas = Image.new("RGBA", (w, h * 3))
    preview = Image.new("RGBA", (w, h))
    if contacts is None:
        contacts = {"buddy": 0.38, "coffee": 0.49}
    for item in records:
        if item["layer"] != "static" and item["asset"] in contacts:
            contact(
                layers[item["layer"]],
                item["at"],
                contacts[item["asset"]],
            )
    for i, key in enumerate(LAYERS):
        for layer_id, group in layers.items():
            group.hide_render = layer_id != key
        scene.render.film_transparent = key != "static"
        path = out / (key + ".png")
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        with Image.open(path) as raw:
            img = raw.convert("RGBA")
        require(img.size == (w, h), "resolution mismatch")
        # Clear unused RGB pixels outside the silhouette.
        img.paste(
            (0, 0, 0, 0), mask=img.getchannel("A").point(lambda a: 255 if a == 0 else 0)
        )
        check(key, img)
        img.save(path)
        img.save(path.with_suffix(".webp"), quality=86, method=6)
        atlas.paste(img, (0, i * h))
        preview.alpha_composite(img)
    atlas.save(out / "atlas.png")
    preview.crop(
        (scale * PAD_X, scale * PAD_Y, w - scale * PAD_X, h - scale * PAD_Y)
    ).save(out / f"{name}.png")


def run(shot, output, scale, samples):
    require(bpy.app.version == (4, 4, 0), "requires bpy 4.4.0")
    require(not output.exists(), "use a new output directory")
    profile, catalog, props, layout = load(shot)
    scene, layers, records = build(profile, catalog, props, layout, scale, samples)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        out = Path(folder)
        bpy.ops.wm.save_as_mainfile(filepath=str(out / "study.blend"), compress=True)
        render_layers(scene, layers, records, out, scale)
        info = {
            "format": "studio-inspection-v1",
            "shot": layout["id"],
            "source": profile["source"],
            "inputs": {
                p.name: digest(p)
                for p in (STUDIO / "studio.json", STUDIO / "props.json", shot)
            },
            "blender": bpy.app.version_string,
            "samples": samples,
            "scale": scale,
            "viewport": [WIDTH, HEIGHT],
            "band": BAND,
            "offset": [PAD_X, PAD_Y],
            "layers": LAYERS,
            "camera": {
                "world": list(map(list, scene.camera.matrix_world)),
                "widthM": scene.camera.data.ortho_scale,
                "projection": scene.camera.data.type,
            },
            "objects": records,
            "images": {
                p.name: {"bytes": p.stat().st_size, "sha256": digest(p)}
                for p in sorted(out.iterdir())
                if p.suffix in {".png", ".webp"}
            },
        }
        (out / "inspection.json").write_text(
            json.dumps(info, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
            encoding="utf8",
        )
        out.rename(output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--shot", type=Path, default=STUDIO / "study.json")
    cli.add_argument("--scale", type=int, choices=[1, 2], default=1)
    cli.add_argument("--samples", type=int, choices=[4, 16, 32, 64], default=16)
    args = cli.parse_args()
    run(args.shot, args.output.resolve(), args.scale, args.samples)
