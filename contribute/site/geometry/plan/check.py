# SPDX-License-Identifier: GPL-3.0-or-later
"""Check geometry and text placement in a browser. No network required."""

import argparse
import base64
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import shapely as sh
from playwright.sync_api import sync_playwright
from shapely.geometry import LineString, Point, Polygon, box

ROOT = Path(__file__).resolve().parent
cli = argparse.ArgumentParser()
cli.add_argument("--zones", type=Path)
cli.add_argument("--screenshots", action="store_true")
cli.add_argument("--edge", action="store_true")
args = cli.parse_args()
meta = json.loads((ROOT / "meta.json").read_bytes())
samples = []
W, E, S, N = [meta[k] for k in ("west", "east", "south", "north")]
source = json.loads((ROOT / "plan-geometry.json").read_bytes())
assert source["source"] == meta["source"]
g = {k: sh.from_wkt(v) for k, v in source.items() if isinstance(v, str)}
assert box(W, S, E, N).covers(g["campus"])
for item in meta["files"]:
    b = (ROOT / item["file"]).read_bytes()
    assert len(b) == item["bytes"] and hashlib.sha256(b).hexdigest() == item["sha256"]
overview = (ROOT / "overview.svg").read_text(encoding="utf8")
ground = (ROOT / "ground.svg").read_text(encoding="utf8")
svg = ET.fromstring(overview)
assert "<text" not in ground and svg.attrib["viewBox"] == "0 0 1080 600"
assert (
    ground[ground.index("<defs>") : ground.index("</svg>")]
    == overview[overview.index("<defs>") : overview.index('<g id="labels">')]
)


def shell(key):
    d = svg.find(f'.//*[@id="{key}"]').attrib["d"]
    return Polygon(
        [tuple(map(float, c)) for c in re.findall(r"(-?[\d.]+) (-?[\d.]+)", d.split("Z", 1)[0])]
    )


def model(poly):
    return sh.affinity.affine_transform(poly, [0.5, 0, 0, -0.5, W, N])


projection = {}
for svg_id, geom in [
    ("site", "campus"),
    ("stand-passage", "stand-walk"),
    ("stand", "stand-canopy"),
    ("canopy", "canopy"),
    ("oval", "track"),
]:
    drawn = model(shell(svg_id))
    reference = Polygon(g[geom].exterior)
    error = reference.hausdorff_distance(drawn)
    assert error < 0.25, (geom, error)
    projection[geom] = round(error, 3)
drawn = model(shell("stand-passage"))
for y in [67.5, 95, 125, 150, 153, 155, 160, 163, 168, 170.5]:
    row = LineString([(95, y), (110, y)])
    ref = g["stand-walk"].intersection(row)
    now = drawn.intersection(row)
    samples.append(
        dict(
            y=y,
            modelWidth=round(ref.length, 3),
            mapWidth=round(now.length, 3),
            error=round(ref.hausdorff_distance(now), 3),
        )
    )
    assert abs(ref.length - 3.2) < 0.05 and ref.hausdorff_distance(now) < 0.1
anchors = meta["labels"]
assert len(anchors) == len({a["place"] for a in anchors})
aliases = {
    "south-gate": "gate",
    "east-gate": "side-gates",
    "stand": "stand-canopy",
    "west-campus": "west-sports",
    "music-hall": "music",
}
by_name = {a["place"]: a for a in anchors}
assert by_name["dorm-1"]["x"] < by_name["dorm-2"]["x"]
assert [by_name[name]["text"] for name in ["dorm-1", "dorm-2", "pool"]] == [
    "一公寓",
    "二公寓",
    "原游泳馆",
]
for item in anchors:
    key = item["place"]
    geom = g[aliases.get(key, key)]
    if key == "east-gate":
        geom = sh.union_all([q for q in geom.geoms if q.centroid.x > 0])
    point = Point(item["x"], item["y"])
    # Gate labels sit between their two piers. Halls of residence have inner courtyards.
    assert geom.convex_hull.covers(point) and g["campus"].covers(point), item
    node = svg.find(f'.//*[@id="mark-{key}"]')
    if node is None:
        nodes = [svg.find(f'.//*[@id="mark-{key}-{i}"]') for i in range(len(item["text"]))]
    else:
        nodes = [node]
    assert "".join(n.text for n in nodes) == item["text"]
    sx = sum(float(n.attrib["x"]) for n in nodes) / len(nodes)
    sy = sum(float(n.attrib["y"]) - 0.35 * float(n.attrib["font-size"]) for n in nodes) / len(nodes)
    assert abs(sx - 2 * (point.x - W)) < 0.06 and abs(sy - 2 * (N - point.y)) < 0.06
if args.zones:
    rows = json.loads(args.zones.read_bytes())
    if isinstance(rows, dict):
        rows = rows["zones"]
    zones = sorted(rows, key=lambda z: -z["priority"])
    for item in anchors:
        hit = next((z for z in zones if Polygon(z["polygon"]).covers(Point(item["x"], item["y"]))), {})
        assert hit.get("place") == item["place"], (item, hit.get("place"))
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge" if args.edge else None, headless=True)
    page = browser.new_page(viewport=dict(width=1080, height=600), device_scale_factor=1)
    page.route("**/*", lambda route: route.abort())
    page.set_content(
        "<!doctype html><style>body{margin:0}svg{display:block;width:100%;}</style>" + overview
    )
    page.evaluate("document.fonts.ready")
    metrics = page.locator("#labels > text").evaluate_all("""els => els.map(el=>{
      const {x,y,width,height}=el.getBBox();
      return [el.id.replace(/^mark-/,''),x,y,width,height,Number(el.getAttribute('font-size'))]
    })""")
    sizes = [320, 350, 390, 1080]
    actual = []
    for width in sizes:
        page.set_viewport_size(dict(width=width, height=round(width * 600 / 1080) + 2))
        shape = page.locator("svg").bounding_box()
        assert abs(shape["width"] - width) < 0.03 and abs(shape["height"] - width * 600 / 1080) < 0.03, (
            width,
            shape,
        )
        widths = page.locator("#labels > text").evaluate_all(
            'els=>els.map(e=>Math.abs(e.getScreenCTM().a)*Number(e.getAttribute("font-size")))'
        )
        actual.append(round(min(widths), 2))
    if args.screenshots:
        for name in ["overview", "ground"]:
            encoded = base64.b64encode((ROOT / f"{name}.svg").read_bytes()).decode("ascii")
            page.set_content(
                '<!doctype html><style>body{margin:0}img{display:block;width:100%;height:auto}</style><img src="data:image/svg+xml;base64,'
                + encoded
                + '">'
            )
            page.evaluate("document.images[0].decode()")
            for width in sizes if name == "overview" else [1080]:
                page.set_viewport_size(dict(width=width, height=round(width * 600 / 1080) + 2))
                page.locator("img").screenshot(path=ROOT / f"{name}-{width}.png")
    browser.close()
boxes = {}
for key, x, y, w, h, sz in metrics:
    if key not in {label["place"] for label in anchors}:
        key = key.rsplit("-", 1)[0]
    boxes.setdefault(key, []).append(box(x, y, x + w, y + h))
assert set(boxes) == {label["place"] for label in anchors}
gaps = []
for k, a in boxes.items():
    for label, b in boxes.items():
        if k < label:
            gaps.append((round(sh.union_all(a).distance(sh.union_all(b)), 2), k, label))
assert min(gaps)[0] > 8, "Label halos overlap"
print("smallest gaps in SVG units", sorted(gaps)[:6])
print("min font px at 320", min(row[-1] for row in metrics) * 320 / 1080)
report = dict(
    groundAndOverviewAligned=True,
    zonesMatched=len(anchors) if args.zones else None,
    source=meta["source"],
    passage=samples,
    screenWidths=sizes,
    minimumFontPx=actual,
    maxOutlineErrorMetres=projection,
    labelCount=len(anchors),
    minTextGapAfterHalo=round(min(gaps)[0] - 8, 2),
    gaps=sorted(gaps)[:6],
)
(ROOT / "checks.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8", newline="\n"
)
