"""Produce editable, unreviewed 3D lesson drafts from the reviewed teaching text."""

import argparse
import csv
import io
import json
import re
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from studio_plan.backlot import brief, changes, production
from studio_plan.review import review_page
from studio_plan.starter import starter

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "content/sources"
MATRIX = SOURCE / "04_MVP_Content_and_Asset_Matrix.csv"
SYLLABUS = SOURCE / "13b_curriculum_syllabus_full.md"
ASSETS = ROOT / "assets"
VOICE = "huong_dan"  # Reading channel, never a Blender actor.
DRAFT = "draft_unreviewed"


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def unique(items):
    return list(dict.fromkeys(items))


def csv_text(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def wording(value, names, names_map):
    """Change mentions and their copied answers together. Never rewrite machine IDs."""
    if isinstance(value, dict):
        return {
            k: v
            if k
            in {
                "id",
                "speakerId",
                "correctOptionId",
                "newVocabIds",
                "vocabRefs",
                "planId",
                "sceneAssetId",
                "props",
            }
            else wording(v, names, names_map)
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [wording(v, names, names_map) for v in value]
    if isinstance(value, str):
        return names.sub(lambda m: names_map[m[0]], value)
    return value


def adapt_session(session, plan, people, node_id, props):
    sid = session["id"]
    at = f"{node_id}/{sid}"
    rule = plan.get("sessions", {}).get(sid, {})
    check(
        set(rule)
        <= {"cast", "extras", "names", "address", "focus", "setting", "aside"},
        f"{at} override",
    )
    check(rule.get("cast", {}).keys() <= plan["cast"].keys(), f"{at} extra role")
    cast = plan["cast"] | rule.get("cast", {})
    check(set(cast.values()) <= people.keys(), f"{at} unknown rig")
    extras = rule.get("extras", {})
    names = plan.get("names", {}) | rule.get("names", {})
    if "alex" in cast:
        names["Alex"] = people[cast["alex"]]["name"]
    # Longest match first so time expressions like “Mai mình kể” win over names.
    pattern = re.compile(
        r"\b(?:"
        + "|".join(map(re.escape, sorted(names, key=len, reverse=True)))
        + r")\b"
    )
    draft = wording(session, pattern, names) if names else deepcopy(session)
    focus = rule.get("focus", plan["focus"][session["theme"]])
    check(focus in props, f"{at} unknown focus")
    address = rule.get("address", plan["address"])
    roster = {}
    setting = rule.get("setting", plan["setting"])
    # Some exercises repeat the very same exchange with transposed speaker IDs.
    # Match only verbatim lines in this session's designated model dialogue.
    model = {}
    if "repeatFrom" in plan:
        example = next(
            s for s in draft["slides"] if s["id"] == sid + "-" + plan["repeatFrom"]
        )
        for turn in example["dialogue"]:
            check(
                model.setdefault(turn["textVi"], turn["speakerId"])
                == turn["speakerId"],
                at,
            )
        check(model, f"{at} empty model")
    for slide in draft["slides"]:
        key = f"{at}/{slide['id']}"
        visual = slide["visual"]
        roles = visual["characters"]
        source_ids = [p["id"] for p in roles]
        check(set(source_ids) <= cast.keys() | {VOICE}, f"{key} missing casting")
        for person in roles:
            old = person["id"]
            if old == VOICE:
                continue
            actor = person["id"] = cast[old]
            roster[actor] = person["role"]
        roles.extend({"id": actor, "role": role} for actor, role in extras.items())
        roster.update(extras)
        ids = [p["id"] for p in roles]
        check(
            len(set(ids)) == len(ids) and set(roster) <= people.keys(),
            f"{key} duplicate or unknown actor",
        )
        turns = slide["dialogue"]
        fix = plan.get("turnFix", {}).get(slide["id"])
        if fix:
            check(
                [d["speakerId"] for d in turns] == fix["from"]
                and sorted(fix["from"]) == sorted(fix["to"]),
                f"{key} stale turn correction",
            )
            for d, speaker in zip(turns, fix["to"]):
                d["speakerId"] = speaker
        for d in turns:
            old = model.get(d["textVi"], d["speakerId"])
            check(old in source_ids, f"{key} undeclared speaker")
            d["speakerId"] = VOICE if old == VOICE else cast[old]
        visual["props"] = unique([focus, *visual.get("props", [])])
        visual["sceneAssetId"] = plan["scene"]
        visual["assetStatus"] = "specification_only_unverified"
        # Retire generic legacy prompts (including mismatched locations) but
        # keep authored evidence such as dates, positions, signs and prices.
        detail = visual["description"]
        if "tại quầy cà phê hoặc khu phố quanh Hồ Gươm" in detail or detail.startswith(
            (
                "Brief minh họa",
                "Bản nháp minh họa cho",
                "Bối cảnh quán phở Hà Nội trong hoạt động",
            )
        ):
            detail = f"{slide['titleVi']}. Đặt {props[focus]['name'].lower()} trong tầm nhìn, không che nét mặt."
        visual["description"] = f"{setting} {detail}"
        slide["status"] = DRAFT
    check(
        all(
            line["speakerId"] in roster and line["textVi"].strip()
            for line in rule.get("aside", [])
        ),
        f"{at} aside",
    )
    return draft, roster, focus, address, setting


def project(doc, plan, people, props):
    node = doc["node"]
    key = node["id"]
    check(re.fullmatch("scene_[a-z0-9_]+", plan["scene"]), key)
    check(set(plan["focus"]) == {p["theme"] for p in doc["sessions"]}, f"{key} themes")
    check(
        set(plan.get("sessions", {})) <= {p["id"] for p in doc["sessions"]},
        f"{key} sessions",
    )
    source_roles = {
        c["id"]
        for p in doc["sessions"]
        for s in p["slides"]
        for c in s["visual"]["characters"]
    }
    check(set(plan["cast"]) == source_roles - {VOICE}, f"{key} roles")
    check(
        set(plan.get("turnFix", {}))
        <= {s["id"] for p in doc["sessions"] for s in p["slides"]},
        key,
    )
    cast_ids, needs, sessions = [], [], []
    for i, p in enumerate(doc["sessions"]):
        new, roles, focus, address, setting = adapt_session(p, plan, people, key, props)
        doc["sessions"][i] = new
        cast_ids.extend(roles)
        needs.extend(
            prop for slide in new["slides"] for prop in slide["visual"]["props"]
        )
        sessions.append(
            {
                "node": key,
                "session": p["id"],
                "theme": p["theme"],
                "scene": plan["scene"],
                "setting": setting,
                "actorIds": "; ".join(roles),
                "actors": " · ".join(people[a]["name"] for a in roles),
                "roles": " · ".join(
                    f"{people[a]['name']} ({r})" for a, r in roles.items()
                ),
                "address": address,
                "focus": focus,
                "prop": props[focus]["name"],
            }
        )
    needs = unique([*needs, *plan.get("also", [])])
    check(set(needs) <= props.keys(), f"{key} unknown prop")
    check(
        len({line["speakerId"] for line in plan["prompt"]}) >= 2
        and all(
            line["speakerId"] in cast_ids and line["textVi"].strip()
            for line in plan["prompt"]
        ),
        f"{key} prompt",
    )
    node.update(
        sceneAssetId=plan["scene"],
        characterAssetIds=unique(cast_ids),
        propAssetIds=needs,
    )
    doc["status"] = DRAFT
    doc.setdefault("authoringNotes", {})["visuals"] = (
        "Phân vai 3D theo giáo án 13c. Chưa duyệt bản chuyển thể. Lời hướng dẫn phát ngoài hình."
    )
    return sessions


def update_syllabus(text, plans, people, props, shots, rows):
    result = []
    seen = set()
    for line in text.splitlines():
        match = re.match(r"^- \*\*ID:\*\* `(node_\w+)`", line)
        if match:
            key = match[1]
            plan = plans[key]
        if line.startswith("- **Câu hoặc hội thoại mồi:**"):
            parts = [
                f"{people[d['speakerId']]['name']} — “{d['textVi']}”"
                for d in plan["prompt"]
            ]
            line = "- **Câu hoặc hội thoại mồi:** " + " · ".join(parts)
        if line.startswith(("- **Asset cần:**", "- **Dàn cảnh 3D:**")):
            names = [
                props[p]["name"] for p in rows[key]["required_prop_assets"].split("; ")
            ]
            line = f"- **Dàn cảnh 3D:** `{plan['scene']}` · {plan['setting']} Đạo cụ dự kiến gồm {', '.join(names)}."
        if line.startswith("| Phiên |"):
            line = "| Phiên | Khối nội dung | Hoạt động trọng tâm | Phân vai · xưng hô | Đạo cụ chính | Mục từ mới (kế hoạch) |"
        elif line.startswith("|---") and result[-1].startswith("| Phiên |"):
            line = "|---|---|---|---|---|---:|"
        elif re.match(r"^\| P\d{3} \|", line):
            fields = [v.strip() for v in line.strip("|").split("|")]
            pair = key, fields[0]
            shot = shots[pair]
            check(
                pair not in seen and shot["theme"] == fields[1],
                f"{pair} syllabus drift",
            )
            seen.add(pair)
            aside = plans[key].get("sessions", {}).get(fields[0], {}).get("aside", [])
            if aside:
                shot = shot | {
                    "address": shot["address"]
                    + " · Thoại phụ tùy chọn "
                    + " ".join(
                        f"{people[d['speakerId']]['name']} — “{d['textVi']}”"
                        for d in aside
                    )
                }
            line = (
                "| "
                + " | ".join(
                    [
                        *fields[:3],
                        shot["actors"] + " · " + shot["address"],
                        shot["prop"],
                        fields[-1],
                    ]
                )
                + " |"
            )
        result.append(line)
    check(seen == shots.keys(), "missing session rows")
    return "\n".join(result) + "\n"


def build():
    plans = load(SOURCE / "13c_scene_cast.json")
    props = load(SOURCE / "13d_prop_briefs.json")
    people = {p["id"]: p for p in load(ASSETS / "source/studio-v1/people.json")}
    rooms = load(ASSETS / "reference/rooms-v1/inventory.json")
    sockets = load(ASSETS / "reference/interactions-v1/sockets.json")
    with MATRIX.open(encoding="utf8") as f:
        rows = {r["node_id"]: r for r in csv.DictReader(f)}
    check(plans.keys() == rows.keys(), "matrix and scene plans differ")
    docs, shots = {}, {}
    turns = []
    used = defaultdict(list)
    for key, row in rows.items():
        doc = load(ROOT / "content/lessons/nodes" / (key + ".json"))
        check(doc["node"]["id"] == key, key)
        sessions = project(doc, plans[key], people, props)
        docs[key] = doc
        meta = doc["node"]
        row.update(
            required_scene_asset=meta["sceneAssetId"],
            required_character_assets="; ".join(meta["characterAssetIds"]),
            required_prop_assets="; ".join(meta["propAssetIds"]),
            asset_spec_status="cast_3d_draft",
        )
        for prop in meta["propAssetIds"]:
            used[prop].append(key)
        for session, shot in zip(doc["sessions"], sessions):
            shots[key, session["id"]] = shot
            for slide in session["slides"]:
                for i, d in enumerate(slide["dialogue"], 1):
                    actor = d["speakerId"]
                    turns.append(
                        {
                            "node": key,
                            "session": session["id"],
                            "slide": slide["id"],
                            "turn": i,
                            "speaker": actor,
                            "name": "Lời dẫn"
                            if actor == VOICE
                            else people[actor]["name"],
                            "text": d["textVi"],
                            "scene": shot["scene"],
                            "focus": shot["focus"],
                        }
                    )
    check(
        {a for doc in docs.values() for a in doc["node"]["characterAssetIds"]}
        == people.keys(),
        "cast coverage",
    )
    check(used.keys() == props.keys(), "unused prop brief")
    rigs = load(ASSETS / "source/cast-v1/looks.json")
    cast = []
    for k, p in people.items():
        check(rigs["people"][k]["outfit"] in rigs["outfits"], k)
        cast.append(
            {
                "id": k,
                "name": p["name"],
                "age": p["age"],
                "heightCm": p["heightCm"],
                "outfit": rigs["people"][k]["outfit"],
                "sessions": sum(
                    k in shot["actorIds"].split("; ") for shot in shots.values()
                ),
                "turns": sum(t["speaker"] == k for t in turns),
            }
        )
    backlog = []
    for k, p in props.items():
        check(
            re.fullmatch("prop_[a-z0-9_]+", k)
            and all(p.get(field) for field in ("anchor", "name", "brief")),
            k,
        )
        references = []
        dimensions = ""
        if "room" in p:
            low, high = rooms[p["room"]]["bounds"]
            dimensions = " × ".join(
                str(round((hi - lo) * 1000)) for lo, hi in zip(low, high, strict=True)
            )
            references.append(
                "rooms-v1/library.blend#" + rooms[p["room"]]["collection"]
            )
        if "study" in p:
            references.append(
                "interactions-v1/props.blend#" + sockets[p["study"]]["collection"]
            )
        for ref in references:
            check((ASSETS / "reference" / ref.split("#")[0]).is_file(), ref)
        backlog.append(
            {
                "id": k,
                "name": p["name"],
                "nodes": len(used[k]),
                "focusSessions": sum(s["focus"] == k for s in shots.values()),
                "anchor": p["anchor"],
                "brief": p["brief"],
                "reference": " · ".join(references),
                "roomBoundsMm": dimensions,
                "motionStudy": p.get("study", ""),
                "nodeIds": "; ".join(used[k]),
            }
        )
    backlog.sort(key=lambda v: (-v["nodes"], -v["focusSessions"], v["id"]))
    syllabus = update_syllabus(SYLLABUS.read_text(), plans, people, props, shots, rows)
    return (
        docs,
        {MATRIX: csv_text(list(rows.values())), SYLLABUS: syllabus},
        {
            "cast.csv": cast,
            "sessions.csv": list(shots.values()),
            "dialogue.csv": turns,
            "props.csv": backlog,
        },
    )


def export(folder, docs, files, reports, plan=None):
    check(not folder.exists(), "choose a new export folder")
    folder.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder.parent) as tmp:
        path = Path(tmp)
        plan = plan or production(docs, reports)
        (path / "studio.json").write_text(
            json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
        )
        (path / "changes.csv").write_text(
            csv_text(list(changes(plan))), encoding="utf-8-sig"
        )
        (path / "STUDIO.md").write_bytes(
            Path(__file__).with_name("STUDIO.md").read_bytes()
        )
        (path / "nodes").mkdir()
        (path / "index.html").write_text(
            review_page(docs, reports, plan, load(SOURCE / "13c_scene_cast.json")),
            encoding="utf8",
        )
        (path / "SCENES.md").write_bytes(
            Path(__file__).with_name("SCENES.md").read_bytes()
        )
        for key, doc in docs.items():
            (path / "nodes" / (key + ".json")).write_text(
                json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
            )
        for file in ("13c_scene_cast.json", "13d_prop_briefs.json"):
            (path / file).write_bytes((SOURCE / file).read_bytes())
        (path / "27_vocabulary_catalog.csv").write_bytes(
            (SOURCE / "27_vocabulary_catalog.csv").read_bytes()
        )
        spec = "27_vocabulary_catalog_spec.md"
        (path / spec).write_bytes((ROOT / "docs/specs" / spec).read_bytes())
        for file, body in files.items():
            (path / file.name).write_text(
                body.replace("../../tools/curriculum/SCENES.md", "SCENES.md").replace(
                    "../../docs/specs/" + spec, spec
                ),
                encoding="utf8",
            )
        for file, rows in reports.items():
            (path / file).write_text(csv_text(rows), encoding="utf-8-sig")
        path.rename(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sync", action="store_true", help="Update matrix and syllabus projections"
    )
    parser.add_argument(
        "--out",
        type=Path,
        help="New folder for standalone drafts and production tables",
    )
    parser.add_argument(
        "--brief", help="Actor, stage, scene, room part, prop, or node[/P001]"
    )
    parser.add_argument(
        "--starter",
        type=Path,
        help="With --brief node[/P001], write a new Blender room batch for individual scale checks",
    )
    args = parser.parse_args()
    if args.starter and not args.brief:
        parser.error("--starter needs --brief node[/P001]")
    docs, files, reports = build()
    plan = production(docs, reports)
    if args.brief and (args.sync or args.out):
        parser.error("--brief cannot be combined with --sync or --out")
    if args.brief:
        try:
            task = brief(plan, reports, args.brief)
            if args.starter:
                config = starter(task)
                with args.starter.open("x", encoding="utf8") as out:
                    json.dump(config, out, ensure_ascii=False, indent=2)
                    out.write("\n")
            print(json.dumps(task, ensure_ascii=False, indent=2))
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        raise SystemExit
    for path, text in files.items():
        if args.sync:
            path.write_text(text, encoding="utf8")
        check(path.read_text(encoding="utf8") == text, f"stale {path.name}, run --sync")
    if args.out:
        export(args.out, docs, files, reports, plan)
    print(len(docs), "nodes", {f: len(r) for f, r in reports.items()})
