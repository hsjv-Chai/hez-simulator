"""Quick read-only integrity check for an unpacked model, standard Python 3.10+.
For a working copy under development use --content-only to skip file hashes.
"""
from pathlib import Path
import argparse
import ast
import base64
import gzip
import hashlib
import json
import re
import struct

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf8"))


def check_files():
    lines = (ROOT / "SHA256SUMS.txt").read_text(encoding="utf8").splitlines()
    for line in lines:
        expected, path = line.split("  ", 1)
        file = (ROOT / path).resolve()
        if not file.is_relative_to(ROOT):
            raise ValueError(path)
        h = hashlib.sha256()
        with file.open("rb") as src:
            for block in iter(lambda: src.read(1024 * 1024), b""):
                h.update(block)
        if expected != h.hexdigest():
            raise ValueError("File changed: " + path)
    print("Verified file checksums:", len(lines))


def check_content():
    for f in ROOT.rglob("*.md"):
        for url in re.findall(r"\]\(([^()]+)\)", f.read_text(encoding="utf8")):
            if not url.startswith(("https:", "http:")):
                assert (f.parent / url.split("#")[0]).exists(), (f, url)
    for src in (ROOT / "source").glob("*.py"):
        ast.parse(src.read_text(encoding="utf8"), str(src))
    f = (ROOT / "viewer" / "catalog.js").read_text(encoding="utf8")
    db = json.loads(f.split("window.SURVEY=")[1])
    print("Locations:", len(db["places"]) - 1, "Reference views:", len(db["views"]))
    assert len(db["places"]) == 24 and len(db["views"]) == 25
    assert len(db["flights"]) == 4 and sum(len(a["points"]) for a in db["flights"]) == 436
    for shot in db["views"].values():
        assert (ROOT / "viewer" / "frames" / shot["name"]).stat().st_size > 12000
    keys = {"plan"} | {s[0] for s in db["album"]} | set(db["views"]) | {"scan-" + k for k in db["scans"]}
    assert len(keys) == 54
    for key in keys:
        with (ROOT / "renders" / (key + ".png")).open("rb") as frame:
            data = frame.read(24)
            assert data[:8] == b"\x89PNG\r\n\x1a\n"
            w, h = struct.unpack(">II", data[16:])
            if key in db["views"]:
                assert (w, h) == (2304, 1215), key
            assert w >= 2304 and h >= 1200, key
        assert (ROOT / "viewer" / "thumbs" / (key + ".jpg")).is_file(), key
    single = (ROOT / "滨江校区·独立沙盘.html").read_bytes()
    assert b"viewer/frames/" not in single and b"data:image/jpeg;base64," not in single
    for js, glb in (("mesh", "滨江校区.glb"), ("district", "reference/街区环境.glb")):
        payload = (ROOT / "viewer" / (js + ".js")).read_bytes()
        assert payload in single, js
        embedded = gzip.decompress(base64.b64decode(payload.split(b'"')[1], validate=True))
        assert embedded == (ROOT / glb).read_bytes()
    for name in ["glTF", "glTF-district"]:
        issues = load("validation/" + name + ".json")["issues"]
        assert issues["numErrors"] == issues["numWarnings"] == 0
    project = load("validation/blender.json")
    assert project["checksOnSavedFile"] and len(project["scenes"]) == 5
    assert len(project["referenceStills"]) == 25 and not project["externalImages"]
    assert project["pointSamples"] == 2695674 and not project["flights"]["centreOrMajority"]
    assert not load("validation/ground.json")
    assert load("validation/glb-readback.json")["alphaLink"]
    assert load("validation/isolated-blend.json")["isolatedCopy"]
    print("Complete catalogue. Both portable models match both HTML viewers.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--content-only", action="store_true")
    args = parser.parse_args()
    if not args.content_only:
        check_files()
    check_content()
