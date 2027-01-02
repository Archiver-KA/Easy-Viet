"""Test palm contact in world space after re-opening the static display."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from bakery import build


class BakeryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build(480, 4)
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "shop.blend")
            bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
            bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
        cls.scene = bpy.context.scene

    def test_serving_pose(self):
        self.assertEqual(self.scene.frame_end, 1)
        for key, prop, on_top in [
            ("minh", "Serving tray", False),
            ("vy", "Worktop", True),
        ]:
            surface = self.scene.objects[prop]
            actor = self.scene.objects[key]
            group = actor.instance_collection
            rig = group.objects["Rig." + key]
            self.assertIsNone(rig.animation_data)
            relative = surface.matrix_world.inverted() @ actor.matrix_world
            for side in (".R", ".L"):
                wrist = rig.pose.bones["Hand" + side]
                shoulder = rig.pose.bones["Upper" + side]
                self.assertLess(shoulder.tail.z, shoulder.head.z - 0.08)
                self.assertLess(
                    (wrist.head - rig.pose.bones["Forearm" + side].tail).length, 1e-5
                )
                (palm,) = [
                    o
                    for o in group.objects
                    if o.parent_bone == "Hand" + side and o.name.split(".")[0] == "Hand"
                ]
                contact = relative @ palm.matrix_world
                points = [contact @ v.co for v in palm.data.vertices]
                z = (min if on_top else max)(v.z for v in points)
                plane = surface.dimensions.z * (0.5 if on_top else -0.5)
                self.assertAlmostEqual(z, plane, delta=0.005)
                self.assertLess(abs(contact.translation.x), surface.dimensions.x / 2)
                self.assertLess(abs(contact.translation.y), surface.dimensions.y / 2)
