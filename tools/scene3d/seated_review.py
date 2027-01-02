"""Package a self-contained comparison from the saved Blender stills."""

import argparse
from base64 import b64encode
from html import escape
from io import BytesIO
from pathlib import Path

from contract import STUDIO, read
from PIL import Image

LABELS = {
    "tea": "Nâng tách trà",
    "read": "Mở sách",
    "type": "Gõ phím",
    "sticks": "Gắp thức ăn",
}
PAGE = """<!doctype html>
<html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Easy Viet · Tư thế ngồi</title>
<style>
/*THEME*/
body.ev{max-width:var(--ev-max);padding:var(--ev-pad);margin:auto}
header,nav,summary,li{display:flex;align-items:center;justify-content:space-between;gap:9px;flex-wrap:wrap}
header{margin-bottom:var(--ev-pad)}
strong{font-size:20px;letter-spacing:-.05em}
strong span{font-weight:400;color:var(--ev-muted)}
h1{margin:var(--ev-pad) 0}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,248px),1fr));gap:var(--ev-gap);align-items:start}
article{overflow:hidden}
img{display:block;width:100%;height:auto}
img:hover{cursor:zoom-in}
dialog{padding:0;max-width:min(94vw,82vh,680px)}dialog img:hover{cursor:zoom-out}
details{padding:14px}summary{list-style:none;flex-wrap:nowrap}
summary::-webkit-details-marker{display:none}summary:after{content:'+';font-size:22px}details[open] summary:after{content:'−'}
b{font-size:18px}em{margin-left:auto;font-size:14px;font-style:normal}
ul{padding:0;margin:12px 0 0}li{font-size:var(--ev-small);border-top:1px solid var(--ev-cell);padding:5px 0}
@media(max-width:600px){nav{justify-content:flex-start;gap:6px}button{font-size:14px;padding:6px 9px}}
</style>
<body class="ev">
<header><strong>Easy Viet <span>Studio</span></strong><button id="theme"></button></header>
<header><h1>Tư thế ngồi</h1><nav aria-label="Lọc theo động tác">FILTERS</nav></header>
<main>SHOTS</main>
<footer>Chọn ảnh để xem lớn. Mở dấu + để đối chiếu số đo. Mỗi tệp Blender có 48 khung hình ở 24 fps.</footer>
<dialog aria-label="Ảnh phóng lớn"><img alt=""></dialog>
<script>
const mode=document.querySelector('#theme');
function theme(dark){
 document.body.dataset.theme=dark?'dark':'light';
 mode.textContent=dark?'Chế độ sáng':'Chế độ tối';
}
theme(matchMedia('(prefers-color-scheme: dark)').matches);
mode.onclick=()=>theme(document.body.dataset.theme!=='dark');
const buttons=document.querySelectorAll('nav button'),shots=document.querySelectorAll('article'),pop=document.querySelector('dialog');
for(const b of buttons)b.onclick=()=>{
 for(const other of buttons)other.setAttribute('aria-pressed',other===b);
 for(const shot of shots)shot.hidden=!!b.value&&shot.dataset.action!==b.value;
};
for(const img of document.querySelectorAll('article img')){
 img.onclick=()=>{pop.firstChild.src=img.src;pop.firstChild.alt=img.alt;pop.showModal()};
 img.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();img.click()}};
}
pop.onclick=()=>pop.close()
</script></html>"""


def review(folder):
    data = read(folder / "batch.json")
    fits = read(folder / "fits.json")
    people = {p["id"]: p for p in read(STUDIO / "people.json")}
    items = []
    for row in data["jobs"]:
        key = row["id"]
        action = row["action"]
        actor = people[row["actor"]]
        name = escape(actor["name"])
        station = data["stations"][row["station"]]
        fit = fits[key]
        buf = BytesIO()
        with Image.open(folder / (key + ".png")) as image:
            image.save(buf, "WEBP", quality=91)
        src = b64encode(buf.getvalue()).decode()
        stats = [
            ("Tuổi", actor["age"]),
            (
                "Bàn rộng × sâu × cao",
                " × ".join(str(round(x * 1000)) for x in station["table"]) + " mm",
            ),
            ("Mặt ghế", f"{station['chair'][2] * 1000:.0f} mm"),
            ("Đệm nâng", f"{fit['booster'] * 1000:.0f} mm"),
            ("Kê chân", f"{fit['footrest'] * 1000:.0f} mm"),
            ("Cách mép bàn", f"{row['at'][1] * 1000:.0f} mm"),
            ("Tệp", escape(key) + ".blend"),
        ]
        info = "".join(
            f"<li>{label}<span>{value}</span></li>" for label, value in stats
        )
        items.append(f"""<article data-action="{escape(action)}">
<img tabindex="0" role="button" width="640" height="640" alt="{name} · {LABELS[action]}" src="data:image/webp;base64,{src}">
<details><summary><b>{name}</b><small>{actor["heightCm"]} cm</small><em>{LABELS[action]}</em></summary><ul>{info}</ul></details></article>""")
    filters = "".join(
        f'<button value="{k}" aria-pressed="{str(not k).lower()}">{label}</button>'
        for k, label in {"": f"Tất cả ({len(items)})", **LABELS}.items()
        if not k or any(j["action"] == k for j in data["jobs"])
    )
    root = STUDIO.parents[2]
    theme = (root / "packages/ui/src/theme.css").read_text(encoding="utf8")
    controls = (root / "tools/studio/controls.css").read_text(encoding="utf8")
    (folder / "index.html").write_text(
        PAGE.replace("/*THEME*/", theme + controls)
        .replace("FILTERS", filters)
        .replace("SHOTS", "".join(items)),
        encoding="utf8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    review(parser.parse_args().folder)
