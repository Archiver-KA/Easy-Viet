"""Check the evaluated study rigs, including the visible contact surfaces."""

import unittest
from math import hypot
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from articulation import CUP_RADIUS, END, SIT, STEPS, cup_center, gait, travel
from motion_library import set_cut
from people import catalog
from rig import SIDES
from studio_motion import build


class StudyTests(unittest.TestCase):
    def study(self, key, tea):
        scene = build(key, tea)
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "study.blend")
            bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
            bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
        scene = bpy.context.scene
        group = scene.objects[key].instance_collection
        rig = group.objects["Rig." + key]
        self.assertEqual(len(rig.pose.bones), 19)
        for side in SIDES.values():
            for parent, child in [
                ("Leg", "Shin"),
                ("Shin", "Foot"),
                ("Hand", "Thumb"),
                ("Hand", "Grip"),
            ]:
                self.assertEqual(
                    rig.pose.bones[child + side].parent.name, parent + side
                )
        for obj in group.objects:
            if obj.name.startswith(("Trousers", "Flexible")):
                self.assertEqual(obj.modifiers[0].object, rig)
                for v in obj.data.vertices:
                    self.assertAlmostEqual(sum(g.weight for g in v.groups), 1, places=5)
            if obj.name.startswith("Finger"):
                self.assertTrue(obj.parent_bone.startswith("Grip"))
        return scene, group, rig

    def test_walk(self):
        scene, group, rig = self.study("minh", False)
        b = catalog()["minh"]
        soles = [o for o in group.objects if o.name.startswith("Sole")]
        self.assertEqual(len(soles), 2)
        previous = {}
        for f in range(1, STEPS + 2):
            scene.frame_set(f)
            for o in soles:
                s = 1 if o.parent_bone.endswith(".L") else -1
                _, phase = gait(b, f, s)
                points = [o.matrix_world @ v.co for v in o.data.vertices]
                bottom = min(p.z for p in points)
                self.assertGreaterEqual(bottom, -1e-5)
                if phase <= 0.56:
                    self.assertAlmostEqual(bottom, 0, places=5)
                    self.assertLess(
                        (points[0] - previous.setdefault(s, points[0])).length, 1e-5
                    )
                else:
                    previous.pop(s, None)
        self.assertAlmostEqual(rig.pose.bones["Root"].head.y, -2 * travel(b), places=5)

    def test_seated_contact(self):
        scene, group, rig = self.study("vy", True)
        b = catalog()["vy"]
        palms = [o for o in group.objects if o.name.split(".")[0] == "Hand"]
        self.assertEqual(len(palms), 2)
        for f in (SIT, 72, 87, 99, END):
            scene.frame_set(f)
            cup = scene.objects["Drink"].location
            self.assertLess((cup - cup_center(b, f) * b.height).length, 1e-5)
            for side in SIDES.values():
                self.assertLess(abs(rig.pose.bones["Foot" + side].head.z - 0.068), 1e-5)
            for obj in palms:
                points = [obj.matrix_world @ v.co - cup for v in obj.data.vertices]
                gap = (
                    min(hypot(p.x, p.y) for p in points if abs(p.z) < 0.02 * b.height)
                    - CUP_RADIUS * b.height
                )
                self.assertLess(abs(gap), 0.005)
            if f in (SIT, END):
                table = scene.objects["Table"]
                self.assertAlmostEqual(
                    table.location.z + table.dimensions.z / 2,
                    cup.z - 0.04 * b.height,
                    5,
                )

    def test_cut_keeps_apron_and_props_in_sync(self):
        scene, group, _ = self.study("hanh", True)
        apron = next(o for o in group.objects if o.name.split(".")[0] == "Apron")
        keys = apron.data.shape_keys.key_blocks
        prop = scene.objects["Drink"]
        set_cut(prop)
        for f in (1, STEPS + 1, SIT - 1, SIT, END):
            scene.frame_set(f)
            self.assertEqual(prop.hide_viewport, f < SIT)
            self.assertEqual(prop.hide_render, f < SIT)
            self.assertAlmostEqual(keys["Lap"].value, int(f >= SIT))
            self.assertAlmostEqual(keys["Stride"].value, int(f < SIT))
