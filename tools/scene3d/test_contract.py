import unittest
from unittest.mock import patch

from contract import BAND, STUDIO, load, read, unique, validate, validate_people
from reference import measurements


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.config = load(STUDIO / "study.json")
        self.studio, self.catalog, self.props, self.shot = self.config
        self.items = self.shot["instances"]

    def test_source_dimensions_and_remapping(self):
        self.assertEqual(16 * BAND[0], 9 * 3 * BAND[1])
        self.assertEqual(len(self.catalog["assets"]), 49)
        self.assertEqual(set(self.props), {o["asset"] for o in self.items} - {"buddy"})
        chair = self.props["chair"]
        native = self.catalog["assets"]["chair"]
        height = (chair["anchors"]["seat"][2] - native["bounds"][0][2]) * chair["scale"]
        self.assertAlmostEqual(height, 0.45, delta=0.003)
        self.assertAlmostEqual(
            self.catalog["assets"]["mug"]["size"][2] * self.props["mug"]["scale"],
            0.10,
            delta=0.001,
        )

    def test_source_drift(self):
        with (
            patch("contract.digest", return_value="unreviewed"),
            self.assertRaisesRegex(ValueError, "source changed"),
        ):
            load(STUDIO / "study.json")

    def test_duplicate_keys_or_ids(self):
        with self.assertRaises(ValueError):
            unique([("a", 0), ("a", 1)])
        self.items.append(self.items[0].copy())
        with self.assertRaises(ValueError):
            validate(*self.config)

    def test_bad_instances(self):
        item = self.items[0]
        for key, value in [
            ("asset", "missing"),
            ("id", "../bad"),
            ("yaw", 15),
            ("layer", "fourth"),
            ("at", [1, 0, float("inf")]),
            ("focus", "missing"),
            ("scale", 2),
        ]:
            with (
                self.subTest(key=key),
                patch.dict(item, {key: value}),
                self.assertRaises(ValueError),
            ):
                validate(*self.config)

    def test_bad_transform_or_anchor(self):
        chair = self.props["chair"]
        for change in [
            {"scale": 0},
            {"scale": True},
            {"anchors": {}},
            {"anchors": {"seat": [12, 0, 0.5]}},
        ]:
            with (
                self.subTest(change=change),
                patch.dict(chair, change),
                self.assertRaises(ValueError),
            ):
                validate(*self.config)

    def test_camera_grid_and_missing_layer(self):
        for record, key, value in [
            (self.catalog, "cell", 0.4),
            (self.studio["camera"], "widthM", 0),
            (self.catalog["camera"], "projection", "PERSP"),
        ]:
            with patch.dict(record, {key: value}), self.assertRaises(ValueError):
                validate(*self.config)
        self.items[:] = [o for o in self.items if o.get("layer") != "front"]
        with self.assertRaises(ValueError):
            validate(*self.config)

    def test_age_reference(self):
        people = read(STUDIO / "people.json")
        self.assertEqual(len(people), 11)
        self.assertEqual({p["age"] for p in people}, {3, 9, 16, 26, 48, 70})
        vy = measurements(people[0])
        self.assertAlmostEqual(vy["heads_per_body"], 6.88, delta=0.01)
        self.assertGreater(vy["eyes_z_cm"], vy["shoulders_z_cm"])
        people[0]["front"]["eyes"] = 0
        with self.assertRaises(ValueError):
            validate_people(people)


if __name__ == "__main__":
    unittest.main()
