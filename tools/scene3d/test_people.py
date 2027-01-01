"""Check the saved Blender assets, metric landmarks and shared poses."""

import tempfile
import unittest
from math import cos, radians
from pathlib import Path

import bpy
from ensemble import assemble
from mathutils import Vector
from people import catalog


class CastTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cast = catalog()
        assemble(cls.cast)
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "cast.blend")
            bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
            bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
        cls.scene = bpy.context.scene

    def actors(self):
        for k, b in self.cast.items():
            group = self.scene.objects[k].instance_collection
            rig = group.objects["Rig." + k]
            eyes = [o for o in group.objects if o.name.startswith("Eyes")]
            yield b, group, rig, eyes

    def test_hierarchy(self):
        self.assertEqual(len(self.cast), 11)
        self.assertEqual(
            {b.person["age"] for b in self.cast.values()}, {3, 9, 16, 26, 48, 70}
        )
        expected = {"Root": None, "Spine": "Root", "Head": "Spine"}
        for side in [".L", ".R"]:
            expected.update(
                {
                    "Upper" + side: "Spine",
                    "Forearm" + side: "Upper" + side,
                    "Hand" + side: "Forearm" + side,
                    "Leg" + side: "Root",
                    "Foot" + side: "Leg" + side,
                }
            )
        for b, group, rig, eyes in self.actors():
            self.assertEqual(group["heightCm"], b.person["heightCm"])
            self.assertIsNotNone(group.asset_data)
            self.assertIn(
                rig.name, bpy.data.scenes["Edit • " + b.person["name"]].objects
            )
            self.assertEqual(
                {
                    bone.name: bone.parent.name if bone.parent else None
                    for bone in rig.data.bones
                },
                expected,
            )
            self.assertEqual(len(eyes), 2)
            for obj in group.objects:
                if obj == rig:
                    continue
                self.assertEqual(obj.parent, rig)
                self.assertIn(obj.parent_bone, expected)
                if obj.name.startswith(("Heel tab", "Shoe welt", "Sole", "Sneaker")):
                    self.assertTrue(obj.parent_bone.startswith("Foot."))

    def test_landmarks(self):
        self.scene.frame_set(1)
        for b, group, rig, eyes in self.actors():
            self.assertAlmostEqual(rig.scale.x, b.height, 5)
            left, right = [o.matrix_world.translation for o in eyes]
            self.assertAlmostEqual(left.z, b.height * (1 - b.r + b.eye_z * b.r), 5)
            gap = abs(right.x - left.x)
            self.assertAlmostEqual(gap, 2 * b.height * b.rx * b.eye_x, 5)
            f, q = b.person["front"], b.person["threeQuarter"]
            ratio = (
                q["eyeSpacing"]
                * (f["chin"] - f["top"])
                / (f["eyeSpacing"] * (q["chin"] - q["top"]))
            )
            self.assertAlmostEqual(cos(radians(b.yaw)), ratio)
            soles = [o for o in group.objects if o.name.startswith("Sole")]
            self.assertEqual(len(soles), 2)
            for sole in soles:
                self.assertAlmostEqual(
                    min((sole.matrix_world @ Vector(p)).z for p in sole.bound_box), 0, 5
                )

    def test_animation(self):
        for frame in [1, 14, 24, 50, 60, 72]:
            self.scene.frame_set(frame)
            for b, group, rig, eyes in self.actors():
                bones = rig.pose.bones
                for side in (".L", ".R"):
                    self.assertAlmostEqual(bones["Foot" + side].head.z, 0.068, 5)
                    self.assertLess(
                        (
                            bones["Upper" + side].tail - bones["Forearm" + side].head
                        ).length,
                        1e-5,
                    )
                    self.assertLess(
                        (
                            bones["Forearm" + side].tail - bones["Hand" + side].head
                        ).length,
                        1e-5,
                    )
                self.assertEqual(eyes[0].scale.z < 0.1, frame in (24, 50))
                if frame == 14:
                    self.assertGreater(bones["Hand.R"].head.z, b.shoulder)
                if frame == 50:
                    self.assertGreater(bones["Head"].rotation_quaternion.angle, 0.15)
                if frame == 72:
                    self.assertGreater(
                        bones["Hand.L"].head.x - bones["Hand.R"].head.x, 0.62
                    )
                if frame in (1, 60):
                    self.assertLess((bones["Hand.R"].head - b.arm(-1)[2]).length, 1e-5)

    def test_outfit(self):
        with self.assertRaises(ValueError):
            catalog("missing")
        for key, b in catalog("baker").items():
            original = self.cast[key]
            self.assertEqual(b.style, "bakery")
            self.assertEqual(
                (b.r, b.rx, b.eye_x, b.hair),
                (original.r, original.rx, original.eye_x, original.hair),
            )
            self.assertEqual(b.arm(1), original.arm(1))
