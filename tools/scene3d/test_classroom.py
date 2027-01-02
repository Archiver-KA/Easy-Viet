"""Check baked poses, layer registration, WebP decoding and animation cells."""

import json
import sys
import unittest
from pathlib import Path

import bpy
from articulation import sit_offset
from classroom import performance, plan
from classroom_export import SIZE, VIEW, compose, quality
from contract import LAYERS
from mathutils import Vector
from people import catalog
from PIL import Image
from render import check
from rig import SIDES

OUT = Path(__file__).resolve().parents[2] / "assets/reference/classroom-v1"


class ClassroomTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = plan()
        cls.web = OUT / "web"
        cls.info = json.loads((cls.web / "review.json").read_text())

    def test_shot_and_grips(self):
        bpy.ops.wm.open_mainfile(
            filepath=str(OUT / "classroom.blend"), use_scripts=False
        )
        s = bpy.context.scene
        self.assertEqual(
            (s.frame_start, s.frame_end, s.render.fps, s.frame_current),
            (1, 48, 24, self.cfg["poster"]),
        )
        self.assertEqual(list(s.collection.children.keys()), list(LAYERS))
        self.assertEqual(s.camera.data.type, "ORTHO")
        self.assertAlmostEqual(
            s.camera.data.ortho_scale, self.cfg["camera"]["span"], places=5
        )
        camera = s.camera.matrix_world.copy()
        cast = catalog()
        for f in range(1, 49):
            s.frame_set(f)
            self.assertEqual(camera, s.camera.matrix_world)
            for key, spec in self.cfg["actors"].items():
                b = cast[key]
                actor = s.collection.children["active"].objects[key]
                self.assertLess((actor.location - Vector(spec["at"])).length, 1e-6)
                rig = actor.instance_collection.objects["Rig." + key]
                bones = rig.pose.bones
                self.assertEqual(len(bones), 19)
                offset = Vector() if key == "vy" else sit_offset(b)
                pose = performance(b, f)
                for sign, side in SIDES.items():
                    wrist = bones["Hand" + side].head
                    self.assertLess(
                        (wrist - offset - pose.hands[sign].wrist).length,
                        1e-5,
                        (key, f, side),
                    )
                if key == "vy":
                    grip = bones["Hand.R"].head + pose.hands[-1].rot @ Vector(
                        (0, -0.018, -0.039)
                    )
                    world = actor.matrix_world @ rig.matrix_world @ grip
                    self.assertLess(
                        (s.objects["Pointer"].location - world).length, 1e-5
                    )
                else:
                    desk = s.objects["Desk." + key]
                    self.assertLess(
                        (
                            desk.location
                            - actor.matrix_world @ rig.matrix_world @ offset
                        ).length,
                        1e-5,
                    )
                    cover = next(c for c in desk.children if c.name.startswith("Cover"))
                    at, q = pose.props["Cover"]
                    self.assertLess((cover.location - at).length, 1e-5)
                    self.assertAlmostEqual(
                        abs(cover.rotation_quaternion.dot(q)), 1, places=5
                    )

    def test_atlas(self):
        w, h = SIZE
        self.assertEqual(self.info["band"], list(SIZE))
        self.assertEqual(self.info["view"], list(VIEW))
        layers = {}
        with Image.open(OUT / "atlas.png") as atlas:
            self.assertEqual((atlas.mode, atlas.size), ("RGBA", (w, 3 * h)))
            self.assertEqual(w * 16, 3 * h * 9)
            for i, k in enumerate(LAYERS):
                layers[k] = atlas.crop((0, i * h, w, (i + 1) * h))
                check(k, layers[k])
        combined = compose(layers).crop(VIEW)
        with Image.open(OUT / "classroom.png") as image:
            self.assertEqual(combined.tobytes(), image.tobytes())
        with Image.open(self.web / "original.png") as image:
            error = quality(image, combined)
            self.assertEqual(error, self.info["masterError"])
            self.assertLess(error["mae"], 1)

    def test_profiles(self):
        self.assertEqual(self.info["travel"], self.cfg["travelPx"])
        self.assertEqual([p["width"] for p in self.info["profiles"]], [1104, 828, 552])
        for p in self.info["profiles"]:
            w, h = p["width"], p["height"]
            canvas = Image.new("RGBA", (w, h))
            total = 0
            for k in LAYERS:
                file = self.web / str(w) / (k + ".webp")
                rec = p["layers"][k]
                self.assertEqual(file.stat().st_size, rec["bytes"])
                total += rec["bytes"]
                x, y, r, b = rec["box"]
                dx, dy = self.info["travel"][k]
                self.assertGreaterEqual(min(x, w - r), dx * w / 1104)
                self.assertGreaterEqual(min(y, h - b), dy * h / 1024)
                with Image.open(file) as piece:
                    self.assertEqual(piece.size, (r - x, b - y))
                    canvas.alpha_composite(piece.convert("RGBA"), (x, y))
            self.assertEqual(total, p["bytes"])
            with Image.open(self.web / "original.png") as image:
                target = image.resize(canvas.size, Image.Resampling.LANCZOS)
                self.assertEqual(quality(target, canvas), p["error"])
                self.assertLess(p["error"]["mae"], 3)

    def test_take(self):
        m = self.info["motion"]
        for field in ["fps", "poster", "frames", "stride"]:
            self.assertEqual(self.cfg[field], self.info[field])
        x, y, r, b = m["box"]
        w, h = r - x, b - y
        file = self.web / "motion.webp"
        self.assertEqual(file.stat().st_size, m["bytes"])
        with Image.open(file) as sheet:
            self.assertEqual(sheet.size, (w * m["cols"], h * m["rows"]))
            self.assertEqual(sheet.width * sheet.height * 4, m["decodedRGBA"])
            self.assertEqual(
                m["cols"] * m["rows"], self.cfg["frames"] // self.cfg["stride"]
            )
            for i in range(m["rows"] * m["cols"]):
                u, v = i % m["cols"] * w, i // m["cols"] * h
                alpha = sheet.crop((u, v, u + w, v + h)).getchannel("A")
                self.assertEqual(alpha.getextrema(), (0, 255))
                a, c, d, e = alpha.getbbox()
                self.assertGreaterEqual(min(a, c, w - d, h - e), 3)
                if i == 0:
                    first = alpha.tobytes()
                if i == 11:
                    self.assertNotEqual(first, alpha.tobytes())


if __name__ == "__main__":
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        OUT = Path(sys.argv.pop(1)).resolve()
    unittest.main()
