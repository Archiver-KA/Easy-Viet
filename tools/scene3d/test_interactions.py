"""Retarget every solo motion and measure the exported studies without scripts."""

import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from closeup import role
from interaction_study import tracks
from interactions import FRAMES, PLAN, RADIUS, SHARED, SOLO, WIDTH, keystrokes, plans
from mathutils import Vector
from people import catalog
from rig import SIDES
from test_exchange import gap

OUT = PLAN.parents[2] / "reference/interactions-v1"


def vertices(actor, obj, reference):
    ob = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = ob.to_mesh()
    try:
        matrix = (
            reference.matrix_world.inverted() @ actor.matrix_world @ ob.matrix_world
        )
        return [matrix @ v.co for v in mesh.vertices]
    finally:
        ob.to_mesh_clear()


class MotionTests(unittest.TestCase):
    def test_reachable(self):
        for name, b in catalog().items():
            for action, track in SOLO.items():
                for f in range(1, FRAMES + 1):
                    for s, g in track(b, f).hands.items():
                        a, e, w = b.arm(s)
                        upper, lower = (e - a).length, (w - e).length
                        self.assertTrue(
                            abs(upper - lower) < (g.wrist - a).length < upper + lower,
                            (name, action, s, f),
                        )

    def test_bad_cast(self):
        with TemporaryDirectory() as folder:
            file = Path(folder) / "invalid.json"
            for edit in [
                {"actors": ["vy", "vy"]},
                {"actors": ["bad", "minh"]},
                {"still": 0},
                {"cues": [[1, "a"], [1, "b"]]},
            ]:
                data = json.loads(PLAN.read_text())
                data["takes"][-1].update(edit)
                file.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    plans(file)


class ExportTests(unittest.TestCase):
    def reopen(self, name):
        bpy.ops.wm.open_mainfile(
            filepath=str(OUT / (name + ".blend")), use_scripts=False
        )
        return bpy.context.scene

    def test_wrist_paths(self):
        cast = catalog()
        for kind, take in plans().items():
            scene = self.reopen(kind)
            self.assertEqual((scene.frame_end, scene.render.fps), (FRAMES, 24))
            bodies = [cast[k] for k in take["actors"]]
            actions = tracks(kind, bodies)
            for frame in range(1, FRAMES + 1):
                scene.frame_set(frame)
                for i, key in enumerate(take["actors"]):
                    pose = actions[i][frame - 1]
                    rig = scene.objects[key].instance_collection.objects["Rig." + key]
                    for side, suffix in SIDES.items():
                        actual = rig.pose.bones["Hand" + suffix].head
                        self.assertLess(
                            (actual - pose.hands[side].wrist).length,
                            1e-5,
                            (kind, frame, key),
                        )
                    for ob, (at, rotation) in pose.props.items():
                        self.assertLess((scene.objects[ob].location - at).length, 1e-5)
                        self.assertAlmostEqual(
                            abs(scene.objects[ob].rotation_quaternion.dot(rotation)),
                            1,
                            places=5,
                        )

    def test_tea(self):
        scene = self.reopen("tea")
        actor = scene.objects["lien"]
        for f in (1, 25, 48):
            scene.frame_set(f)
            for obj in actor.instance_collection.objects:
                if role(obj) in ("Finger", "Thumb", "Hand"):
                    xyz = vertices(actor, obj, scene.objects["Cup"])
                    clearance = min(p.xy.length for p in xyz) - RADIUS
                    self.assertLess(
                        abs(clearance) * scene.objects["Workspace"].scale.x,
                        0.0016,
                        (obj.name, clearance),
                    )

    def test_sticks(self):
        scene = self.reopen("sticks")
        for f in range(1, FRAMES + 1):
            scene.frame_set(f)
            for side, suffix in SIDES.items():
                tip = scene.objects["Stick" + suffix].location
                offset = tip - scene.objects["Bite"].location
                self.assertLess(abs(offset.x) + abs(offset.z), 1e-6)
                self.assertGreaterEqual(side * offset.y, 0.01399)
                if 11 <= f <= 41:
                    self.assertAlmostEqual(side * offset.y, 0.014, places=5)

    def test_cover(self):
        scene = self.reopen("read")
        actor = scene.objects["nhi"]
        finger = next(
            o
            for o in actor.instance_collection.objects
            if role(o) == "Finger" and o["digit"] == 0 and o.parent_bone == "Grip.L"
        )
        cover = scene.objects["Cover"]
        for f in range(1, FRAMES + 1):
            scene.frame_set(f)
            self.assertAlmostEqual(cover.location.x, 0)
            tip = Vector((-WIDTH + 0.008, 0.038, 0.002))
            distance = min((v - tip).length for v in vertices(actor, finger, cover))
            self.assertLess(distance, 0.010, (f, distance))
        self.assertAlmostEqual(cover.rotation_quaternion.w, 0, places=5)

    def test_keys(self):
        scene = self.reopen("type")
        actor = scene.objects["minh"]
        for side, suffix in SIDES.items():
            fingers = [
                o
                for o in actor.instance_collection.objects
                if role(o) == "Finger" and o.parent_bone == "Grip" + suffix
            ]
            self.assertEqual(len(fingers), 4)
            for i, f in keystrokes(side):
                scene.frame_set(f)
                key = scene.objects["Key" + suffix + str(i // 2)]
                for obj in fingers:
                    tip = min(vertices(actor, obj, key), key=lambda p: p.z)
                    if obj["digit"] == 0:
                        self.assertLess(max(abs(tip.x), abs(tip.y)), 0.0055)
                        self.assertLess(abs(tip.z), 0.0005)
                    else:
                        self.assertGreater(tip.z, 0.002, (obj.name, f, tip.z))

    def test_handoff(self):
        scene = self.reopen("give")
        board = scene.objects["Spine"]
        self.assertEqual(board.parent, scene.objects["Book"])
        for f in range(1, FRAMES + 1):
            scene.frame_set(f)
            graph = bpy.context.evaluated_depsgraph_get()
            for key, holding in (("lien", f <= SHARED[1]), ("nhi", f >= SHARED[0])):
                actor = scene.objects[key]
                for ob in actor.instance_collection.objects:
                    if role(ob) in ("Hand", "Finger", "Thumb"):
                        dist = gap(actor, ob, board, graph)
                        if holding:
                            self.assertIsNotNone(dist)
                            self.assertLess(abs(dist), 0.001, (key, f, ob.name, dist))
                        elif dist is not None:
                            self.assertGreater(dist, -0.001, (key, f, ob.name, dist))

    def test_library(self):
        self.reopen("props")
        index = json.loads((OUT / "sockets.json").read_text())
        self.assertEqual(index.keys(), plans().keys())
        for kind, entry in index.items():
            collection = bpy.data.collections[entry["collection"]]
            self.assertIsNotNone(collection.asset_data)
            self.assertFalse(any(o.type == "ARMATURE" for o in collection.objects))
            self.assertEqual(len(entry["sockets"]), 4 if kind == "give" else 2)
            for name, data in entry["sockets"].items():
                self.assertLess(
                    (collection.objects[name].location - Vector(data["metres"])).length,
                    1e-6,
                )


if __name__ == "__main__":
    OUT = Path(sys.argv.pop(1)).resolve()
    unittest.main()
