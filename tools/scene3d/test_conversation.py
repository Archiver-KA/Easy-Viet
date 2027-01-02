"""Reopen the baked conversation without scripts and inspect actual geometry."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from closeup import role
from conversation import load_plan, make, validate
from exchange import DIRECTIONS, GIVE, TAKE
from mathutils import Vector
from rig import SIDES
from test_exchange import gap


class PlanTests(unittest.TestCase):
    def test_captions(self):
        from conversation_study import captions

        data = captions(load_plan())
        self.assertEqual(data.count("-->"), 3)
        self.assertIn("00:00:00,208 --> 00:00:01,625", data)
        self.assertIn("Vy · Vâng, của bạn đây.", data)

    def test_invalid_timing(self):
        for change in [
            lambda p: p["turns"][1]["beats"][0].__setitem__(1, 38),
            lambda p: p["turns"][0].update(speaker="unknown"),
            lambda p: p["turns"][1].update(speaker="minh"),
            lambda p: p["turns"][1].update(text="Khác."),
            lambda p: p["point"].update(target=p["point"]["wrist"]),
            lambda p: p["point"].update(window=[5, 10, 48, 62]),
            lambda p: p.update(transferStart=100),
            lambda p: p["actors"]["vy"].update(nod=[]),
        ]:
            p = load_plan()
            change(p)
            with self.assertRaises(ValueError):
                validate(p)


class ConversationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = load_plan()
        make(cls.plan)
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "conversation.blend")
            bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
            bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
        cls.scene = bpy.context.scene

    def test_turns_and_contact(self):
        scene = self.scene
        self.assertEqual(scene.frame_end, self.plan["end"])
        self.assertEqual(scene.render.fps, self.plan["fps"])
        board = scene.objects["Bamboo"]
        offset = self.plan["transferStart"] - 1
        prev = {}
        for f in range(1, scene.frame_end + 1):
            scene.frame_set(f)
            graph = bpy.context.evaluated_depsgraph_get()
            for key in DIRECTIONS:
                actor = scene.objects[key]
                group = actor.instance_collection
                speaking = any(
                    t["speaker"] == key and a < f < b
                    for t in self.plan["turns"]
                    for _, a, b in t["beats"]
                )
                mouth = next(o for o in group.objects if role(o) == "Speech")
                self.assertEqual(mouth.scale.z > 0, speaking, (key, f))
                rig = group.objects["Rig." + key]
                for suffix in SIDES.values():
                    hand = rig.pose.bones["Hand" + suffix]
                    pos = actor.matrix_world @ rig.matrix_world @ hand.head
                    if f > 1:
                        self.assertLess(
                            (pos - prev[key, suffix]).length, 0.065, (key, f)
                        )
                    prev[key, suffix] = pos
                holding = f <= GIVE + offset if key == "vy" else f >= TAKE + offset
                if holding:
                    for part in group.objects:
                        if role(part) in ("Hand", "Finger", "Thumb"):
                            dist = gap(actor, part, board, graph)
                            self.assertIsNotNone(dist, (f, part.name))
                            self.assertLess(abs(dist), 0.001, (f, part.name, dist))

    def test_index_aim_and_release(self):
        cue = self.plan["point"]
        actor = self.scene.objects[cue["actor"]]
        fingers = sorted(
            (
                o
                for o in actor.instance_collection.objects
                if role(o) == "Finger" and o.parent_bone == "Grip" + SIDES[cue["side"]]
            ),
            key=lambda o: o["digit"],
        )
        self.assertEqual(len(fingers), 4)
        for f in cue["window"]:
            self.scene.frame_set(f)
            extended = f in cue["window"][1:3]
            for obj in fingers[1:]:
                self.assertAlmostEqual(
                    obj.data.shape_keys.key_blocks["Fold"].value, float(extended)
                )
            if extended:
                index = fingers[0]
                self.assertEqual(index.data.shape_keys.key_blocks["Curl"].value, 0)
                base = index.data.shape_keys.key_blocks["Open"].data

                def center(ring, index=index):
                    v = sum((x.co for x in ring), Vector()) / len(ring)
                    return actor.matrix_world @ index.matrix_world @ v

                tip = center(base[-12:])
                ray = (tip - center(base[:12])).normalized()
                target = Vector(cue["target"]) - tip
                self.assertGreater(ray.dot(target), 0)
                self.assertLess(ray.cross(target).length, 0.015)


class AuditionTests(unittest.TestCase):
    def test_all_speakers(self):
        from conversation_cast import library
        from people import catalog

        plan = load_plan()
        scene = library(plan, "minh")
        people = catalog()
        self.assertEqual(len(people), 11)
        self.assertEqual(scene.frame_end, plan["end"])
        for f, speaking in [(8, True), (51, False), (116, True)]:
            scene.frame_set(f)
            for key, b in people.items():
                group = scene.objects[key].instance_collection
                rig = group.objects["Rig." + key]
                self.assertEqual(len(rig.pose.bones), 19)
                self.assertAlmostEqual(rig.scale.x, b.height, places=5)
                mouth = next(o for o in group.objects if role(o) == "Speech")
                self.assertEqual(mouth.scale.z > 0, speaking, (key, f))
