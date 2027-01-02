"""Pose checks on one shared room preset, one performer at a time (ADR-019)."""

from .backlot import SOURCE, read


def starter(task):
    if "session" not in task:
        raise ValueError("--starter needs a lesson ID, optionally followed by /P001")
    cfg = read(SOURCE / "room-batch.json")
    sample = task["sample"]
    room = cfg["sets"][sample]
    sets = {}
    for actor in task["heightCm"]:
        key = f"{sample}_{actor}"
        sets[key] = {
            **room,
            "title": f"{task['node']} · {task['session']} · {actor}",
            "actor": {**room["actor"], "id": actor},
        }
    return {
        **cfg,
        "sets": sets,
        "render": [{"set": key, "lights": ["day"]} for key in sets],
    }
