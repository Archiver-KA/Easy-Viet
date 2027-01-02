"""Reload the editable shots and measure their evaluated geometry in metres."""

import sys
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
import numpy as np

from closeup import role
from contract import read
from interactions import FRAMES, SOLO
from people import catalog
from rig import SIDES
from seated import PLAN, all_actions, fit, jobs, tracks
from seated_batch import batch

EXPORT = None


class PlanningTests(unittest.TestCase):
    def test_unsafe_input(self):
        for edit in (
            lambda p: p.update(version=True),
            lambda p: p["jobs"].append(p["jobs"][0]),
            lambda p: p["jobs"][0].update(id="../escape"),
            lambda p: p["jobs"][0].update(actor="none"),
            lambda p: p["jobs"][0].update(action="give"),
            lambda p: p["jobs"][0].update(station="missing"),
            lambda p: p["jobs"][0].update(at=[0.3, 0.04]),
            lambda p: p["jobs"][0].update(at=[0, 0.23]),
            lambda p: p["jobs"][0].update(at=[0, float("nan")]),
            lambda p: p["stations"]["junior"].update(table=[0.63, False, 0.4]),
            lambda p: p["stations"]["junior"].update(chair=[0.03, 0.26, 0.218]),
        ):
            data = read(PLAN)
            edit(data)
            with self.assertRaises(ValueError):
                jobs(data)

    def test_cast_and_tracks(self):
        queue = jobs(read(PLAN))
        cast = catalog()
        self.assertEqual(set(queue), set(cast))
        sweep = jobs(all_actions(read(PLAN)))
        self.assertEqual(
            {(j.actor, j.action) for j in sweep.values()},
            {(key, action) for key in cast for action in SOLO},
        )
        for item in sweep.values():
            b = cast[item.actor]
            seat = fit(item, b, 0.17 * b.height)
            self.assertEqual(len(tracks(item, b, seat)), FRAMES)
            self.assertGreaterEqual(seat.seat + 1e-6, item.chair[2])

    def test_same_actor_changes_station(self):
        b = catalog()["vy"]
        j = jobs(read(PLAN))["vy"]
        other = replace(
            j, chair=(0.49, 0.48, 0.38), table=(1.01, 0.57, 0.76), at=(0.09, 0.094)
        )
        other.check(b)
        a, c = (fit(job, b, 0.33) for job in (j, other))
        self.assertNotEqual(a.actor.x, c.actor.x)
        self.assertNotEqual(a.ankle, c.ankle)
        self.assertNotEqual(a.feet, c.feet)
        self.assertNotEqual(
            tracks(j, b, a)[0].hands[1].wrist, tracks(other, b, c)[0].hands[1].wrist
        )


def points(actor, obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    try:
        data = np.empty((len(mesh.vertices), 3), dtype=np.float32)
        mesh.vertices.foreach_get("co", data.ravel())
    finally:
        evaluated.to_mesh_clear()
    transform = np.array(actor.matrix_world @ evaluated.matrix_world)
    return data @ transform[:3, :3].T + transform[:3, 3]


class ShotTests(unittest.TestCase):
    def test_export(self):
        with TemporaryDirectory() as temp:
            folder = EXPORT or Path(temp) / "batch"
            if not EXPORT:
                batch(read(PLAN), folder, preview=False)
            queue = jobs(read(folder / "batch.json"))
            report = read(folder / "fits.json")
            self.assertEqual(set(report), set(queue))
            for key, job in queue.items():
                with self.subTest(shot=key):
                    bpy.ops.wm.open_mainfile(
                        filepath=str(folder / (key + ".blend")), use_scripts=False
                    )
                    self.check_shot(job, report[key])

    def check_shot(self, j, r):
        sc = bpy.context.scene
        self.assertEqual((sc.frame_start, sc.frame_end, sc.render.fps), (1, FRAMES, 24))
        a = sc.objects[j.actor]
        b = catalog()[j.actor]
        objs = a.instance_collection.objects
        rig = objs["Rig." + j.actor]
        seat = fit(j, b, r["seat"] - r["footrest"])
        top = j.table[2]
        for name, z in (
            ("Table", top),
            ("Chair", j.chair[2]),
            ("Booster", seat.seat),
            ("Footrest", seat.feet),
        ):
            if (
                name == "Booster"
                and r["booster"] <= 1e-5
                or name == "Footrest"
                and seat.feet <= 1e-5
            ):
                continue
            obj = sc.objects[name]
            self.assertAlmostEqual(obj.location.z + obj.dimensions.z * 0.5, z, places=5)
        sc.frame_set(1)
        for obj in objs:
            if role(obj) == "Sole":
                self.assertAlmostEqual(
                    points(a, obj)[:, 2].min(), seat.feet, delta=0.001
                )
            if role(obj) == "Trousers":
                pts = points(a, obj)
                self.assertAlmostEqual(
                    pts[pts[:, 1] > a.location.y - 0.065 * b.height, 2].min(),
                    seat.seat,
                    delta=0.001,
                )
                self.assertTrue((pts[pts[:, 1] < 0, 2] < top - 0.03).all())
        arms = [
            o
            for o in objs
            if role(o)
            in {
                "Flexible sleeve",
                "Flexible arm",
                "Wrist rib",
                "Wrist",
                "Hand",
                "Finger",
                "Thumb",
            }
        ]
        previous = {}
        for frame, p in enumerate(tracks(j, b, seat), 1):
            sc.frame_set(frame)
            for side, suffix in SIDES.items():
                bones = rig.pose.bones
                wrist = bones["Hand" + suffix].head
                actual = a.matrix_world @ rig.matrix_world @ wrist
                reference = SOLO[j.action](b, frame)
                expected = seat.workspace + reference.hands[side].wrist * b.height
                if j.action == "tea":
                    expected += sc.objects["Cup"].matrix_world.translation - (
                        seat.workspace + reference.props["Cup"][0] * b.height
                    )
                    if 32 <= frame <= 47:
                        z = bones["Forearm" + suffix].head.z
                        self.assertLess(z, wrist.z)
                        self.assertLessEqual(z, previous.get(side, 1) + 0.0001)
                        previous[side] = z
                if (j.action, side) in (("read", -1), ("sticks", 1)):
                    expected.z += 0.021 * b.height
                self.assertLess((actual - expected).length, 0.0001, (frame, side))
            for name, (position, _) in p.props.items():
                self.assertLess(
                    (
                        sc.objects[name].matrix_world.translation
                        - seat.workspace
                        - position * b.height
                    ).length,
                    0.0001,
                    (frame, name),
                )
            if frame in (1, 48):
                name = {
                    "tea": "Cup",
                    "read": "Cover",
                    "type": "Keyboard",
                    "sticks": "Porcelain",
                }[j.action]
                pivot = sc.objects[name].matrix_world.translation
                self.assertAlmostEqual(pivot.y, -j.at[1], places=5)
                if j.action != "read" or frame == 1:
                    self.assertAlmostEqual(pivot.x, j.at[0], places=5)
            if frame in (1, 8, 12, 19, 24, 32, 39, 43, 47, 48):
                for obj in arms:
                    pts = points(a, obj)
                    self.assertTrue(
                        (pts[pts[:, 1] <= 0, 2] >= top - 0.001).all(),
                        (frame, obj.name, pts[pts[:, 1] <= 0, 2].min(initial=1) - top),
                    )


if __name__ == "__main__":
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        EXPORT = Path(sys.argv.pop(1)).resolve()
    unittest.main()
