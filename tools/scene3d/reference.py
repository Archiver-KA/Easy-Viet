"""Generate artist measurement sheets from source landmarks and native asset bounds."""

import csv
import sys
from pathlib import Path

from contract import STUDIO, load, read


def measurements(person):
    face = person["front"]
    side = person["threeQuarter"]
    height = face["sole"] - face["top"]
    cm = person["heightCm"] / height
    return {
        "id": person["id"],
        "name": person["name"],
        "age": person["age"],
        "height_cm": person["heightCm"],
        "hair": person["hair"],
        "heads_per_body": round(height / (face["chin"] - face["top"]), 2),
        "eyes_z_cm": round((face["sole"] - face["eyes"]) * cm, 1),
        "eyes_apart_cm": round(face["eyeSpacing"] * cm, 1),
        "face_width_cm": round(face["cheekWidth"] * cm, 1),
        "shoulder_width_cm": round(face["shoulderWidth"] * cm, 1),
        "shoulders_z_cm": round((face["sole"] - face["shoulders"]) * cm, 1),
        "knee_z_cm": round((face["sole"] - face["knee"]) * cm, 1),
        "eye_spacing_3q_per_head": round(
            side["eyeSpacing"] / (side["chin"] - side["top"]), 3
        ),
    }


def sheets(folder):
    _, catalog, props, _ = load(STUDIO / "study.json")
    people = list(map(measurements, read(STUDIO / "people.json")))
    folder.mkdir(parents=True, exist_ok=False)
    with (folder / "people.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(people[0]))
        writer.writeheader()
        writer.writerows(people)
    with (folder / "props.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "collection",
                "name",
                "placement",
                "native_x_cm",
                "native_y_cm",
                "native_z_cm",
                "scale",
                "study_x_cm",
                "study_y_cm",
                "study_z_cm",
            ]
        )
        for key, entry in sorted(catalog["assets"].items()):
            native = [round(x * 100, 2) for x in entry["size"]]
            factor = props.get(key, {}).get("scale")
            size = (
                [round(x * factor * 100, 2) for x in entry["size"]]
                if factor
                else [""] * 3
            )
            writer.writerow(
                ["V6." + key, entry["name"], entry["placement"], *native, factor, *size]
            )


if __name__ == "__main__":
    sheets(Path(sys.argv[1]))
