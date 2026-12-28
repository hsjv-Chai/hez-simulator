# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate a picker export without Blender or the temporary extraction cache."""

import json
import re
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import shapely as S

P = Path(__file__).resolve().parent
src = P / "outdoor.json"
places = Path(sys.argv[1]) if len(sys.argv) > 1 else P / "../../lib/places.json"
ids = {r["id"] for r in json.loads(places.read_text(encoding="utf-8-sig"))}
model = json.loads(src.read_bytes())
groups = model["groups"]
zones = model["zones"]
assert zones == json.loads((P / "zones.json").read_bytes())
assert all(x["priority"] >= y["priority"] for x, y in zip(zones, zones[1:]))
assert {z["place"] for z in zones} == ids - {"food-plaza"}
assert {g["place"] for g in groups} == (ids - {"food-plaza"}) | {""}
assert len({(g["place"], g["part"], g["color"], g.get("decor", False)) for g in groups}) == len(groups)
assert all(set(z) <= set(("place", "polygon", "label", "priority")) for z in zones)
features = []
for z in zones:
    p = S.Polygon(z["polygon"])
    assert p.is_valid and not p.is_empty and p.area > 0 and S.box(-249, -19, 291, 281).covers(p)
    features.append((p, z))
for g in groups:
    assert set(g) <= set(("place", "part", "color", "xyz", "decor"))
    assert len(g["xyz"]) > 0 and len(g["xyz"]) % 9 == 0
    t = np.asarray(g["xyz"]).reshape(-1, 3, 3)
    assert np.isfinite(t).all() and (t.round(3) == t).all()
    assert re.fullmatch("#[0-9a-f]{6}", g["color"])
    assert g["part"].strip() and len(g["part"]) <= 18
    area2 = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    assert area2.min() > 1.0e-5
    if g.get("decor"):
        assert g["place"] == "" and g["part"] in ["树冠", "树干"]
    g["xyz"] = t
verts = np.concatenate([g["xyz"] for g in groups]).reshape(-1, 3)
assert (verts.min(0) >= [-249, -19, -2]).all() and (verts.max(0) <= [291, 281, 60]).all()
assert len(verts) // 3 <= 140000


def locate(x, y):
    return next(
        ((z["place"], z.get("label", "")) for p, z in features if p.covers(S.Point(x, y))), ("", "")
    )


tests = [
    (2.5, 87.3, "zhongyun"),
    (2.4, 119.1, "xiwen"),
    (-50, 154, "qianning"),
    (-7, 146, "dafu"),
    (0, 130, "bell-plaza"),
    (-40, 208, "dorm-1"),
    (18, 210, "dorm-2"),
    (40, 191, "dorm-annex"),
    (73, 213, "pool"),
    (76, 45, "gym"),
    (145, 225, "heqin"),
    (112, 109, "stand"),
    (-61.14, 116.09, "bridge"),
    (-66.57, 113.72, "lake"),
    (99.8, 123, "canopy"),
    (88.5, 121.1, "canopy"),
    (124, 124, "track"),
    (236, 86, "track"),
    (-155, 95, "west-campus"),
    (39.5, 115, ""),
    (99, 175, ""),
    (-24, 100, ""),
    (264, 110, ""),
    (8, 185, ""),
    (-94.1, 232.15, ""),
    (50, 160, ""),
]
for x, y, place in tests:
    assert locate(x, y)[0] == place, (x, y, place, locate(x, y))
assert locate(-7, 146) == ("dafu", "图书馆前阶")
assert locate(236, 86) == ("track", "投掷区")


def ray_data(groups):
    t = np.concatenate([g["xyz"] for g in groups if not g.get("decor")])
    names = sum(([(g["place"], g["part"])] * len(g["xyz"]) for g in groups if not g.get("decor")), [])
    p = t[:, 0, :2]
    u = t[:, 1, :2] - p
    v = t[:, 2, :2] - p
    det = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    lo = t[:, :, :2].min(1)
    hi = t[:, :, :2].max(1)

    def hit(x, y):
        ix = np.where(
            (lo[:, 0] < x)
            & (lo[:, 1] < y)
            & (hi[:, 0] > x)
            & (hi[:, 1] > y)
            & (np.abs(det) > 0.0000001)
        )[0]
        w = np.array([x, y]) - p[ix]
        a = (w[:, 0] * v[ix, 1] - w[:, 1] * v[ix, 0]) / det[ix]
        b = (u[ix, 0] * w[:, 1] - u[ix, 1] * w[:, 0]) / det[ix]
        ok = (a >= -1e-6) & (b >= -1e-6) & (a + b <= 1 + 1e-6)
        js = ix[ok]
        z = t[js, :, 2]
        a = a[ok]
        b = b[ok]
        zz = z[:, 0] + a * (z[:, 1] - z[:, 0]) + b * (z[:, 2] - z[:, 0])
        return sorted([(round(float(r), 4), *names[int(i)]) for r, i in zip(zz, js)], reverse=True)

    return hit


hit = ray_data(groups)
heights = [
    (2.5, 87.3, "zhongyun", 17, 22),
    (2.4, 119.1, "xiwen", 17, 22),
    (-50, 154, "qianning", 18, 25),
    (-40, 208, "dorm-1", 17, 27),
    (18, 210, "dorm-2", 17, 28),
    (40, 191, "dorm-annex", 15, 19),
    (73, 213, "pool", 11, 14),
    (76, 45, "gym", 18, 22),
    (145, 225, "heqin", 45, 53),
    (112, 109, "stand", 13, 16),
    (-61.14, 116.09, "bridge", 1, 2.8),
    (-66.57, 113.72, "lake", 0.075, 0.085),
    (88.5, 121.1, "canopy", 13, 17),
    (150.79, 112.85, "track", 0.14, 0.155),
]
for x, y, p, lo, hi in heights:
    layer = hit(x, y)[0]
    assert layer[1] == p and lo < layer[0] < hi, (x, y, p, layer)
path = next(p for p, z in features if z.get("label") == "看台后南北通道")
samples = 0
for y in np.arange(67.76, 170.65, 0.8):
    section = path.intersection(S.LineString([(96, y), (112, y)]))
    assert abs(section.length - 3.2) < 0.02
    for x in section.centroid.x + np.array([-1.44, 0, 1.44]):
        label = locate(x, y)
        assert label == ("stand", "看台后南北通道")
        layers = hit(x, y)
        assert any(r[2] == label[1] and 0.01 < r[0] < 0.15 for r in layers)
        assert not any(0.16 < r[0] < 2.6 for r in layers)
        samples += 1
print(
    "OK",
    len(groups),
    "groups",
    len(verts) // 3,
    "triangles",
    len(zones),
    "zones",
    len(ids) - 1,
    "place IDs",
)
print("bounds", verts.min(0), verts.max(0))
print("map probes", len(tests), "vertical probes", len(heights), "walkway profiles", samples)
print("SHA-256", sha256(src.read_bytes()).hexdigest())
