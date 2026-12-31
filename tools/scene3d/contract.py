"""Offline authoring contract. No dependency on the application runtime."""

import hashlib
import json
import math
import re
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / "assets/source"
STUDIO = SOURCE / "studio-v1"
BUDDY = SOURCE / "characters/buddy-v7/out"
LAYERS = ("static", "active", "front")
WIDTH, HEIGHT = 800, 450
PAD_X, PAD_Y = 32, 31
BAND = (WIDTH + 2 * PAD_X, HEIGHT + 2 * PAD_Y)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def read(path):
    return json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique)


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def vector(x):
    return isinstance(x, list) and len(x) == 3 and all(map(number, x))


def validate_people(people):
    require(len({p["id"] for p in people}) == len(people), "duplicate person")
    for p in people:
        require(0 < p["age"] < 121 and p["heightCm"] > 0, p["id"])
        for view in ("front", "threeQuarter"):
            m = p[view]
            require(
                m["top"] < m["eyes"] < m["chin"] < m["sole"] and m["eyeSpacing"] > 0,
                p["id"],
            )
        m = p["front"]
        require(
            m["chin"] <= m["shoulders"] < m["hips"] < m["knee"] < m["sole"], p["id"]
        )
        require(m["eyeSpacing"] < m["cheekWidth"] and m["shoulderWidth"] > 0, p["id"])


def validate(profile, catalog, props, shot):
    require(
        profile["version"] == "studio-v1" and catalog["cell"] == 0.3,
        "wrong version or grid",
    )
    require(catalog["camera"]["projection"] == "ORTHO", "orthographic camera required")
    cam = profile["camera"]
    require(
        vector(cam["targetM"]) and number(cam["widthM"]) and cam["widthM"] > 0, "camera"
    )
    for key, prop in props.items():
        require(key in catalog["assets"] and key != "buddy", key)
        require(number(prop["scale"]) and prop["scale"] > 0, "scale: " + key)
        require(
            all(a in prop.get("anchors", {}) for a in prop.get("actions", {}).values()),
            key,
        )
        low, high = catalog["assets"][key]["bounds"]
        for name, xyz in prop.get("anchors", {}).items():
            require(vector(xyz), name)
            if name != "approach":
                require(all(a <= b <= c for a, b, c in zip(low, xyz, high)), name)
    actor = profile["buddy"]
    require(number(actor["scale"]) and actor["scale"] > 0, "actor scale")
    ids, layers = set(), set()
    for obj in shot["instances"]:
        key, uid = obj["asset"], obj["id"]
        require(re.fullmatch("[a-z][a-z0-9_]*", uid) and uid not in ids, uid)
        ids.add(uid)
        require(set(obj) <= {"id", "asset", "at", "yaw", "layer", "focus"}, uid)
        require(vector(obj["at"]) and obj.get("yaw", 0) in (0, 90, 180, 270), uid)
        layers.add(obj.get("layer", "static"))
        require(key in props or key == "buddy", key)
        anchors = actor["anchors"] if key == "buddy" else props[key].get("anchors", {})
        require("focus" not in obj or obj["focus"] in anchors, uid)
    require(layers == set(LAYERS), "expected static, active and front")
    require(sum(o["asset"] == "buddy" for o in shot["instances"]) == 1, "one Buddy rig")


def load(shot_path):
    profile = read(STUDIO / "studio.json")
    for filename in ("Buddy7.blend", "V6.json"):
        require(
            digest(BUDDY / filename) == profile["source"][filename],
            "source changed: " + filename,
        )
    catalog = read(BUDDY / "V6.json")
    props, shot = read(STUDIO / "props.json"), read(shot_path)
    validate_people(read(STUDIO / "people.json"))
    validate(profile, catalog, props, shot)
    return profile, catalog, props, shot
