"""Check a reopened take against the two planes of the actual wooden tray."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from closeup import role
from exchange import DIRECTIONS, END, GIVE, TAKE, build
from rig import SIDES


def gap(actor, obj, board, graph):
    """Signed clearance above or below the board, within its footprint."""
    mesh_obj = obj.evaluated_get(graph)
    mesh = mesh_obj.to_mesh()
    try:
        relative = (
            board.matrix_world.inverted() @ actor.matrix_world @ mesh_obj.matrix_world
        )
        x, y, z = board.dimensions / 2
        vertices = (relative @ v.co for v in mesh.vertices)
        heights = [p.z for p in vertices if abs(p.x) < x and abs(p.y) < y]
        if not heights:
            return None
        return (min(heights) if role(obj) == "Thumb" else -max(heights)) - z
    finally:
        mesh_obj.to_mesh_clear()


class ExchangeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "exchange.blend")
            bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
            bpy.ops.wm.open_mainfile(filepath=path, use_scripts=False)
        cls.scene = bpy.context.scene

    def test_take(self):
        scene = self.scene
        board = scene.objects["Bamboo"]
        self.assertEqual(board.parent, scene.objects["Tray"])
        self.assertEqual(scene.frame_end, END)
        self.assertEqual(scene.render.fps, 24)
        self.assertEqual(sum(role(o) == "Brioche" for o in board.parent.children), 2)
        self.assertLess(TAKE, GIVE)
        for key in DIRECTIONS:
            actor = scene.objects[key]
            group = actor.instance_collection
            self.assertEqual(len(group.objects["Rig." + key].pose.bones), 19)
            for side in SIDES.values():
                parts = [
                    o
                    for o in group.objects
                    if o.parent_bone.endswith(side)
                    and role(o) in ("Hand", "Thumb", "Finger")
                ]
                self.assertEqual(
                    sorted(o["digit"] for o in parts if role(o) == "Finger"),
                    list(range(4)),
                )
                self.assertEqual(len(parts), 6)
        for f in range(1, END + 1):
            scene.frame_set(f)
            graph = bpy.context.evaluated_depsgraph_get()
            for key in DIRECTIONS:
                holding = f <= GIVE if key == "vy" else f >= TAKE
                actor = scene.objects[key]
                for obj in actor.instance_collection.objects:
                    if role(obj) not in ("Hand", "Finger", "Thumb"):
                        continue
                    distance = gap(actor, obj, board, graph)
                    info = (f, key, obj.name, distance)
                    if holding:
                        self.assertIsNotNone(distance, info)
                        self.assertLess(abs(distance), 0.001, info)
                    elif distance is not None:
                        self.assertGreater(distance, -0.001, info)
                    if not holding and f in (1, END):
                        self.assertIsNone(distance, info)

    def test_blink_and_smile(self):
        for key, blink in [("minh", 9), ("vy", 15)]:
            group = self.scene.objects[key].instance_collection
            eyes = [
                o for o in group.objects if role(o) in ("Eyes", "Lid", "Spark", "Light")
            ]
            self.assertEqual(len(eyes), 8)
            mouth = next(o for o in group.objects if role(o) == "Smile")
            self.scene.frame_set(blink)
            self.assertTrue(all(o.scale.z < 0.06 for o in eyes))
            self.scene.frame_set(28)
            width = mouth.scale.x
            self.assertTrue(all(o.scale.z > 0.8 for o in eyes))
            self.scene.frame_set(END)
            self.assertGreater(mouth.scale.x, width * 1.2)
            if key == "vy":
                apron = next(o for o in group.objects if role(o) == "Apron")
                self.assertIsNone(apron.data.shape_keys)
