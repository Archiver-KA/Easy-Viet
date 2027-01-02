"""Pack the three Blender passes, WebP variants and a compact animation strip."""

import argparse
import json
from pathlib import Path

import numpy as np
from classroom import plan
from contract import BAND, LAYERS, require
from PIL import Image
from render import check

SIZE = tuple(2 * x for x in BAND)
VIEW = (312, 0, 1416, 1024)
COLS = 6


def load(path, size=SIZE):
    with Image.open(path) as file:
        require(file.mode == "RGBA" and file.size == size, str(path))
        return file.copy()


def rgba(data):
    return Image.fromarray(np.rint(np.clip(data, 0, 255)).astype(np.uint8))


def contacts(folder):
    """Recover contact shadows from the difference between two floor passes.

    For source-over in sRGB, recover the minimum opacity capable of darkening
    every channel. Solve for shadow tint at that opacity. Keep the distant
    indirect lighting on the static pass, moving only local contact regions.
    """
    dark = np.asarray(load(folder / "static.png"), dtype=np.float32)[:, :, :3]
    clean = np.asarray(load(folder / "floor.png"), dtype=np.float32)
    w, h = SIZE
    y, x = np.ogrid[:h, :w]

    def zone(cx, cy, rx, ry):
        d = ((x / w - cx) / rx) ** 2 + ((y / h - cy) / ry) ** 2
        return np.clip((1 - d) * 3, 0, 1).astype(np.float32)

    # Floor footprints of the two desks, teacher and low cabinet in this shot.
    active = np.maximum.reduce(
        [
            zone(0.384, 0.686, 0.099, 0.109),
            zone(0.486, 0.61, 0.107, 0.105),
            zone(0.623, 0.65, 0.066, 0.088),
        ]
    )
    front = zone(0.538, 0.792, 0.123, 0.103)
    weight = np.maximum(active, front)[:, :, None]
    require(np.all(clean[:, :, 3][weight[:, :, 0] > 0] == 255), "floor border")
    delta = np.maximum(clean[:, :, :3] - dark, 0)
    # Reject small Monte Carlo differences away from contact.
    weight *= np.clip((delta.max(axis=2, keepdims=True) - 2) / 6, 0, 1)
    base = dark + weight * delta
    alpha = ((base - dark) / np.maximum(1, base)).max(axis=2, keepdims=True)
    color = base + (dark - base) / np.maximum(alpha, 1e-6)
    result = {"static": rgba(base).convert("RGBA")}
    for name, mask in (("active", active >= front), ("front", front > active)):
        a = np.where(mask[:, :, None], alpha, 0)
        result[name] = rgba(
            np.concatenate((np.where(a > 0, color, 0), a * 255), axis=2)
        )
    return result


def compose(layers):
    image = layers["static"].copy()
    for k in LAYERS[1:]:
        image.alpha_composite(layers[k])
    return image


def quality(original, actual):
    diff = np.subtract(
        np.asarray(original.convert("RGB")),
        np.asarray(actual.convert("RGB")),
        dtype=np.float32,
    )
    return {
        "mae": round(float(abs(diff).mean()), 3),
        "rmse": round(float(np.sqrt((diff**2).mean())), 3),
    }


def pack(folder):
    cfg = plan()
    out = folder / "web"
    out.mkdir(exist_ok=True)
    shadows = contacts(folder)
    layers = {"static": shadows["static"]}
    for k in LAYERS[1:]:
        layers[k] = Image.alpha_composite(shadows[k], load(folder / (k + ".png")))
    atlas = Image.new("RGBA", (SIZE[0], SIZE[1] * 3))
    for i, k in enumerate(LAYERS):
        check(k, layers[k])
        atlas.paste(layers[k], (0, i * SIZE[1]))
    atlas.save(folder / "atlas.png")
    master = compose(layers).crop(VIEW)
    master.save(folder / "classroom.png")
    reference = load(folder / "reference.png").crop(VIEW)
    reference.save(out / "original.png")
    info = {
        "view": VIEW,
        "band": SIZE,
        "fps": cfg["fps"],
        "frames": cfg["frames"],
        "stride": cfg["stride"],
        "poster": cfg["poster"],
        "travel": cfg["travelPx"],
        "masterError": quality(reference, master),
        "profiles": [],
    }
    for scale, q in [(1, 86), (0.75, 84), (0.5, 80)]:
        width, height = [round(v * scale) for v in master.size]
        profile = out / str(width)
        profile.mkdir(exist_ok=True)
        result = Image.new("RGBA", (width, height))
        records = {}
        for k in LAYERS:
            img = layers[k].crop(VIEW).resize(result.size, Image.Resampling.LANCZOS)
            box = img.getchannel("A").getbbox()
            piece = img.crop(box)
            file = profile / (k + ".webp")
            piece.save(file, quality=q, method=6)
            with Image.open(file) as decoded:
                result.alpha_composite(decoded.convert("RGBA"), box[:2])
            records[k] = {"box": box, "bytes": file.stat().st_size}
        target = reference.resize(result.size, Image.Resampling.LANCZOS)
        info["profiles"].append(
            {
                "width": width,
                "height": height,
                "quality": q,
                "layers": records,
                "bytes": sum(item["bytes"] for item in records.values()),
                "error": quality(target, result),
            }
        )
    size = tuple(int(a * 0.75) for a in SIZE)
    shadow = shadows["active"].resize(size, Image.Resampling.LANCZOS)
    frames = []
    for f in range(1, cfg["frames"] + 1, cfg["stride"]):
        img = load(folder / "frames" / f"{f:02d}.png", size)
        check("active", img)
        frames.append(
            Image.alpha_composite(shadow, img).crop(
                tuple(round(v * 0.75) for v in VIEW)
            )
        )
    boxes = [im.getchannel("A").getbbox() for im in frames]
    x, y, r, b = [(min if i < 2 else max)(p[i] for p in boxes) for i in range(4)]
    # Add a transparent gutter to prevent sampling the neighbouring frame.
    x -= 3
    y -= 3
    w, h = r - x + 3, b - y + 3
    strip = Image.new("RGBA", (w * COLS, h * ((len(frames) + COLS - 1) // COLS)))
    for i, img in enumerate(frames):
        strip.paste(img.crop((x, y, x + w, y + h)), (i % COLS * w, i // COLS * h))
    strip.save(out / "motion.webp", quality=84, method=6)
    info["motion"] = {
        "box": [x, y, x + w, y + h],
        "width": frames[0].width,
        "height": frames[0].height,
        "cols": COLS,
        "rows": strip.height // h,
        "bytes": (out / "motion.webp").stat().st_size,
        "decodedRGBA": strip.width * strip.height * 4,
    }
    (out / "review.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf8")
    print(info)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    pack(parser.parse_args().folder.resolve())
