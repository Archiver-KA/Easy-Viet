"""Batch configuration, Blender reload, day/night registration, and three-layer contracts."""

import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from contract import LAYERS, digest, read
from PIL import Image, ImageChops, ImageStat
from render import check
from room_batch import PLAN, SOURCE, compile_batch, run
from room_scenes import placements
from room_styles import color

OUT = SOURCE.parent / "batch-v1"


class Configuration(unittest.TestCase):
    def test_matrix(self):
        cfg = read(PLAN)
        original = deepcopy(cfg)
        specs = compile_batch(cfg)
        self.assertEqual(cfg, original)
        self.assertEqual(len(specs), 6)
        for key in cfg["sets"]:
            a, b = specs[key + "-day"], specs[key + "-night"]
            for field in ("actor", "architecture", "colors", "items"):
                self.assertEqual(a[field], b[field])
            self.assertNotEqual(a["light"], b["light"])

    def test_other_cast_and_palette(self):
        cfg = read(PLAN)
        cfg["sets"]["attic"]["actor"]["id"] = "nhi"
        cfg["sets"]["attic"].update({"palette": "jade", "architecture": "tiles"})
        cfg["render"] = [{"set": "attic", "lights": ["night"]}]
        jobs = compile_batch(cfg)
        self.assertEqual(list(jobs), ["attic-night"])
        job = jobs["attic-night"]
        self.assertEqual(job["colors"], cfg["palettes"]["jade"])
        self.assertEqual(job["actor"]["id"], "nhi")
        self.assertEqual(job["architecture"], "tiles")

    def test_preflight(self):
        for path, value in [
            (("render", 2, "lights"), ["day", "day"]),
            (("render", 2, "set"), "../elsewhere"),
            (("render", 2, "lights"), ["dusk"]),
            (("sets", "pages", "palette"), "missing"),
            (("sets", "pages", "architecture"), "pavilion"),
            (("sets", "pages", "actor", "id"), "nonexistent"),
            (("sets", "lotus", "actor", "at"), [0, 4, 0]),
            (("sets", "lotus", "actor", "at"), [-0.582, 0.451, 0]),
            (("sets", "pages", "remove"), ["desk"]),
            (("sets", "pages", "add", 1, "at"), [3, 0, 0]),
            (("palettes", "jade", "trim"), "FF"),
            (("lights", "day", "power"), [70, -1, 2]),
            (("lights", "night", "lamp"), float("inf")),
        ]:
            cfg = read(PLAN)
            obj = cfg
            for part in path[:-1]:
                obj = obj[part]
            obj[path[-1]] = value
            with self.subTest(path=path), TemporaryDirectory() as tmp:
                dest = Path(tmp) / "output"
                with self.assertRaises(ValueError):
                    run(dest, cfg)
                self.assertFalse(dest.exists())


class Rendered(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = read(OUT / "batch.json")
        cls.specs = compile_batch(cls.cfg)

    def test_library_and_camera(self):
        for file in ("library.blend", "inventory.json"):
            self.assertEqual(digest(OUT / file), digest(SOURCE / file))
        inv = read(OUT / "inventory.json")
        cameras = []
        for uid, spec in self.specs.items():
            bpy.ops.wm.open_mainfile(
                filepath=str(OUT / (uid + ".blend")), use_scripts=False
            )
            s = bpy.context.scene
            self.assertEqual(s["shot"], uid)
            self.assertEqual(list(s.collection.children.keys()), list(LAYERS))
            self.assertEqual(
                [lib.filepath for lib in bpy.data.libraries], ["//library.blend"]
            )
            self.assertFalse(any(g.is_missing for g in bpy.data.collections))
            self.assertEqual(s.camera.data.type, "ORTHO")
            cameras.append((s.camera.matrix_world.copy(), s.camera.data.ortho_scale))
            for name, n in placements(spec, inv).items():
                ob = s.collection.children[n["layer"]].objects["Part." + name]
                for a, b in zip(ob.matrix_world, n["world"]):
                    self.assertLess((a - b).length, 1e-5)
            actor = spec["actor"]["id"]
            self.assertIn(actor, s.collection.children["active"].objects)
            self.assertEqual(s.frame_current, 28 if actor == "buddy" else 19)
            material = (
                s.objects["Part.base"]
                .instance_collection.objects["Plinth"]
                .active_material
            )
            for a, b in zip(material.diffuse_color, color(spec["colors"]["trim"])):
                self.assertAlmostEqual(a, b, places=5)
            for k, v in zip(("key", "fill", "rim"), spec["light"]["power"]):
                self.assertEqual(s.objects[k].data.energy, v)
            self.assertEqual("Amber" in s.objects, bool(spec["light"]["lamp"]))
            self.assertIn(
                {"pavilion": "Lotus leaf", "tiles": "Terracotta", "gable": "Gable"}[
                    spec["architecture"]
                ],
                s.objects,
            )
        self.assertTrue(all(c == cameras[0] for c in cameras))

    def test_layers(self):
        for uid, s in self.specs.items():
            shot = read(OUT / uid / "shot.json")
            self.assertEqual(shot["spec"], s)
            self.assertEqual(shot["id"], uid)
            with Image.open(OUT / uid / "atlas.png") as atlas:
                self.assertEqual((atlas.mode, atlas.size), ("RGBA", (1728, 3072)))
                merged = Image.new("RGBA", (1728, 1024))
                compressed = merged.copy()
                for i, k in enumerate(LAYERS):
                    layer = atlas.crop((0, i * 1024, 1728, (i + 1) * 1024))
                    check(k, layer)
                    merged.alpha_composite(layer)
                    file = OUT / uid / (k + ".webp")
                    self.assertEqual(shot["webp"][k], file.stat().st_size)
                    with Image.open(file) as im:
                        self.assertEqual(im.size, merged.size)
                        decoded = im.convert("RGBA")
                        self.assertEqual(
                            layer.getchannel("A").tobytes(),
                            decoded.getchannel("A").tobytes(),
                        )
                        compressed.alpha_composite(decoded)
                diff = ImageChops.difference(
                    merged.convert("RGB"), compressed.convert("RGB")
                )
                self.assertLess(max(ImageStat.Stat(diff).mean), 3)
                with Image.open(OUT / (uid + ".png")) as im:
                    self.assertEqual(
                        im.tobytes(), merged.crop((312, 0, 1416, 1024)).tobytes()
                    )

    def test_matching_pairs(self):
        for key in self.cfg["sets"]:
            a, b = key + "-day", key + "-night"
            if a not in self.specs or b not in self.specs:
                continue
            for layer in ["active", "front"]:
                with (
                    Image.open(OUT / a / (layer + ".webp")) as x,
                    Image.open(OUT / b / (layer + ".webp")) as y,
                ):
                    self.assertEqual(
                        x.getchannel("A").tobytes(), y.getchannel("A").tobytes()
                    )
            with (
                Image.open(OUT / (a + ".png")) as x,
                Image.open(OUT / (b + ".png")) as y,
            ):
                self.assertGreater(
                    ImageStat.Stat(x.convert("L")).mean[0],
                    ImageStat.Stat(y.convert("L")).mean[0] + 20,
                )


if __name__ == "__main__":
    if len(sys.argv) > 1 and Path(sys.argv[1]).is_dir():
        OUT = Path(sys.argv.pop(1)).resolve()
    unittest.main()
