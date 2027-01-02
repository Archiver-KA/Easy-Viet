import unittest
from unittest.mock import patch

from cafe import CAFE, LESSON, brief
from contract import read


class CafeTests(unittest.TestCase):
    def setUp(self):
        self.shot = read(CAFE / "scene.json")
        self.items = {i["id"]: i for i in self.shot["items"]}

    def test_greeting(self):
        slide = brief(self.shot)
        self.assertEqual(slide["id"], "P001-S01")
        self.assertEqual(
            [line["speakerId"] for line in slide["dialogue"]], ["alex", "co_lan"]
        )

    def test_wrong_lesson(self):
        data = read(LESSON)
        data["node"]["accessTier"] = "PRO"
        with patch("cafe.read", return_value=data), self.assertRaises(ValueError):
            brief(self.shot)

    def test_missing_cast(self):
        self.shot["items"].pop(1)
        with self.assertRaises(ValueError):
            brief(self.shot)

    def test_duplicate(self):
        self.shot["items"].append(self.shot["items"][0])
        with self.assertRaises(ValueError):
            brief(self.shot)

    def test_invalid_components(self):
        for name, change in [
            ("alex", {"asset": "chair"}),
            ("co_lan", {"pin": [1, 2]}),
            ("prop_table", {"layer": "active"}),
            ("prop_chair", {"yaw": float("nan")}),
            ("prop_caphe_suada", {"on": "alex"}),
        ]:
            with (
                self.subTest(name=name),
                patch.dict(self.items[name], change),
                self.assertRaises(ValueError),
            ):
                brief(self.shot)
