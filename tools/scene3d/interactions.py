"""Prop tracks and wrist sockets. Solo takes use stature units, transfers use metres."""

from dataclasses import dataclass
from math import pi, sin

from mathutils import Quaternion as Q
from mathutils import Vector as V

from contract import SOURCE, read, require
from gestures import ease, pulse
from people import catalog
from rig import SIDES

PLAN = SOURCE / "cast-v1/interactions.json"
ACTIONS = ("tea", "sticks", "read", "type", "give")
FRAMES = 48
# Depth from the actor to the prop pivot in the original standing take.
ANCHOR = {"tea": 0.207, "sticks": 0.215, "read": 0.22, "type": 0.212}
RADIUS = 0.027
WIDTH = 0.094
KEYSTEP = 0.012
YAW = pi * 0.352
BOOK = 0.26
SHARED = (22, 28)


def plans(path=PLAN):
    data = read(path)
    require(
        (data["version"], data["fps"], data["frames"]) == (1, 24, FRAMES), "take timing"
    )
    bodies = catalog()
    require(tuple(t["id"] for t in data["takes"]) == ACTIONS, "takes")
    for t in data["takes"]:
        actors = t["actors"]
        require(
            len(actors) == len(set(actors)) == 1 + (t["id"] == "give")
            and set(actors) <= bodies.keys(),
            "participants",
        )
        frames = [f for f, _ in t["cues"]]
        require(
            frames
            and all(type(f) is int for f in frames)
            and frames == sorted(set(frames))
            and frames[0] == 1
            and frames[-1] <= FRAMES
            and type(t["still"]) is int
            and 1 <= t["still"] <= FRAMES,
            "markers",
        )
    return {t["id"]: t for t in data["takes"]}


def rx(a):
    return Q((1, 0, 0), a)


def rz(a):
    return Q((0, 0, 1), a)


@dataclass
class Grip:
    wrist: V
    rot: Q
    curl: float = 0.48
    thumb: float = 50
    index: float = 0.48


@dataclass
class Pose:
    hands: dict
    props: dict
    look: float
    turn: float = 0


def desk(b):
    return b.shoulder - 0.139


def down(angle=0.0):
    return rx(-pi / 2 + angle)


def rest(b, s):
    return Grip(
        V((s * 0.148, -0.151, desk(b) + 0.021)),
        rz(-s * 0.39) @ down(0.18),
        0.8,
        50,
        0.7,
    )


def tea(b, f):
    lift = ease(f, 8, 23) - ease(f, 32, 47)
    center = V((0, -ANCHOR["tea"] + 0.049 * lift, desk(b) + 0.035 + 0.123 * lift))
    hands = {}
    for s in SIDES:
        # Inside of the palm faces the cylinder, local -Z points forward.
        hands[s] = Grip(
            center + V((s * (RADIUS + 0.010), 0.032, 0)),
            Q((0, 1, 0), s * pi / 2) @ down(),
            0,
            93,
            0,
        )
    return Pose(hands, {"Cup": (center, Q())}, 0.68 - 0.53 * lift)


def sticks(b, f):
    lift = ease(f, 12, 28) - ease(f, 31, 41)
    close = ease(f, 3, 11) - ease(f, 41, 48)
    food = V((0, -ANCHOR["sticks"] + 0.017 * lift, desk(b) + 0.054 + 0.069 * lift))
    props = {"Bite": (food, Q())}
    # The pinching tips meet opposite sides of the same morsel.
    grip = food + V((-0.082, -0.001, 0.076))
    for s in SIDES:
        tip = food + V((0, s * (0.014 + 0.012 * (1 - close)), 0))
        axis = (grip + V((0, s * 0.004, 0)) - tip).normalized()
        props["Stick" + SIDES[s]] = (tip, axis.to_track_quat("Z", "Y"))
    q = rz(0.72) @ down(0.36)
    wrist = grip - q @ V((0.013, -0.021, -0.041))
    return Pose(
        {-1: Grip(wrist, q, 0.96, 41 + 13 * close, 0.34 + 0.38 * close), 1: rest(b, 1)},
        props,
        0.92 - 0.33 * lift,
        -3,
    )


def read_book(b, f):
    u = ease(f, 8, 39)
    hinge = V((0, -ANCHOR["read"], desk(b) + 0.006))
    q = Q((0, 1, 0), pi * u)
    edge = hinge + q @ V((-WIDTH + 0.008, 0.038, 0.002))
    # Follow the outer edge from the reader's side without turning the wrist upside down.
    hold = Grip(
        V((-0.128, -0.146, desk(b) + 0.02)), rz(0.3) @ down(0.17), 0.8, 53, 0.63
    )
    hand = Grip(edge + V((0.021, 0.058, 0.025)), down(0.52), 0.43, 59, 0.08)
    return Pose({-1: hold, 1: hand}, {"Cover": (hinge, q)}, 0.96, (-5 + 10 * u))


def keystrokes(s):
    return [(i, (5 if s == -1 else 11) + i * 12) for i in range(4)]


def key_pos(b, s, i):
    return V((s * (3.5 + int(i >= 2)) * KEYSTEP, -ANCHOR["type"], desk(b) + 0.011))


def typing(b, f):
    props = {}
    hands = {}
    for s in SIDES:
        force = 0
        slide = ease(f, 20 if s == -1 else 26, 26 if s == -1 else 32)
        for i, t in keystrokes(s):
            tap = pulse(f, t - 4, t, t + 4)
            force += tap
            key = "Key" + SIDES[s] + str(i // 2)
            if key not in props or tap > 0:
                props[key] = (key_pos(b, s, i) - V((0, 0, 0.002 * tap)), Q())
        target = key_pos(b, s, 0).lerp(key_pos(b, s, 2), slide)
        q = down(0.71)
        # Use the index tip in the hand bind frame as the contact reference.
        tip = V((-s * 0.0208, -0.017, -0.067))
        wrist = (
            target + V((0, 0, 0.002 - 0.002 * force + 0.009 * (1 - force))) - q @ tip
        )
        hands[s] = Grip(wrist, q, 0.0, 49, 0)
    return Pose(hands, props, 0.69 + 0.14 * sin(f * pi / 24), 2 * sin(f * pi / 12))


SOLO = {"tea": tea, "sticks": sticks, "read": read_book, "type": typing}


def position(b, d):
    return V((-d * (BOOK / 2 + 0.202 * b.height), 0.066 * b.height, 0))


def give(b, f, d, other):
    # Two supporting wrists per side. Sample the same world-space book for both actors.
    h = b.height
    z = min((person.shoulder - 0.046) * person.height for person in (b, other))
    x = 0.070 * (ease(f, 4, 19) + ease(f, 31, 45) - 1)
    center = V((x, -0.035, z - 0.027 * (1 - ease(f, 3, 18)) - 0.052 * ease(f, 30, 46)))
    take, release = SHARED
    reach = 1 - ease(f, 36, 47) if d == 1 else ease(f, 2, 14)
    hold = 1 - ease(f, release, 32) if d == 1 else ease(f, 18, take)
    slide = ease(f, 31, 36) if d == 1 else 1 - ease(f, 14, 19)
    local = rz(-d * YAW)
    hands = {}
    for s in SIDES:
        target = center + V(
            (
                -d * (BOOK / 2 + (0.032 + 0.052 * slide) * h),
                s * d * 0.060,
                -0.024 * h - 0.003 * slide,
            )
        )
        waiting = V((s * 0.12, -0.105, b.shoulder - 0.223))
        wrist = waiting.lerp(local @ (target - position(b, d)) / h, reach)
        rotation = rz(d * (pi / 2 - YAW)) @ down(1.04 * (1 - reach))
        # A shorter hand needs more opening for the same book thickness.
        thumb = (h - 1.451) * 10.5 * hold - 13 * (reach - hold) + 42 * (1 - reach)
        hands[s] = Grip(
            wrist,
            rotation,
            0.05 * hold + 0.69 * (1 - reach),
            thumb,
            0.05 * hold + 0.53 * (1 - reach),
        )
    return Pose(
        hands, {"Book": (center, Q())}, 0.28 + 0.64 * pulse(f, 1, 23, 46), d * 4
    )
