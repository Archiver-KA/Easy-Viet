"""Assemble independent shots from one linked asset library."""

import argparse
import re
from math import radians
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from PIL import Image

from contract import BUDDY, LAYERS, STUDIO, load, number, read, require, vector
from ensemble import setup
from people import build_person, catalog
from render import render_layers
from room_library import view
from shapes import Model
from studio import actor

PLAN = STUDIO / "rooms.json"


def layouts():
    rooms = read(PLAN)
    require(rooms and all(re.fullmatch("[a-z][a-z0-9_]*", k) for k in rooms), "room ID")
    return rooms


def fits(rec, pos, rotation, width, depth, radius=None):
    # Only the contact footprint needs to fit for a planter, vase or globe.
    if radius is not None:
        return abs(pos.x) + radius <= width / 2 and abs(pos.y) + radius <= depth / 2
    lo, hi = rec["bounds"]
    for x in (lo[0], hi[0]):
        for y in (lo[1], hi[1]):
            v = pos + rotation @ Vector((x, y, 0))
            if abs(v.x) > width / 2 or abs(v.y) > depth / 2:
                return False
    return True


def placements(spec, inventory):
    """Resolve in author order. Support offsets and rotations are always local."""
    nodes = {}
    for obj in spec["items"]:
        key = obj["asset"]
        uid = obj["id"]
        at = obj.get("at", [0, 0, 0])
        yaw = obj.get("yaw", 0)
        require(
            set(obj) <= {"asset", "id", "at", "yaw", "layer", "on"}
            and key in inventory
            and re.fullmatch("[a-z][a-z0-9_]*", uid)
            and uid not in nodes,
            uid,
        )
        require(vector(at) and number(yaw), uid)
        rec = inventory[key]
        mount = rec["mount"]
        pos = Vector(at)
        rotation = Matrix.Rotation(radians(yaw), 4, "Z")
        parent = obj.get("on")
        if mount in ("surface", "wall"):
            require(
                parent in nodes and "layer" not in obj,
                "missing support or layer mismatch: " + uid,
            )
            support = inventory[nodes[parent]["key"]]
            lo, hi = rec["bounds"]
            if mount == "surface":
                require(
                    support["surface"] and support["mount"] != "base" and at[2] == 0,
                    uid,
                )
                x, y, z, w, d = support["surface"]
                radius = {"plant": 0.083, "flowers": 0.098, "globe": 0.139}.get(key)
                require(
                    fits(rec, pos, rotation, w, d, radius), "outside support: " + uid
                )
                pos += Vector((x, y, z))
            else:
                require(support["mount"] == "edge" and yaw == 0 and at[1] == 0, uid)
                for i in (0, 2):
                    require(
                        support["bounds"][0][i] <= pos[i] + lo[i]
                        and pos[i] + hi[i] <= support["bounds"][1][i],
                        uid,
                    )
            layer = nodes[parent]["layer"]
        else:
            require(parent is None, uid)
            if mount == "base":
                require(at == [0, 0, 0] and yaw == 0, "floor defines room origin")
            if mount == "floor":
                w, d = inventory["floor"]["surface"][-2:]
                require(
                    pos.z >= 0 and fits(rec, pos, rotation, w, d),
                    "outside floor: " + uid,
                )
            layer = obj.get("layer", "static")
            require(
                layer in ("static", "front")
                and (mount == "floor" or layer == "static"),
                uid,
            )
        local = Matrix.Translation(pos) @ rotation
        world = nodes[parent]["world"] @ local if parent else local
        nodes[uid] = {
            "key": key,
            "layer": layer,
            "parent": parent,
            "local": local,
            "world": world,
        }
    require(sum(o["key"] == "floor" for o in nodes.values()) == 1, "one floor")
    a = spec["actor"]
    require(
        vector(a["at"]) and number(a["yaw"]) and a["id"] in {"buddy", *catalog()},
        "actor",
    )
    return nodes


def character(scene, group, spec):
    key = spec["id"]
    if key == "buddy":
        profile = load(STUDIO / "study.json")[0]["buddy"]
        with bpy.data.libraries.load(str(BUDDY / "Buddy7.blend")) as (_, dst):
            dst.collections = list(profile["groups"])
        actor(group, profile, spec)
    else:
        g = build_person(scene, catalog()[key])
        Model(group).instance(g, key, spec["at"], yaw=radians(spec["yaw"]))
        edit = bpy.data.scenes.new("Edit • " + key)
        edit.collection.children.link(g)
        scene.frame_set(19)


def assemble(folder, spec, *, include_actor=True):
    inventory = read(folder / "inventory.json")
    nodes = placements(spec, inventory)
    scene = setup()
    scene.name = spec["title"]
    scene.timeline_markers.clear()
    groups = {k: bpy.data.collections.new(k) for k in LAYERS}
    for g in groups.values():
        scene.collection.children.link(g)
    with bpy.data.libraries.load(str(folder / "library.blend"), link=True) as (_, dst):
        dst.collections = sorted(
            {inventory[node["key"]]["collection"] for node in nodes.values()}
        )
    assets = {g["key"]: g for g in dst.collections}
    instances = {}
    for uid, n in nodes.items():
        inst = Model(groups[n["layer"]]).instance(
            assets[n["key"]], "Part." + uid, (0, 0, 0)
        )
        if n["parent"]:
            inst.parent = instances[n["parent"]]
        inst.matrix_basis = n["local"]
        instances[uid] = inst
    if include_actor:
        character(scene, groups["active"], spec["actor"])
    Model(groups["static"]).box(
        "Backdrop", (0, 0, -0.28), (150, 150, 0.10), spec["backdrop"], 0
    )
    view(scene, 10.65, 1728, 1024, 1.125, 29, 39)
    scene.world.color = (0.54, 0.59, 0.65)
    scene.view_settings.exposure = -0.64
    scene.cycles.samples = 10
    scene.cycles.max_bounces = 3
    scene.render.film_transparent = False
    for key, xyz, w in [
        ("key", (-1.15, -1.33, 4.4), 625),
        ("fill", (3, -3, 4.5), 440),
        ("rim", (1.05, 1.05, 3.95), 290),
    ]:
        lamp = scene.objects[key]
        lamp.location = xyz
        lamp.rotation_euler = (
            (Vector((0, 0, 0.85)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )
        lamp.data.energy = w
    return scene, groups


def save(folder, name, scene):
    scene.render.filepath = "//" + name + ".png"
    bpy.ops.wm.save_as_mainfile(
        filepath=str(folder / (name + ".blend")), compress=True, relative_remap=True
    )


def build(folder, name, spec):
    s, groups = assemble(folder, spec)
    save(folder, name, s)
    return s, groups


def render(folder, name, spec, draft):
    s, groups = build(folder, name, spec)
    export(folder, name, spec, draft, s, groups)


def export(folder, name, spec, draft, s, groups):
    if draft:
        s.render.resolution_percentage = 40
        s.cycles.samples = 3
        s.render.filepath = str(folder / (name + "-draft.png"))
        bpy.ops.render.render(write_still=True)
        return
    out = folder / name
    out.mkdir(exist_ok=True)
    records = [{"asset": "actor", "layer": "active", "at": spec["actor"]["at"]}]
    contacts = {"actor": 0.32}
    for o in spec["items"]:
        if o.get("layer") == "front":
            records.append(
                {"asset": o["asset"], "at": o.get("at", [0, 0, 0]), "layer": "front"}
            )
            contacts[o["asset"]] = {"table": 0.36, "counter": 0.59, "stool": 0.225}.get(
                o["asset"], 0.26
            )
    render_layers(s, groups, records, out, 2, name=name, contacts=contacts)

    with Image.open(out / "atlas.png") as im:
        preview = im.crop((312, 0, 1416, 1024))
        for y in (1024, 2048):
            preview.alpha_composite(im.crop((312, y, 1416, y + 1024)))
        preview.save(folder / (name + ".png"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--only")
    args = parser.parse_args()
    rooms = layouts()
    require(not args.only or args.only in rooms, "unknown room")
    for name, spec in rooms.items():
        if not args.only or args.only == name:
            render(args.folder.resolve(), name, spec, args.draft)
