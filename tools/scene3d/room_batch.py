"""Expand a validated batch into editable rooms and registered 2.5D layers."""

import argparse
import re
import shutil
from pathlib import Path

import bpy
from contract import LAYERS, STUDIO, digest, number, read, require
from mathutils import Vector
from room_library import write_json
from room_scenes import assemble, export, layouts, placements, save
from room_styles import style

PLAN = STUDIO / "room-batch.json"
SOURCE = STUDIO.parents[1] / "reference/rooms-v1"
ARCH = ("tiles", "gable", "pavilion")
ROLES = {"plaster", "panel", "trim", "cloth", "seat", "wood", "roof", "base"}


def code(value):
    return isinstance(value, str) and re.fullmatch("[A-F0-9]{6}", value)


def compile_batch(cfg):
    try:
        return expand(cfg)
    except (KeyError, TypeError, AttributeError, OverflowError) as err:
        raise ValueError(f"Invalid room batch field: {err}") from err


def expand(cfg):
    require(
        set(cfg) == {"version", "palettes", "lights", "sets", "render"}
        and cfg["version"] == 1,
        "batch version",
    )
    for group in ("palettes", "lights", "sets"):
        require(
            cfg[group]
            and all(re.fullmatch("[a-z][a-z0-9_]{0,30}", k) for k in cfg[group]),
            group,
        )
    require("split" not in cfg["lights"], "reserved comparison mode")
    for palette in cfg["palettes"].values():
        require(set(palette) == ROLES and all(map(code, palette.values())), "palette")
    for light in cfg["lights"].values():
        require(
            set(light) == {"sky", "horizon", "world", "power", "tint", "lamp", "stars"}
            and type(light["stars"]) is bool,
            "light",
        )
        require(
            len(light["tint"]) == len(light["power"]) == 3
            and all(
                map(
                    code,
                    [light["world"], light["sky"], light["horizon"], *light["tint"]],
                )
            ),
            "light colors",
        )
        require(
            all(number(v) and 0 <= v <= 3000 for v in [*light["power"], light["lamp"]]),
            "watts",
        )
    inv = read(SOURCE / "inventory.json")
    rooms = layouts()
    rooms["terrace"] = {
        "items": [o for o in rooms["buddy"]["items"] if o["asset"] in ("floor", "wall")]
    }
    specs = {}
    for key, s in cfg["sets"].items():
        require(
            set(s)
            == {"title", "layout", "actor", "architecture", "palette", "remove", "add"},
            key,
        )
        require(
            s["architecture"] in ARCH
            and s["layout"] in rooms
            and s["palette"] in cfg["palettes"],
            key,
        )
        base = rooms[s["layout"]]["items"]
        remove = set(s["remove"])
        require(
            len(remove) == len(s["remove"]) and remove <= {o["id"] for o in base}, key
        )
        items = [o for o in base if o["id"] not in remove] + s["add"]
        require(
            isinstance(s["title"], str)
            and bool(s["title"].strip())
            and set(s["actor"]) == {"id", "at", "yaw"},
            key,
        )
        require(
            {o["id"] for o in items if o["asset"] == "wall"} == {"west", "north"},
            "wall anchors",
        )
        require(any(o.get("layer") == "front" for o in items), "missing foreground")
        if s["architecture"] == "pavilion":
            require(
                all(
                    o["asset"] == "lantern"
                    for o in items
                    if o.get("on") in ("west", "north")
                ),
                "open bay",
            )
        spec = {**s, "items": items, "colors": cfg["palettes"][s["palette"]]}
        nodes = placements(spec, inv)
        x, y, z = s["actor"]["at"]
        require(max(abs(x), abs(y)) < 1.74 and 0 <= z <= 0.02, "actor outside floor")
        # Test the actor's centre against the local bounds of floor furniture.
        for uid, node in nodes.items():
            rec = inv[node["key"]]
            if rec["mount"] == "floor" and node["key"] != "rug":
                u, v, _ = node["world"].inverted() @ Vector((x, y, z))
                lo, hi = rec["bounds"]
                require(
                    not (lo[0] <= u <= hi[0] and lo[1] <= v <= hi[1]),
                    "actor inside " + uid,
                )
        specs[key] = spec
    jobs = {}
    for r in cfg["render"]:
        key = r["set"]
        require(
            set(r) == {"set", "lights"} and key in specs and r["lights"],
            "render selection",
        )
        for t in r["lights"]:
            uid = key + "-" + t
            require(t in cfg["lights"] and uid not in jobs, uid)
            lighting = cfg["lights"][t]
            spec = specs[key]
            jobs[uid] = {
                **spec,
                "set": key,
                "time": t,
                "light": lighting,
                "backdrop": lighting["sky"]
                if lighting["stars"]
                else spec["colors"]["base"],
            }
    require(jobs, "empty batch")
    return jobs


def run(folder, cfg, draft=False, only=None):
    jobs = compile_batch(cfg)
    require(not only or only in jobs, "unknown job")
    if only and not draft and (folder / "batch.json").exists():
        require(
            read(folder / "batch.json") == cfg,
            "use a fresh directory for a different batch",
        )
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("library.blend", "inventory.json"):
        dest = folder / name
        if dest.exists():
            require(digest(dest) == digest(SOURCE / name), name + " mismatch")
        else:
            shutil.copyfile(SOURCE / name, dest)
    for uid, spec in jobs.items():
        if only and only != uid:
            continue
        print("Building", uid, flush=True)
        scene, groups = assemble(folder, spec)
        style(scene, groups["static"], spec)
        bpy.context.view_layer.update()
        scene["shot"] = uid
        if not draft:
            save(folder, uid, scene)
        export(folder, uid, spec, draft, scene, groups)
        if not draft:
            out = folder / uid
            sizes = {k: (out / (k + ".webp")).stat().st_size for k in LAYERS}
            write_json(out / "shot.json", {"id": uid, "spec": spec, "webp": sizes})
    if draft:
        return
    if only:
        # Keep a complete index when rebuilding one frame of an existing batch.
        if (folder / "batch.json").exists() and read(folder / "batch.json") == cfg:
            return
        selected = jobs[only]
        cfg = {
            **cfg,
            "render": [{"set": selected["set"], "lights": [selected["time"]]}],
        }
    write_json(folder / "batch.json", cfg)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--config", type=Path, default=PLAN)
    parser.add_argument("--only")
    parser.add_argument("--draft", action="store_true")
    options = parser.parse_args()
    run(options.folder.resolve(), read(options.config), options.draft, options.only)
