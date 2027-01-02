"""Assemble small offline UI modules. Escape JSON before embedding in HTML."""

import json
from base64 import b64encode
from pathlib import Path

from .backlot import REF, ROOT, read

HERE = Path(__file__).parent


def image(file):
    return (
        "data:image/"
        + file.suffix[1:]
        + ";base64,"
        + b64encode(file.read_bytes()).decode("ascii")
    )


def review_page(docs, reports, plan, casting):
    photos = {
        p["id"]: {
            "standing": image(REF / "cast-v1/standing" / (p["id"] + ".webp")),
            "seated": image(REF / "seated-v1" / (p["id"] + ".png")),
        }
        for p in reports["cast.csv"]
    }
    rooms = {
        sample: {
            time: [
                image(REF / "batch-v1" / f"{sample}-{time}" / (layer + ".webp"))
                for layer in ("static", "active", "front")
            ]
            for time in ("day", "night")
        }
        for sample in plan["samples"]
    }
    shots = {(s["node"], s["session"]): s for s in reports["sessions.csv"]}
    lessons = []
    for k, d in docs.items():
        sessions = []
        for session in d["sessions"]:
            sid = session["id"]
            shot = shots[k, sid]
            sessions.append(
                dict(
                    **shot,
                    goal=session["learningOutcome"],
                    aside=casting[k].get("sessions", {}).get(sid, {}).get("aside", []),
                    slides=[
                        {"id": s["id"], "title": s["titleVi"], "lines": s["dialogue"]}
                        for s in session["slides"]
                    ],
                )
            )
        lessons.append(
            dict(**d["node"], sessions=sessions, prompt=casting[k]["prompt"])
        )
    payload = json.dumps(
        {
            "lessons": lessons,
            "cast": reports["cast.csv"],
            "props": reports["props.csv"],
            "photos": photos,
            "rooms": rooms,
            "fits": read(REF / "seated-v1/fits.json"),
            **plan,
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("<", r"\u003c")

    def source(filename):
        return (HERE / filename).read_text(encoding="utf8")

    theme = (ROOT / "packages/ui/src/theme.css").read_text(encoding="utf8")
    css = (
        theme
        + (ROOT / "tools/studio/controls.css").read_text(encoding="utf8")
        + source("studio.css")
    )
    js = "\n".join(
        source(name + ".js")
        for name in ("shared", "cast", "sets", "lessons", "props", "shell")
    )
    return (
        source("shell.html")
        .replace("/*STYLE*/", css)
        .replace("/*SCRIPT*/", js)
        .replace("/*DATA*/", payload)
    )
