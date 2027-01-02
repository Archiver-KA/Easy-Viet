"""Validate placement rules, linked scenes after relocation, and registered exports."""

import shutil
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from contract import LAYERS, read
from mathutils import Vector
from PIL import Image
from render import check
from room_parts import PARTS
from room_scenes import PLAN, placements

OUT = Path(__file__).resolve().parents[2] / "assets/reference/rooms-v1"


class Rooms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inventory = read(OUT / "inventory.json")
        cls.specs = read(PLAN)

    def test_library(self):
        bpy.ops.wm.open_mainfile(filepath=str(OUT / "library.blend"), use_scripts=False)
        self.assertFalse(bpy.data.libraries)
        self.assertEqual(list(self.inventory), list(PARTS))
        self.assertEqual(len(self.inventory), 24)
        self.assertEqual(
            {o["asset"] for s in self.specs.values() for o in s["items"]},
            set(self.inventory),
        )
        for k, rec in self.inventory.items():
            g = bpy.data.collections[rec["collection"]]
            self.assertEqual((g["key"], g["mount"]), (k, rec["mount"]))
            self.assertTrue(g.asset_data and g.preview_ensure().image_size[0] > 0)
            self.assertTrue(all(b > a for a, b in zip(*rec["bounds"])))
            if rec["mount"] in ("floor", "surface"):
                self.assertEqual(rec["bounds"][0][2], 0)
            if rec["surface"]:
                self.assertEqual(rec["bounds"][1][2], rec["surface"][2])
                for actual, want in zip(g["surface"], rec["surface"]):
                    self.assertAlmostEqual(actual, want, places=5)

    def test_invalid_support(self):
        for key, change in [
            ("desk", {"id": "west"}),
            ("desk", {"asset": "unknown"}),
            ("vase", {"on": "seat"}),
            ("cup", {"on": "cup"}),
            ("order", {"at": [1, 0, 0]}),
            ("order", {"layer": "static"}),
            ("view", {"at": [0, 0, 3]}),
            ("reading", {"at": [0, 0, 0.1]}),
            ("tea", {"yaw": float("nan")}),
            ("stool", {"at": [2, 0, 0]}),
            ("base", {"yaw": 10}),
        ]:
            spec = deepcopy(self.specs["bookshop"])
            next(o for o in spec["items"] if o["id"] == key).update(change)
            with self.subTest(key=key, change=change), self.assertRaises(ValueError):
                placements(spec, self.inventory)

    def test_rotate_table(self):
        spec = deepcopy(self.specs["bookshop"])
        table = next(o for o in spec["items"] if o["id"] == "tea")
        table.update({"yaw": 90, "at": [0.1, 0.2, 0]})
        n = placements(spec, self.inventory)
        self.assertLess(
            (n["cup"]["world"].translation - Vector((0.16, 0.07, 0.672))).length, 1e-5
        )

    def test_relocate(self):
        with TemporaryDirectory() as tmp:
            for file in ("library", *self.specs):
                shutil.copy(OUT / (file + ".blend"), tmp)
            for k, spec in self.specs.items():
                bpy.ops.wm.open_mainfile(
                    filepath=str(Path(tmp) / (k + ".blend")), use_scripts=False
                )
                s = bpy.context.scene
                self.assertEqual(
                    [lib.filepath for lib in bpy.data.libraries], ["//library.blend"]
                )
                self.assertEqual(s.camera.data.type, "ORTHO")
                self.assertEqual(list(s.collection.children.keys()), list(LAYERS))
                active = s.collection.children["active"]
                if k == "buddy":
                    self.assertIn("BUDDY  |  Controls", active.all_objects)
                else:
                    self.assertIn(
                        "Rig.vy", active.objects["vy"].instance_collection.objects
                    )
                for uid, n in placements(spec, self.inventory).items():
                    ob = s.collection.children[n["layer"]].objects["Part." + uid]
                    group = ob.instance_collection
                    self.assertTrue(
                        group
                        and group.objects
                        and group.library
                        and not group.is_missing
                    )
                    self.assertEqual(group["key"], n["key"])
                    for a, b in zip(ob.matrix_world, n["world"]):
                        self.assertLess((a - b).length, 1e-5)
                    if n["parent"]:
                        self.assertEqual(ob.parent.name, "Part." + n["parent"])

    def test_layers(self):
        for name in self.specs:
            with Image.open(OUT / name / "atlas.png") as im:
                self.assertEqual((im.size, im.mode), ((1728, 3072), "RGBA"))
                merged = Image.new("RGBA", (1728, 1024))
                for i, k in enumerate(LAYERS):
                    layer = im.crop((0, i * 1024, 1728, (i + 1) * 1024))
                    check(k, layer)
                    with Image.open(OUT / name / (k + ".webp")) as piece:
                        self.assertEqual(piece.size, layer.size)
                        self.assertEqual(
                            piece.convert("RGBA").getchannel("A").tobytes(),
                            layer.getchannel("A").tobytes(),
                        )
                    merged.alpha_composite(layer)
            with Image.open(OUT / (name + ".png")) as result:
                self.assertEqual(
                    result.tobytes(), merged.crop((312, 0, 1416, 1024)).tobytes()
                )


if __name__ == "__main__":
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        OUT = Path(sys.argv.pop(1)).resolve()
    unittest.main()
