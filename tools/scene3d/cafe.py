"""Build and render the sidewalk café in a standalone Python process."""

import argparse
import json
import tempfile
from math import radians
from pathlib import Path

import bpy
from cast import build_person
from contract import (
    BAND,
    BUDDY,
    HEIGHT,
    LAYERS,
    PAD_X,
    PAD_Y,
    SOURCE,
    STUDIO,
    WIDTH,
    digest,
    load,
    number,
    read,
    require,
    vector,
)
from drinks import drink
from mathutils import Matrix, Vector
from render import render_layers
from shapes import Model
from storefront import shop
from studio import projection, studio

CAFE = SOURCE / "cafe-v1"
LESSON = SOURCE.parents[1] / "content/lessons/nodes/node_sg_l1_cafe_intro.json"


def brief(config):
    data = read(LESSON)
    node = data["node"]
    require(
        node["id"] == config["node"] and node["accessTier"] == "FREE", "wrong lesson"
    )
    (slide,) = [
        s
        for session in data["sessions"]
        for s in session["slides"]
        if s["id"] == config["slide"]
    ]
    require(
        slide["visual"]["sceneAssetId"] == config["scene"] == node["sceneAssetId"],
        "scene mismatch",
    )
    items = {i["id"]: i for i in config["items"]}
    require(len(items) == len(config["items"]), "duplicate instance")
    require(
        set(node["characterAssetIds"] + node["propAssetIds"]) <= items.keys(),
        "missing lesson asset",
    )
    require(
        all(line["speakerId"] in items for line in slide["dialogue"]), "unknown speaker"
    )
    ids = {
        "co_lan": "co_lan",
        "alex": "alex",
        "prop_table": "coffee",
        "prop_chair": "chair",
        "prop_caphe_suada": "prop_caphe_suada",
        "prop_phin_filter": "prop_phin_filter",
    }
    require(
        {key: item["asset"] for key, item in items.items()} == ids,
        "wrong collection mapping",
    )
    camera = config["camera"]
    require(
        number(camera["widthM"])
        and camera["widthM"] > 0
        and vector(camera["targetM"])
        and number(config["setYaw"]),
        "camera",
    )
    for obj in items.values():
        require(number(obj["yaw"]), "invalid rotation")
        person = obj["id"] in node["characterAssetIds"]
        require(obj["layer"] == ("active" if person else "front"), "invalid layer")
        require(
            ("on" in obj) == (obj["id"] in {"prop_caphe_suada", "prop_phin_filter"}),
            "missing support",
        )
        require(vector(obj["at"]) and vector(obj["pin"]), "invalid position")
        if "on" in obj:
            require(
                obj["on"] == "prop_table"
                and obj["layer"] == items["prop_table"]["layer"]
                and obj["id"] != "prop_table",
                "invalid support",
            )
    return slide


def build(config, scale, samples):
    profile, catalog, props, _ = load(STUDIO / "study.json")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.use_scripts_auto_execute = False
    scene = bpy.context.scene
    profile["camera"] = config["camera"]
    for light in profile["lights"]:
        light["watts"] *= 1.38
        light["size"] *= 1.18
    studio(scene, profile, catalog, scale, samples)
    scene.view_settings.exposure = 0.22
    layers = {k: bpy.data.collections.new(k) for k in LAYERS}
    for group in layers.values():
        scene.collection.children.link(group)
    yaw = radians(config["setYaw"])
    orientation = Matrix.Rotation(yaw, 3, "Z")
    with bpy.data.libraries.load(str(BUDDY / "Buddy7.blend")) as (src, dst):
        dst.collections = [
            "V6." + key
            for key in ["coffee", "chair", "succulent", "pot_B", "mug", "snake"]
        ]
        require(
            set(dst.collections) <= set(src.collections), "missing Buddy collection"
        )
    assets = {c.name[3:]: c for c in dst.collections}
    people = {p["id"]: p for p in read(STUDIO / "people.json")}
    for obj in config["items"]:
        key = obj["asset"]
        if key in assets:
            continue
        group = assets[key] = bpy.data.collections.new(key)
        if key in ("co_lan", "alex"):
            ref = people[obj["reference"]]
            require(obj["age"] == ref["age"], "age mismatch")
            build_person(group, key == "co_lan", ref["heightCm"] / 100)
        else:
            require(key in ("prop_caphe_suada", "prop_phin_filter"), key)
            drink(group, key == "prop_caphe_suada")
    store = bpy.data.collections.new("Saigon")
    shop(Model(store), assets, props)
    Model(layers["static"]).instance(store, "Street", (0, 0, 0), yaw=yaw)
    records = []
    table = next(i for i in config["items"] if i["id"] == "prop_table")
    for obj in config["items"]:
        key = obj["asset"]
        at = Vector(obj["at"])
        if "on" in obj:
            at = Matrix.Rotation(radians(table["yaw"]), 3, "Z") @ at + Vector(
                table["at"]
            )
            at.z += catalog["assets"]["coffee"]["size"][2] * props["coffee"]["scale"]
        ground = orientation @ at
        factor = assets[key].get("scale_for_height", 1)
        if key in props:
            factor = props[key]["scale"]
            at.z -= catalog["assets"][key]["bounds"][0][2] * factor
        instance = Model(layers[obj["layer"]]).instance(
            assets[key], obj["id"], orientation @ at, factor, yaw + radians(obj["yaw"])
        )
        bpy.context.view_layer.update()
        pin = ground + Matrix.Rotation(yaw + radians(obj["yaw"]), 3, "Z") @ Vector(
            obj["pin"]
        )
        records.append(
            {
                **obj,
                "at": list(ground),
                "xy": projection(scene, pin),
                "worldM": list(pin),
                "collection": instance.instance_collection.name,
                "scale": factor,
            }
        )
    return scene, layers, records


def inspection(scene, config, records, scale, out):
    info = {
        "format": "cafe-inspection-v1",
        "scene": config["scene"],
        "node": config["node"],
        "slide": config["slide"],
        "lessonHash": digest(LESSON),
        "layoutHash": digest(CAFE / "scene.json"),
        "scale": scale,
        "samples": scene.cycles.samples,
        "layers": LAYERS,
        "band": BAND,
        "offset": [PAD_X, PAD_Y],
        "viewport": [WIDTH, HEIGHT],
        "camera": {
            "world": list(map(list, scene.camera.matrix_world)),
            "widthM": scene.camera.data.ortho_scale,
            "projection": scene.camera.data.type,
        },
        "objects": records,
    }
    (out / "inspection.json").write_text(
        json.dumps(info, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf8",
    )


def run(output, scale, samples):
    require(bpy.app.version == (4, 4, 0), "requires bpy 4.4.0")
    require(not output.exists(), "use a new directory")
    config = read(CAFE / "scene.json")
    brief(config)
    scene, layers, records = build(config, scale, samples)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        out = Path(temp)
        bpy.ops.wm.save_as_mainfile(filepath=str(out / "cafe.blend"), compress=True)
        bpy.data.libraries.write(
            str(out / "coffee.blend"),
            {bpy.data.collections[k] for k in ("prop_caphe_suada", "prop_phin_filter")},
            fake_user=True,
            compress=True,
        )
        render_layers(
            scene,
            layers,
            records,
            out,
            scale,
            name="cafe",
            contacts={"co_lan": 0.333, "alex": 0.362, "coffee": 0.49, "chair": 0.446},
        )
        inspection(scene, config, records, scale, out)
        out.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--scale", type=int, choices=[1, 2], default=1)
    parser.add_argument("--samples", type=int, choices=[4, 16, 32], default=16)
    args = parser.parse_args()
    run(args.output.resolve(), args.scale, args.samples)
