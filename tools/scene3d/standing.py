"""Publish the signature three-quarter Blender renders for offline Studio."""

import argparse
from pathlib import Path

from contract import STUDIO, read, require
from PIL import Image


def publish(folder, target):
    target.mkdir(parents=True, exist_ok=True)
    for actor in read(STUDIO / "people.json"):
        key = actor["id"]
        with Image.open(folder / f"{key}-angle.png") as img:
            require(img.mode == "RGBA" and img.size == (456, 760), key)
            img.save(target / f"{key}.webp", quality=95, method=6)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    publish(args.folder, args.target)
