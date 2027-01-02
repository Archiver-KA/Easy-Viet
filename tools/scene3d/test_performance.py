import json
import tempfile
import unittest
import wave
from pathlib import Path

import bpy
import numpy as np
from handoff import GRIP, STAGE
from mathutils import Vector
from performance import master, plan_for_shot
from speech import dialogue, envelope


class SpeechTests(unittest.TestCase):
    def test_wrong_source_or_mistimed_turn(self):
        for change in ["hash", "speaker", "syllable", "overlap", "release"]:
            plan = plan_for_shot()
            if change == "hash":
                plan["lessonHash"] = "old"
            elif change == "speaker":
                plan["turns"][0]["speaker"] = "co_lan"
            elif change == "syllable":
                plan["turns"][1]["syllables"][0][0] = "sai"
            elif change == "overlap":
                plan["turns"][1]["start"] = 11
            else:
                plan["transfer"]["release"] = plan["transfer"]["contact"]
            with self.subTest(change=change), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "bad.json"
                path.write_text(json.dumps(plan))
                with self.assertRaises(ValueError):
                    plan_for_shot(path)

    def test_rms_and_turn_boundaries(self):
        plan = plan_for_shot()
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for actor in plan["actors"]:
                with wave.open(str(folder / (actor + ".wav")), "wb") as w:
                    w.setparams((1, 2, 24000, 0, "NONE", ""))
                    w.writeframes(np.repeat([0, 2000, 0], 1000).astype("<i2").tobytes())
            levels = dialogue(plan, folder, folder / "mix.wav")
            with wave.open(str(folder / "mix.wav")) as w:
                self.assertEqual(w.getnframes(), 72000)
                result = np.frombuffer(w.readframes(72000), dtype="<i2").reshape(72, -1)
            self.assertEqual(np.flatnonzero(result.max(axis=1)).tolist(), [5, 36])
            for speaker, f in [("alex", 6), ("co_lan", 37)]:
                self.assertEqual(levels[speaker][f], (1, 1))
                self.assertEqual(levels[speaker][f + 1], (0, 0))
            with self.assertRaises(ValueError):
                envelope(folder / "mix.wav", 20, 24)


class PerformanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = plan_for_shot()
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            master(cls.plan, None, folder)
            with bpy.data.libraries.load(
                str(folder / "gestures.blend"), assets_only=True
            ) as (source, _):
                cls.actions = set(source.actions)
            bpy.ops.wm.open_mainfile(
                filepath=str(folder / "cafe-performance.blend"), use_scripts=False
            )
        cls.scene = bpy.context.scene

    def test_actions_and_no_embedded_draft(self):
        self.assertEqual(
            self.actions,
            {"Nod • alex", "Nod • co_lan", "Give.R", "Receive.L", "Wave.L", "Wave.R"},
        )
        self.assertEqual(len(bpy.data.sounds), 0)
        self.assertEqual(self.scene.frame_end, self.plan["end"])

    def test_one_continuous_glass_and_two_contacts(self):
        scene = self.scene
        cup = scene.objects["Shared glass"]
        self.assertEqual(
            [
                o.name
                for o in bpy.data.objects
                if o.instance_collection == cup.instance_collection
            ],
            ["Shared glass"],
        )
        t = self.plan["transfer"]
        previous = None
        for f in range(1, scene.frame_end + 1):
            scene.frame_set(f)
            glass = STAGE.inverted() @ cup.matrix_world.translation + Vector(
                (0, 0, 0.097)
            )
            self.assertLess(
                (
                    cup.matrix_world.to_3x3() @ Vector((0, 0, 1)) - Vector((0, 0, 1))
                ).length,
                1e-5,
            )
            if previous is not None:
                self.assertLess((glass - previous).length, 0.02)
                if t["contact"] < f <= t["release"]:
                    self.assertLess((glass - previous).length, 1e-5)
            previous = glass
            for actor, bone, holding in [
                ("alex", "Hand.L", f >= t["contact"]),
                ("co_lan", "Hand.R", f <= t["release"]),
            ]:
                ob = scene.objects[actor]
                rig = next(
                    o for o in ob.instance_collection.objects if o.type == "ARMATURE"
                )
                wrist = STAGE.inverted() @ (ob.matrix_world @ rig.pose.bones[bone].head)
                delta = (wrist - glass - GRIP[actor]).length
                if holding:
                    self.assertLess(delta, 0.0001, (actor, f))
                elif f in (1, scene.frame_end):
                    self.assertGreater(delta, 0.2)

    def test_speaker_isolation(self):
        for f, who in [
            (9, "alex"),
            (16, None),
            (20, "alex"),
            (41, "co_lan"),
            (56, "co_lan"),
            (110, None),
        ]:
            self.scene.frame_set(f)
            for actor in self.plan["actors"]:
                group = self.scene.objects[actor].instance_collection
                mouth = next(o for o in group.objects if o.name.startswith("Voice"))
                self.assertEqual(mouth.scale.z > 0.10, actor == who)
                if f == 20 and actor == who:
                    self.assertLess(mouth.scale.x, 0.6)
