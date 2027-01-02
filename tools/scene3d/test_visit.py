"""Contact tolerances for the lakeside visit, in world metres."""

import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy

from closeup import role
from contract import read
from interactions import RADIUS
from test_interactions import vertices
from visit import STILL, VISIT, build, validate


class PlanTests(unittest.TestCase):
    def test_reject_invalid_take(self):
        for change in (
            lambda p: p.update(room="pages-day"),
            lambda p: p.update(fps=12),
            lambda p: p["turns"][-1]["beats"][-1].__setitem__(2, 115),
            lambda p: p.update(tableHeight=0.3),
            lambda p: p["seats"]["minh"].update(at=[0, 0, 0]),
            lambda p: p["seats"]["vy"].update(yaw=-61),
            lambda p: p["turns"][1].update(speaker="unknown"),
            lambda p: p["turns"][0].update(text="Sai."),
            lambda p: p["turns"][1]["beats"][0].__setitem__(1, 20),
        ):
            plan = read(VISIT)
            change(plan)
            with self.assertRaises(ValueError):
                validate(plan)


class VisitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = read(VISIT)
        directory = TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        path = Path(directory.name)
        build(path / "source", cls.plan)
        shutil.move(path / "source", path / "moved")
        bpy.ops.wm.open_mainfile(
            filepath=str(path / "moved/visit.blend"), use_scripts=False
        )
        cls.scene = bpy.context.scene

    def test_take(self):
        sc = self.scene
        self.assertEqual((sc.frame_start, sc.frame_end, sc.render.fps), (1, 144, 24))
        self.assertEqual(
            {lib.filepath for lib in bpy.data.libraries}, {"//library.blend"}
        )
        self.assertFalse(any(o.is_missing for o in bpy.data.objects))
        mouths = {
            key: next(
                o
                for o in sc.objects[key].instance_collection.objects
                if role(o) == "Speech"
            )
            for key in self.plan["seats"]
        }
        for f in range(1, 145):
            sc.frame_set(f)
            active = {
                turn["speaker"]
                for turn in self.plan["turns"]
                if any(a < f < b for _, a, b in turn["beats"])
            }
            self.assertEqual(
                {k for k, o in mouths.items() if o.scale.z > 1e-5}, active, f
            )

    def test_steps(self):
        actor = self.scene.objects["minh"]
        previous = {}
        for f in range(1, 62):
            self.scene.frame_set(f)
            planted = 0
            for o in actor.instance_collection.objects:
                if role(o) != "Sole":
                    continue
                matrix = actor.matrix_world @ o.matrix_world
                pts = [matrix @ v.co for v in o.data.vertices]
                low = min(p.z for p in pts)
                self.assertGreaterEqual(low, -1e-5, f)
                if low < 1e-5:
                    planted += 1
                    self.assertLess(
                        (previous.setdefault(o.name, pts[0]) - pts[0]).length, 1e-5, f
                    )
                else:
                    previous.pop(o.name, None)
            self.assertGreaterEqual(planted, 1 if f < 40 else 2, f)

    def test_furniture(self):
        sc = self.scene
        table = sc.objects["Part.tea"]
        top = next(
            o for o in table.instance_collection.objects if role(o) == "Tabletop"
        )
        points = [
            table.matrix_world @ top.matrix_world @ v.co for v in top.data.vertices
        ]
        radius = max(p.xy.length for p in points)
        height = max(p.z for p in points)
        bottom = min(p.z for p in points)
        self.assertAlmostEqual(height, self.plan["tableHeight"], 5)
        # Table origin is on the floor. Use its translation only, excluding scale.
        for key in self.plan["seats"]:
            actor = sc.objects[key]
            stool = sc.objects["Part." + key]
            cushion = next(
                o for o in stool.instance_collection.objects if role(o) == "Velvet"
            )
            seat = max(
                (stool.matrix_world @ cushion.matrix_world @ v.co).z
                for v in cushion.data.vertices
            )
            frames = range(1, 70) if key == "minh" else [1, *range(86, 145)]
            for f in frames:
                sc.frame_set(f)
                contact = {}
                for o in actor.instance_collection.objects:
                    part = role(o)
                    if part not in {
                        "Trousers",
                        "Hand",
                        "Thumb",
                        "Finger",
                        "Flexible sleeve",
                        "Wrist rib",
                    }:
                        continue
                    pts = [p * table.scale for p in vertices(actor, o, table)]
                    over = [p.z for p in pts if p.xy.length <= radius]
                    if part == "Trousers":
                        self.assertLess(max(over, default=0), bottom, (key, f))
                        if f >= 60 or key == "vy":
                            z = min(
                                p.z
                                for p in pts
                                if (p.xy - stool.location.xy).length < 0.16
                            )
                            self.assertLess(abs(z - seat), 0.004, key)
                    elif over:
                        gap = min(over) - height
                        self.assertGreaterEqual(gap, -0.001, (f, key, o.name, gap))
                        if part == "Finger" and abs(gap) < 0.002:
                            contact[o.parent_bone] = True
                if key == "minh" and f >= 68:
                    self.assertEqual(set(contact), {"Grip.L", "Grip.R"})

    def test_elbows_follow_cup_down(self):
        """A lowering cup must not drive either elbow up or out to the side."""
        sc = self.scene
        actor = sc.objects["vy"]
        rig = actor.instance_collection.objects["Rig.vy"]
        bones = rig.pose.bones
        first, previous = {}, {}
        for f in range(STILL, sc.frame_end + 1):
            sc.frame_set(f)
            for suffix in (".L", ".R"):
                # Actor-local metres, so X measures lateral flare at either elbow.
                elbow = rig.matrix_world @ bones["Forearm" + suffix].head
                wrist = rig.matrix_world @ bones["Hand" + suffix].head
                start = first.setdefault(suffix, elbow)
                step = elbow - previous.get(suffix, elbow)
                self.assertGreater(wrist.z - elbow.z, 0.06, (suffix, f))
                self.assertLess(abs(elbow.x - start.x), 0.01, (suffix, f))
                self.assertLessEqual(step.z, 1e-5, (suffix, f))
                self.assertLess(step.length * sc.render.fps, 0.36, (suffix, f))
                if f == sc.frame_end:
                    self.assertGreater(start.z - elbow.z, 0.07)
                    self.assertLess(step.length, 0.0001)
                previous[suffix] = elbow

    def test_drink(self):
        sc = self.scene
        actor = sc.objects["vy"]
        cup = sc.objects["Cup"]
        rest = sc.objects["Coaster"]
        for f in [1, *range(86, 145)]:
            sc.frame_set(f)
            lift = (
                cup.matrix_world.translation.z
                - rest.matrix_world.translation.z
                - 0.033 * actor.instance_collection.objects["Rig.vy"].scale.x
            )
            self.assertGreaterEqual(lift, -1e-5)
            if f in (1, 144):
                self.assertAlmostEqual(lift, 0, 5)
                self.assertLess(
                    (
                        cup.matrix_world.translation.xy
                        - rest.matrix_world.translation.xy
                    ).length,
                    1e-5,
                )
            if f == 111:
                self.assertGreater(lift, 0.16)
            for o in actor.instance_collection.objects:
                if role(o) in {"Finger", "Thumb", "Hand"}:
                    distance = min(p.xy.length for p in vertices(actor, o, cup))
                    self.assertLess(
                        abs(distance - RADIUS) * sc.objects["Service"].scale.x,
                        0.0016,
                        (o.name, f),
                    )


if __name__ == "__main__":
    unittest.main()
