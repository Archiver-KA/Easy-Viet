"""Metric seating and prop placement for offline performance batches."""

import re
from dataclasses import dataclass

import bpy  # noqa: F401  # Registers Blender mathutils.
from mathutils import Vector as V

from articulation import sit_offset
from contract import STUDIO, number, require, vector
from interactions import ANCHOR, FRAMES, SOLO, desk
from people import catalog

PLAN = STUDIO / "seated.json"
# Source anchor distance and footprint to left/right, near, far in stature units.
# The keyboard includes its monitor. The book opens on either side of its hinge.
BOUNDS = {
    "tea": (ANCHOR["tea"], 0.046, 0.046, 0.046),
    "type": (ANCHOR["type"], 0.129, 0.037, 0.208),
    "read": (ANCHOR["read"], 0.094, 0.065, 0.065),
    "sticks": (ANCHOR["sticks"], 0.064, 0.064, 0.064),
}


@dataclass(frozen=True)
class Job:
    id: str
    actor: str
    action: str
    table: tuple
    chair: tuple
    at: tuple

    def placement(self, b):
        h = b.height
        x, inset = self.at
        reach = BOUNDS[self.action][0]
        # Slide the chair along the edge. Leave the last few centimetres to the arms.
        side = max(-0.018 * h, min(0.018 * h, x * 0.28))
        distance = max(0.14 * h, min(0.18 * h, reach * h - inset * 0.56))
        return V((x - side, distance, 0))

    def check(self, b):
        w, d, z = self.table
        cw, cd, cz = self.chair
        x, inset = self.at
        h = b.height
        _, half, near, far = BOUNDS[self.action]
        require(
            abs(x) + half * h <= w / 2 and near * h <= inset <= d - far * h,
            "prop outside table",
        )
        require(
            0.145 * h < z - cz < 0.34 * h and 0.16 * h < cz < 0.38 * h,
            "unsupported seat height",
        )
        require(cw >= 2 * (b.hip * 1.98) * h and cd >= 0.13 * h, "chair too small")
        at = self.placement(b)
        require(
            abs(at.x) + max(cw / 2, (b.ankle + 0.07) * h) + 0.085 <= w / 2,
            "chair or legs outside work area",
        )
        require((at.y + inset) / h < 0.252, "prop too deep")


def jobs(config):
    def valid_id(key):
        return isinstance(key, str) and re.fullmatch("[a-z][a-z0-9_]{0,39}", key)

    require(
        isinstance(config, dict)
        and set(config) == {"version", "stations", "jobs"}
        and type(config["version"]) is int
        and config["version"] == 1,
        "seating version",
    )
    stations = config["stations"]
    require(
        isinstance(stations, dict)
        and stations
        and isinstance(config["jobs"], list)
        and config["jobs"],
        "empty batch",
    )
    for key, s in stations.items():
        require(
            valid_id(key)
            and isinstance(s, dict)
            and set(s) == {"table", "chair"}
            and all(vector(v) and all(0 < n <= 3 for n in v) for v in s.values()),
            "furniture",
        )
    cast = catalog()
    result = {}
    for j in config["jobs"]:
        require(
            isinstance(j, dict)
            and set(j) == {"id", "actor", "station", "action", "at"}
            and all(valid_id(j[k]) for k in ("id", "station", "actor", "action")),
            "job",
        )
        require(
            j["id"] not in result
            and j["station"] in stations
            and j["actor"] in cast
            and j["action"] in BOUNDS,
            "duplicate or unknown ID",
        )
        require(
            isinstance(j["at"], list)
            and len(j["at"]) == 2
            and all(map(number, j["at"])),
            "prop position",
        )
        s = stations[j["station"]]
        job = Job(
            j["id"],
            j["actor"],
            j["action"],
            tuple(s["table"]),
            tuple(s["chair"]),
            tuple(j["at"]),
        )
        job.check(cast[job.actor])
        result[job.id] = job
    return result


# For the cross-cast calibration sweep only. Authored shots keep their own inset.
INSETS = {"tea": 0.052, "read": 0.069, "type": 0.053, "sticks": 0.067}


def all_actions(config):
    queue = jobs(config)
    cast = catalog()
    shots = []
    for row in config["jobs"]:
        job = queue[row["id"]]
        for action, depth in INSETS.items():
            inset = round(depth * cast[job.actor].height, 6)
            shots.append(
                dict(row, id=f"{job.id}_{action}", action=action, at=[job.at[0], inset])
            )
    return dict(config, jobs=shots)


@dataclass
class Fit:
    actor: V
    workspace: V
    seat: float
    feet: float
    ankle: float


def ankle_distance(b, job):
    thigh = b.waist - 0.056 - b.knee
    return max(thigh * 0.88, min(thigh * 1.09, job.chair[1] / b.height * 0.61))


def fit(job, b, natural):
    """natural is the measured seat plane with the soles on the floor (metres)."""
    h = b.height
    table = job.table[2]
    chair = job.chair[2]
    neutral = (b.shoulder + sit_offset(b).z - 0.108) * h
    # Add support for short legs. Do not stretch bones to reach an adult table.
    lift = max(0, chair - natural, table - neutral)
    seat = natural + lift
    require(table - seat >= 0.126 * h, "not enough knee clearance")
    at = job.placement(b)
    if job.action == "tea":
        # When shoulders sit high above the table, keep more bend in the elbows.
        gap = (b.shoulder + sit_offset(b).z) * h + lift - table
        at.y = max(0.14 * h, at.y - max(0, gap - 0.166 * h))
    at.z = lift
    x, inset = job.at
    workspace = V((x, BOUNDS[job.action][0] * h - inset, table - desk(b) * h))
    return Fit(at, workspace, seat, lift, ankle_distance(b, job) * h)


def tracks(job, b, placement):
    # Prop and wrists share a single translation. Convert world to shoulder space once.
    offset = (placement.workspace - placement.actor) / b.height - sit_offset(b)
    poses = []
    for f in range(1, FRAMES + 1):
        p = SOLO[job.action](b, f)
        if job.action == "tea":
            center = p.props["Cup"][0]
            rise = center.z - desk(b) - 0.035
            # Approach the coaster vertically on low tables. The prop and both
            # hands follow the same arc, with no offset at either endpoint.
            lift = rise / 0.123
            advance = max(0, job.placement(b).y - placement.actor.y) / b.height
            delta = V((0, -min(0.028, 1.6 * advance) * lift * (1 - lift), -rise * 0.22))
            center += delta
            for grip in p.hands.values():
                grip.wrist += delta
        for side, grip in p.hands.items():
            grip.wrist += offset
            if (job.action, side) in (("read", -1), ("sticks", 1)):
                grip.wrist.z += 0.021
            shoulder, elbow, wrist = b.arm(side)
            upper, lower = (elbow - shoulder).length, (wrist - elbow).length
            reach = (grip.wrist - shoulder).length
            require(
                abs(upper - lower) < reach < upper + lower,
                f"{job.id}: wrist out of reach at {f}",
            )
        poses.append(p)
    return poses
