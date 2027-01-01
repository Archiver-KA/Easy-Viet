"""Check the evaluated animation, including a save/reopen cycle."""

import tempfile
import unittest
from pathlib import Path

import bpy
from mathutils import Vector
from motion import prepare
from rig import END, FPS, GREETING


class MotionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        prepare()
        with tempfile.TemporaryDirectory() as temp:
            path = str(Path(temp) / "rig.blend")
            bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
            bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
        cls.scene = bpy.context.scene

    def test_staging(self):
        self.assertEqual(
            (self.scene.frame_start, self.scene.frame_end, self.scene.render.fps),
            (1, END, FPS),
        )
        self.assertEqual(self.scene.timeline_markers["Mời cà phê"].frame, GREETING + 1)
        for actor in ("co_lan", "alex"):
            group = self.scene.objects[actor].instance_collection
            (rig,) = [obj for obj in group.objects if obj.type == "ARMATURE"]
            self.assertIn(rig.name, bpy.data.scenes["Edit • " + actor].objects)
            self.assertEqual(len(rig.pose.bones), 13)
            for obj in group.objects:
                if obj != rig:
                    self.assertEqual(obj.parent, rig)
                    self.assertIn(obj.parent_bone, rig.pose.bones)
                    if obj.get("head_part"):
                        self.assertEqual(obj.parent_bone, "Head")

    def test_gesture_and_expression(self):
        for actor, hand, wave, blink, reply in [
            ("co_lan", "Hand.L", 44, 15, 15),
            ("alex", "Hand.R", 10, 30, 48),
        ]:
            group = self.scene.objects[actor].instance_collection
            (rig,) = [obj for obj in group.objects if obj.type == "ARMATURE"]
            eye = next(obj for obj in group.objects if obj.name.startswith("Eyes"))
            mouth = next(obj for obj in group.objects if obj.name.startswith("Voice"))
            self.scene.frame_set(1)
            rest = rig.pose.bones[hand].head.copy()
            self.assertLess(mouth.scale.z, 0.1)
            self.scene.frame_set(wave)
            self.assertGreater(rig.pose.bones[hand].head.z, rest.z + 0.25)
            self.assertGreater(mouth.scale.z, 0.9)
            self.assertGreater(eye.scale.z, 0.9)
            self.scene.frame_set(blink)
            self.assertLess(eye.scale.z, 0.1)
            self.scene.frame_set(reply)
            self.assertGreater(rig.pose.bones["Head"].rotation_quaternion.angle, 0.1)
            self.scene.frame_set(GREETING)
            self.assertLess((rig.pose.bones[hand].head - rest).length, 0.0001)

    def test_cup_follows_hand_and_stays_level(self):
        cup = bpy.data.objects["Serving"]
        self.assertEqual(cup.parent_bone, "Hand.R")
        self.assertFalse(
            any(o.name.startswith("Coaster") for o in cup.instance_collection.objects)
        )
        wrist = cup.parent.pose.bones["Hand.R"]
        positions = []
        for f in range(1, END + 1):
            self.scene.frame_set(f)
            world = self.scene.objects["co_lan"].matrix_world @ cup.matrix_world
            self.assertLess(
                (world.to_quaternion() @ Vector((0, 0, 1)) - Vector((0, 0, 1))).length,
                1e-5,
            )
            local = wrist.matrix.inverted() @ cup.matrix_world.translation
            if f == 1:
                offset = local
            self.assertLess((offset - local).length, 1e-5)
            positions.append(world.translation.copy())
        alex = self.scene.objects["alex"].location
        self.assertGreater(positions[97].z - positions[0].z, 0.15)
        self.assertLess(
            (positions[97] - alex).xy.length, (positions[0] - alex).xy.length - 0.06
        )
        self.assertLess((positions[-1] - positions[0]).length, 1e-5)
