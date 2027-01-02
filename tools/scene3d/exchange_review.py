"""Package a local review of the bakery take without publishing any assets."""

import argparse
from base64 import b64encode
from pathlib import Path
from shutil import copyfile
from zipfile import ZIP_DEFLATED, ZipFile

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parents[1] / "assets" / "reference" / "exchange-v1"


def package(out):
    files = ["exchange.mp4", "exchange.png", "grip.png"]
    for actor in ("vy", "minh"):
        old = actor + "-v6.png"
        if (PREVIOUS / old).resolve() != (out / old).resolve():
            copyfile(PREVIOUS / old, out / old)
        files.extend([old, actor + "-smile.png", actor + "-focus.png"])
    template = (HERE / "exchange_review.html").read_text(encoding="utf-8")
    (out / "index.html").write_text(template, encoding="utf-8")
    # Embed the review for opening outside the folder. Keep media files editable
    # and the player small in the zip.
    for name in files:
        kind = "video/mp4" if name.endswith(".mp4") else "image/png"
        data = b64encode((out / name).read_bytes()).decode("ascii")
        url = "data:" + kind + ";base64," + data
        for prefix in ('src="', 'href="', "'"):
            template = template.replace(prefix + name, prefix + url)
    out.with_suffix(".html").write_text(template, encoding="utf-8")
    with ZipFile(out.with_suffix(".zip"), "w", compression=ZIP_DEFLATED) as archive:
        for name in ["index.html", "exchange.blend", *files]:
            archive.write(out / name, out.name + "/" + name)
        archive.write(HERE / "EXCHANGE.md", out.name + "/README.md")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    package(parser.parse_args().out.resolve())
