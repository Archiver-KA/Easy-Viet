"""Publish a self-contained review page, contact sheet and measurements."""

import base64
import csv
import json
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def sheet(out, cast):
    columns = min(6, len(cast))
    rows = (len(cast) + columns - 1) // columns
    width = columns * 314 + 104
    paper = Image.new("RGB", (width, 210 + rows * 722), "#F8F3E9")
    draw = ImageDraw.Draw(paper)
    ink = "#322F34"

    def label(x, y, value, size, bold=False, color=ink, anchor="lm"):
        face = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        draw.text(
            (x, y),
            value,
            font=ImageFont.truetype(face, size),
            fill=color,
            anchor=anchor,
        )

    label(66, 57, "E A S Y   V I E T     /     3 D", 23, True, "#9D4D36")
    label(62, 120, "Dàn nhân vật" if columns > 1 else "Nhân vật", 50, True)
    if columns >= 4:
        label(
            width - 65,
            116,
            "Góc ba phần tư    •    Cùng tỉ lệ chiều cao",
            27,
            False,
            "#625962",
            "rm",
        )
    for i, (key, b) in enumerate(cast.items()):
        row = i // columns
        count = min(columns, len(cast) - row * columns)
        x = width // 2 + (2 * (i % columns) - count + 1) * 157
        y = 180 + row * 722
        draw.rounded_rectangle((x - 148, y, x + 148, y + 698), 30, fill="#FFFCF6")
        p = b.person
        c = "#" + b.cloth["top"]
        draw.rounded_rectangle((x - 22, y + 665, x + 22, y + 672), 4, fill=c)
        with Image.open(out / (key + "-angle.png")) as pic:
            obj = pic.crop(pic.getbbox())
            scale = b.height * 2.82 * 116 / 760
            obj = obj.resize(
                (round(obj.width * scale), round(obj.height * scale)),
                Image.Resampling.LANCZOS,
            )
            baseline = y + 535
            r = round(obj.width * 0.389)
            draw.ellipse((x - r, baseline - 10, x + r, baseline + 10), fill="#F1E7D9")
            paper.paste(obj, (x - obj.width // 2, baseline - obj.height), obj)
        label(x, y + 586, p["name"], 38, True, ink, "mm")
        label(
            x,
            y + 632,
            f"{p['age']} tuổi  ·  {p['heightCm']} cm",
            23,
            False,
            "#695D57",
            "mm",
        )
    paper.save(out / "cast.webp", quality=93, method=6)


def data_uri(path):
    buf = BytesIO()
    with Image.open(path) as img:
        img.save(buf, "WEBP", quality=92)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def publish(out, cast):
    sheet(out, cast)
    records = []
    with (out / "measurements.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "id",
                "name",
                "refs",
                "age",
                "gender",
                "heightCm",
                "hair",
                "outfit",
                "build",
                "headRatioSource",
                "headRatio3D",
                "eyeSpacingCm3D",
                "yawDegrees",
                "shoulderJointCm",
                "kneeGuideCm",
                "waistCm",
                "crotchCm",
                "riseCm",
            ]
        )
        for key, b in cast.items():
            p = b.person
            front = p["front"]
            cm = p["heightCm"]
            ratio = (front["chin"] - front["top"]) / (front["sole"] - front["top"])
            writer.writerow(
                [
                    key,
                    p["name"],
                    " ".join(map(str, p["refs"])),
                    p["age"],
                    b.look["gender"],
                    cm,
                    b.hair,
                    b.look["outfit"],
                    b.look["build"],
                    round(ratio, 4),
                    round(2 * b.r, 4),
                    round(2 * b.eye_x * b.rx * cm, 2),
                    round(b.yaw, 1),
                    round((b.shoulder - 0.018) * cm, 1),
                    round(b.knee * cm, 1),
                    round(b.waist * cm, 1),
                    round(b.crotch * cm, 1),
                    round(b.rise * cm, 1),
                ]
            )
            pictures = {
                v: data_uri(out / (key + "-" + v + ".png"))
                for v in ("front", "angle", "pose", "face", "shoes")
            }
            records.append(
                {
                    "name": p["name"],
                    "age": p["age"],
                    "height": cm,
                    "rise": round(b.rise * cm, 1),
                    "refs": p["refs"],
                    "id": key,
                    "style": b.style,
                    "gender": b.look["gender"],
                    "palette": b.colors,
                    "yaw": round(b.yaw),
                    "pictures": pictures,
                }
            )
    template = Path(__file__).with_name("cast_review.html").read_text()
    payload = json.dumps(records, ensure_ascii=False).replace("<", r"\u003c")
    (out / "index.html").write_text(
        template.replace("__CAST__", payload), encoding="utf8"
    )
