# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the north-up vector plan for the campus photo picker. No raster sources are used."""

import hashlib
import json
from html import escape
from pathlib import Path

import shapely as sh
from shapely.affinity import translate
from shapely.geometry import Point, Polygon

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT / "plan-geometry.json").read_bytes())
G = {k: sh.from_wkt(v) for k, v in data.items() if isinstance(v, str)}
W, E, S, N = -249, 291, -19, 281


def xy(x, y):
    return 2 * (x - W), 2 * (N - y)


def fmt(x):
    if abs(x) < 0.049:
        return "0"
    return f"{x:.1f}".rstrip("0").rstrip(".")


def coords(line):
    return " ".join(fmt(u) + " " + fmt(v) for u, v in map(lambda p: xy(*p), line))


def polygons(g):
    if g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    return [o for m in getattr(g, "geoms", []) for o in polygons(m)]


def ring(r):
    return "M" + coords(r.coords[:-1]) + "Z"


def path(g, tol=0.15, minimum=0.25, hole=0.5):
    pieces = sorted(polygons(g), key=lambda p: (-p.area, *p.bounds))
    out = []
    for p in pieces:
        if p.area < minimum:
            continue
        r = p.simplify(tol)
        out.append(ring(r.exterior))
        for h in r.interiors:
            if Polygon(h).area >= hole:
                out.append(ring(h))
    return "".join(out)


def union(*pieces):
    return sh.union_all([G[g] if isinstance(g, str) else g for g in pieces], grid_size=0.01)


def many(s):
    return union(*s.split())


def el(tag, **attrs):
    return (
        "<"
        + tag
        + " "
        + " ".join(k.replace("_", "-") + '="' + str(v) + '"' for k, v in attrs.items() if v is not None)
        + "/>"
    )


def hash_file(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def save(name, s):
    (ROOT / name).write_text(s + "\n", encoding="utf8", newline="\n")


def draw(d, fill, pen=None, w=None, alpha=None, tag=None):
    if d:
        out.append(el("path", id=tag, d=d, fill=fill, stroke=pen, stroke_width=w, opacity=alpha))


def paint(g, fill, pen=None, w=None, alpha=None, tag=None, **kwargs):
    if isinstance(g, str):
        g = G[g]
    draw(path(g, **kwargs), fill, pen, w, alpha, tag)


def markings(key, color, width, alpha=1, tag=None):
    d = "".join("M" + coords(q.coords) for q in G[key].geoms)
    draw(d, "none", color, width, alpha, tag)


def text(s, u, v, size=34, ink="#203b4f", halo="white", stroke=8, weight=650, id=None, anchor="middle"):
    idattr = f' id="{id}"' if id else ""
    out.append(
        f'<text{idattr} x="{fmt(u)}" y="{fmt(v + 0.35 * size)}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{ink}" stroke="{halo}" stroke-width="{stroke}" paint-order="stroke fill">{escape(s)}</text>'
    )


def trees():
    # Preserve measured tree sites, skip conflicted crowns. Crown size and colour are map symbols.
    import random

    rng = random.Random(162)
    shades = ["#86bc92", "#79b797", "#6dad89", "#a2c58a", "#89bc7c", "#77b896"]
    keep = []
    exclude = union(
        all_roofs, many("spring lake canopy-base track west-field east-court stand-walk roads")
    ).buffer(0.4)
    sh.prepare(exclude)
    sh.prepare(G["campus"])
    layers = [[] for _ in shades]
    for x, y, r, name in sorted(data["tree-positions"], key=lambda p: (-p[2], p[0], p[1])):
        p = Point(x, y)
        if not G["campus"].contains(p) or exclude.contains(p):
            continue
        radius = min(max(1.3, r * 0.57), 3.6)
        if any((x - a) ** 2 + (y - b) ** 2 < (0.62 * (radius + c)) ** 2 for a, b, c in keep):
            continue
        keep.append((x, y, radius))
        layer = layers[rng.randrange(len(layers))]
        u, v = xy(x, y)
        layer.append((round(u), round(v), round(radius * 2)))

    def dots(items, dx=0, dy=0, dr=0):
        return "".join(
            f"M{u + r + dx + dr} {v + dy}a{r + dr} {r + dr} 0 1 0 {-2 * (r + dr)} 0a{r + dr} {r + dr} 0 1 0 {2 * (r + dr)} 0Z"
            for u, v, r in items
        )

    out.append('<g id="tree-crowns" fill-rule="nonzero">')
    draw(dots([p for layer in layers for p in layer], 2, 2, 0), "#557d68", alpha=0.18)
    for shade, layer in zip(shades, layers):
        draw(dots(layer), shade, "#689f77", 0.45)
    draw(dots([p for layer in layers for p in layer if p[2] > 4], -1, -1, -2), "#dcf3bc", alpha=0.22)
    out.append("</g>")
    return len(keep)


def include(id, shape):
    out.append(
        '<defs><clipPath id="'
        + id
        + '"><path clip-rule="evenodd" d="'
        + path(shape)
        + '"/></clipPath></defs><g clip-path="url(#'
        + id
        + ')">'
    )


def close():
    out.append("</g>")


def sports():
    paint("sector", "#9bcba1", "#82b492", 1)
    paint("run-up", "#83bfa8", "#f0f6ef", 1)
    paint("flag", "#edf4f3", "#768d95", 1.3)
    paint("track", "#dd8065", "#bd624e", 1.7, tag="oval", tol=0.08, hole=12)
    # Extracted strip centre lines keep all eight lanes, both mini-pitches and six courts.
    markings("lanes", "#fff0dc", 0.86, 0.92, "track-lanes")
    markings("finish-lines", "#fff4e0", 0.88)
    paint("lawn", "#97c986", "#fff9e9", 1.4, tol=0.07)
    paint("stripes", "#7cb985", tol=0.11)
    markings("training-lines", "#ffe7a8", 1.1)
    markings("throw-lines", "#f2fced", 1.28)
    paint("goals", "#fffff6", "#618b8c", 1.2)
    paint("west-field", "#92c59b", "#6ea889", 1.6)
    markings("west-field-lines", "#f4fff0", 1.55)
    paint("east-court", "#df9680", "#be7868", 1.6)
    paint("east-court-green", "#69ada2", "#effff8", 1.25)
    markings("east-court-lines", "#e8fff5", 1.2)
    paint("blue-court", "#82b4bd", "#609399", 1.2)
    paint("canopy-base", "#a8c7bd", "#7faaa6", 1.5)
    paint("canopy-courts", "#70b6ae", "#f5fff6", 1.4)
    paint("canopy-hoops", "#efc2a1", tol=0.1)
    markings("canopy-lines", "#f9fff5", 1.12)
    paint("canopy", "url(#sail)", "#769ea0", 1.65, 0.73, tag="canopy", tol=0.19)
    paint("canopy-frames", "#749a9c", "#6d9798", 1.1, 0.7, tol=0.08)
    paint("stand-canopy", "url(#steel)", "#698698", 1.6, tag="stand", tol=0.11)
    paint("stand-steps", "#c9d5df", "#eff7ff", 1.25, 0.83)
    paint("stand-hall", "#8c9ead", "#657c91", 1.3)
    paint("stand-edges", "#748d9f", tol=0.005, minimum=0.03)
    paint("stand-walk", "#fffcf1", "#728996", 1.16, tag="stand-passage", tol=0.005)


def roof(g, color="#f6eee3", stroke="#a39084", weight=1.6, lift=0, opaque=True):
    if isinstance(g, str):
        g = G[g]
    if lift:
        paint(translate(g, 0.36 * lift, -0.6 * lift), "#48606a", alpha=0.17)
    paint(g, color, stroke, weight, tol=0.18)
    if opaque and g.area > 60:
        paint(
            g.buffer(-0.82, join_style="mitre", mitre_limit=2),
            "none",
            "#fffef5",
            1.55,
            0.8,
            tol=0.2,
            minimum=2.4,
        )


def building():
    paint(translate(all_roofs, 1.7, -2.6), "#486170", alpha=0.21, tol=0.26, tag="cast-shadow")
    paint(translate(all_roofs, 0.53, -0.89), "#67798a", alpha=0.45, tol=0.24)
    # Grey and pale glass west wing, then the red brick group.
    for key in [
        "west-bridge",
        "west-wings",
        "west-south",
        "west-sports",
        "west-tower",
        "west-gate",
        "west-gazebo",
    ]:
        roof(key, "#d5dfe6", "#8d9eac")
    roof("west-sports-roof", "url(#metal)", "#839cb2", 1.2)
    roof("west-arch", "url(#glass)", "#84a4b5", 1.1)
    roof("service", "#d5dedc", "#a2b1b0", 1)
    for k in (
        "west-link",
        "north-link",
        "lake-gallery",
        "music-wing",
        "gym-stage",
        "dorm-annex",
        "staff",
    ):
        roof(k, "#e1e4db", "#9ea59c", 1.55)
    roof("gate", "#f9ecde", "#a2705e")
    roof("side-gates", "#f9ecde", "#a2705e")
    for k in ["office", "zhongyun", "xiwen", "qianning", "dafu", "canteen", "dorm-1", "dorm-2", "heqin"]:
        roof(k, "#f4e3d1", "#a97055", 1.85, lift=1)
        paint(k + "-roof", "#dfa37f", "#c18061", 0.85, tol=0.22)
    for k in ["book-kiosk", "clock-tower", "gazebo"]:
        roof(k, "#c69678", "#8a6b58", 1.55, lift=1.5)
    roof("glass-tower", "url(#glass)", "#6b8c9e", 1.45, lift=2)
    roof("heqin-plant", "#f1f1e9", "#b7ae9e", 1.3, lift=1.8)
    paint("heqin-solar", "#8faebb", "#7295aa", 0.9, tol=0.22)
    roof("music", "url(#slate)", "#7f99a3", 1.75, lift=1.7)
    roof("pool", "#e4edf0", "#84a4b5", 1.4)
    roof("pool-roof", "url(#metal)", "#7798aa", 1.6)
    paint("pool-skylights", "#87a9bc", "#7198af", 0.8, tol=0.22)
    roof("gym", "#e6eaef", "#8399b0", 1.7)
    roof("gym-crown", "url(#metal)", "#92aabb", 1.1)
    paint("gym-trim", "#f5fcfe", "#fcfeff", 0.7)
    u, v = xy(*G["bell"].centroid.coords[0])
    out.append(el("circle", cx=fmt(u), cy=fmt(v), r=5, fill="#bb8567", stroke="#fffaf1", stroke_width=2))


def labels():
    def label(k, s, x, y, size=34, ink="#19364c", vertical=False):
        u, v = xy(x, y)
        label_records.append(dict(place=k, text=s, x=x, y=y))
        if vertical:
            for j, c in enumerate(s):
                text(
                    c,
                    u,
                    v + (j - (len(s) - 1) / 2) * size * 1.01,
                    size,
                    ink,
                    stroke=8,
                    weight=680,
                    id="mark-" + k + "-" + str(j),
                )
        else:
            text(s, u, v, size, ink, stroke=8, weight=680, id="mark-" + k)

    out.append('<g id="labels">')
    label("west-campus", "西区", -213, 108, 36)
    label("canteen", "食堂", -108, 196, 34)
    label("dorm-1", "一公寓", -43, 210, 32)
    label("dorm-2", "二公寓", 16, 212, 32)
    label("pool", "原游泳馆", 73, 210, 30, vertical=True)
    label("heqin", "鹤琴书院", 142, 221, 32)
    label("east-gate", "东门", 201, 221, 32)
    label("music-hall", "音乐厅", -110, 128, 33)
    label("qianning", "钱宁楼", -53, 154, 32)
    label("dafu", "图书馆", 5, 163, 32)
    label("xiwen", "希文楼", 3, 119, 32)
    label("zhongyun", "仲云楼", 3, 86, 32)
    label("office", "行政楼", -87, 52, 32)
    label("canopy", "篮球场", 81, 119, 31, vertical=True)
    label("stand", "看台", 113, 119, 31, vertical=True)
    label("track", "田径场", 167, 112, 36)
    label("gym", "体育馆", 74, 47, 33)
    label("south-gate", "南门", 3, 19, 35)
    close()
    out.append('<g id="north">')
    draw("M1026 52L1043 99L1026 91L1009 99Z", "#2b485b", "#2b485b", 2.5)
    draw("M1026 58V89L1039 95Z", "#f8fafb")
    text("北", 1026, 29, 28, stroke=4)
    close()
    out.append('<g id="scale">')
    draw("M118 554v12h100v-12M168 557v9", "none", "#45606c", 3.4)
    text("50 m", 64, 559, 27, "#405863", stroke=5, weight=600)
    close()


def header(title, desc):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 600" role="img" aria-labelledby="title desc" preserveAspectRatio="xMidYMid meet" fill-rule="evenodd" stroke-linejoin="round" stroke-linecap="round" font-family="PingFang SC,Microsoft YaHei,Noto Sans CJK SC,Noto Sans SC,sans-serif">
<title id="title">{title}</title><desc id="desc">{desc}</desc>
<metadata>杭州二中滨江校区联合校正版 · hez-simulator and HZ2-Binjiang contributors. OpenFreeMap · © OpenMapTiles · © OpenStreetMap contributors (ODbL 1.0). Adapted CC BY 4.0 exterior work. See meta.json.</metadata>"""


def gradient(key, colors, vertical=False):
    attr = ' x1="0" y1="0" x2="0" y2="1"' if vertical else ""
    out.append(
        f'<linearGradient id="{key}"{attr}>'
        + "".join(
            f'<stop offset="{round(i / (len(colors) - 1), 3)}" stop-color="{c}"/>'
            for i, c in enumerate(colors)
        )
        + "</linearGradient>"
    )


all_roofs = many(
    "west-link north-link lake-gallery music-wing music gym-stage gym dorm-annex staff office zhongyun xiwen qianning dafu canteen dorm-1 dorm-2 heqin pool west-bridge west-wings west-south west-sports west-tower west-gate west-gazebo west-arch book-kiosk clock-tower glass-tower gazebo gate side-gates service"
)
out = []
out.append("<defs>")
gradient("sail", ["#c7dce2", "#f1f6f3", "#a7c3cc"])
gradient("steel", ["#92aeba", "#dce8f0", "#9db1c6"])
gradient("metal", ["#99b3c3", "#d4e0ec", "#e7edf2", "#b6cad7", "#96afbe"])
gradient("glass", ["#6fa6b4", "#d4eaea", "#a0c7ce"])
gradient("slate", ["#d8e2eb", "#bed0dc", "#a4bac7"], vertical=True)
gradient("shore", ["#68b7c9", "#92ced7"], vertical=True)
out.append("</defs>")
out.append('<rect width="1080" height="600" fill="#eff4f3"/>')
paint(translate(G["campus"], 0.5, -1.5), "#45686d", alpha=0.11, tol=0.07)
paint("campus", "#cde3c8", "#83ab94", 2.1, tol=0.07, tag="site")
include("campus-clip", G["campus"])
paint("pave", "#e7e5d8", tol=0.36, minimum=2, hole=2)
paint("south", "#f0e6d5", "#cfcbb9", 1.3)
paint("west-courtyard", "#ebe9e0")
paint("curbs", "#f7f7ed", "#e1e3d7", 1, tol=0.32)
paint("roads", "#fffef9", "#cdd8ca", 1.4, tol=0.28, minimum=0.9)
paint("paths", "#faf9ed", tol=0.25, minimum=0.8)
paint("lake-walk", "#efede4", tol=0.22)
paint("gardens", "#a2c79b", tol=0.28)
paint("office-platform", "#e1dacf", "#cec9bd", 1, tol=0.29)
paint("dafu-steps", "#d6dad4", "#bdcbc2", 1)
paint("music-steps", "#e9d7c7")
paint("lake", "url(#shore)", "#4a9ab1", 1.8, tol=0.16)
paint("spring", "#64b6c8", "#468fa7", 1.6)
paint("cascade", "#74bfce", "#53a4b7", 1.25)
paint(G["bridge"].buffer(0.26, join_style="mitre"), "#fffdf2", "#698e96", 1.1)
sports()
tree_count = trees()
building()
close()
paint("campus", "none", "#799e8c", 2.4, tol=0.07)
label_records = []
save(
    "ground.svg", header("杭州二中滨江校区", "俯视位置图，北朝上。") + "\n" + "\n".join(out) + "\n</svg>"
)
labels()
save(
    "overview.svg",
    header(
        "杭州二中滨江校区 · 俯视选点",
        "北朝上，南门在下方，东门在右上方。按联合校正版的室外场地和屋盖重绘。",
    )
    + "\n"
    + "\n".join(out)
    + "\n</svg>",
)
meta = dict(
    west=W,
    east=E,
    south=S,
    north=N,
    labels=label_records,
    viewBox=[0, 0, 1080, 600],
    meterToSvg=[[2, 0, -2 * W], [0, -2, 2 * N], [0, 0, 1]],
    source=data["source"],
    attribution="联合模型 hez-simulator、HZ2-Binjiang contributors（室外原作 CC BY 4.0）。OpenFreeMap · © OpenMapTiles · © OpenStreetMap contributors（ODbL 1.0）。",
    changes="按现况联合模型场景 01 在原生世界坐标投影，重新组织草坪、道路、树冠、屋面、球场线和地名。北朝上。浅色屋顶和层次投影为导览符号，树冠和场线宽度作概括。看台后通道按地面投影标明。",
    trees=tree_count,
    sources=[
        "https://github.com/hsjv-Chai/hez-simulator/tree/3286376163dd06d42f11901ac93fb1a422b0bab2/Campus-Interior/public/geometry",
        "https://github.com/Loughshinny102/HZ2-Binjiang",
        "https://creativecommons.org/licenses/by/4.0/",
        "https://openfreemap.org/",
        "https://openmaptiles.org/",
        "https://www.openstreetmap.org/copyright",
        "https://opendatacommons.org/licenses/odbl/1-0/",
    ],
    files=[
        dict(file=f, bytes=(ROOT / f).stat().st_size, sha256=hash_file(f))
        for f in ["overview.svg", "ground.svg"]
    ],
)
save("meta.json", json.dumps(meta, ensure_ascii=False, indent=2))
print(tree_count, "trees,", len(label_records), "labels,", meta["files"])
