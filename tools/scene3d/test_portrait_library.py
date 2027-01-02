"""Verify selectors after reopening the four portable libraries."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from buddy_poses import PER_THEME, build_buddy
from closeup import role
from ensemble import setup
from people import build_person, catalog
from portrait_library import markers, pose_library, settings
from shapes import Model


def check_cast(test, scene, theme, config, bodies):
    for pose in config["expressions"]:
        scene.frame_set(pose["frame"])
        for key, b in bodies.items():
            group = scene.objects[key].instance_collection
            test.assertEqual(group["theme"], theme)
            test.assertEqual(group["outfit"], b.look["outfit"])
            rig = group.objects["Rig." + key]
            test.assertEqual(len(rig.pose.bones), 19)
            test.assertAlmostEqual(rig.scale.x, b.height, places=5)
            test.assertAlmostEqual(rig.pose.bones["Shin.L"].head.z, b.knee, places=5)
            eyes = [o for o in group.objects if role(o) == "Eyes"]
            test.assertEqual(len(eyes), 2)
            test.assertTrue(
                all((o.scale.z < 0.06) == bool(pose["blink"]) for o in eyes)
            )
            mouth = next(o for o in group.objects if role(o) == "Round mouth")
            test.assertEqual(mouth.scale.x > 0, pose["id"] == "surprise")
            test.assertEqual(
                sum(
                    role(o) == "Finger" and "Curl" in o.data.shape_keys.key_blocks
                    for o in group.objects
                ),
                8,
            )
            test.assertTrue(all(o.parent_bone == "Head" for o in [*eyes, mouth]))


def check_buddy(test, scene, config):
    rig = scene.objects["BUDDY  |  Controls"]
    closet = scene.objects["BUDDY  |  Closet"]
    for i, theme in enumerate(config["wardrobe"].values()):
        for pose in config["expressions"]:
            scene.frame_set(i * PER_THEME + pose["frame"])
            test.assertEqual(rig["Mood"], pose["mood"])
            test.assertAlmostEqual(rig["Blink"], pose["blink"])
            for k, v in theme["buddy"].items():
                test.assertEqual(closet[k], v)
            test.assertTrue(
                all(
                    f.driver.is_valid
                    for data in bpy.data.shape_keys
                    if data.animation_data
                    for f in data.animation_data.drivers
                )
            )


def reopen():
    with TemporaryDirectory() as tmp:
        path = str(Path(tmp) / "library.blend")
        bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
        bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
    return bpy.context.scene


class LibraryTests(unittest.TestCase):
    def test_selectors(self):
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "config.json"
            for key, value in [
                ("id", "../x"),
                ("frame", 0),
                ("smile", 2),
                ("mood", -1),
            ]:
                config = settings()
                config["expressions"][0][key] = value
                f.write_text(json.dumps(config))
                with self.assertRaises(ValueError):
                    settings(f)

    def test_landmarks_all_outfits(self):
        original = catalog()
        for item in settings()["wardrobe"].values():
            for key, b in catalog(item["preset"]).items():
                ref = original[key]
                self.assertEqual(
                    (b.arm(1), b.r, b.waist, b.crotch, b.hair),
                    (ref.arm(1), ref.r, ref.waist, ref.crotch, ref.hair),
                )

    def test_young_and_senior(self):
        scene = setup()
        config = settings()
        markers(scene, config["expressions"])
        bodies = {k: b for k, b in catalog().items() if k in ("mi", "phuc")}
        for i, (key, b) in enumerate(bodies.items()):
            group = build_person(
                scene,
                b,
                performance=lambda g, r, b: pose_library(
                    g, r, b, config["expressions"]
                ),
            )
            group["theme"] = "signature"
            Model(scene.collection).instance(group, key, (i, 0, 0))
        check_cast(self, reopen(), "signature", config, bodies)

    def test_native_buddy(self):
        config = settings()
        build_buddy(config)
        check_buddy(self, reopen(), config)


if __name__ == "__main__":
    import sys

    folder = Path(sys.argv[1]).resolve()
    test = unittest.TestCase()
    cfg = settings()
    for key, item in cfg["wardrobe"].items():
        bpy.ops.wm.open_mainfile(
            filepath=str(folder / (key + ".blend")), use_scripts=False
        )
        check_cast(test, bpy.context.scene, key, cfg, catalog(item["preset"]))
        print("Verified", key, flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(folder / "buddy.blend"), use_scripts=False)
    check_buddy(test, bpy.context.scene, cfg)
    print("Verified Buddy")
