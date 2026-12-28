# SPDX-License-Identifier: GPL-3.0-or-later
"""Derive clickable plan footprints from orthogonal projections (no Voronoi assignment)."""

import json
from pathlib import Path

import numpy as np
import shapely as S
from shapely.geometry import Polygon, box

P = Path(__file__).resolve().parent
meta = json.loads((P / "objects.json").read_text(encoding="utf8"))
OBJECTS = {o["i"]: o for o in meta["objects"]}
TRIANGLES = np.memmap(P / "triangles.f32", mode="r", dtype="<f4").reshape(-1, 10)
if meta["geometry_sha256"] != "50e1a30f21e9d68299b2f3fc89acbf4492e0e50e7e0d8a71e07ede9666182931":
    raise RuntimeError(
        "Recheck the scene object names, layers and mesh positions before using another source model"
    )


def data(i, m=None):
    o = OBJECTS[i]
    d = TRIANGLES[o["start"] : o["start"] + o["n"]]
    if m is not None:
        d = d[np.isin(d[:, 9], m)]
    return d[:, :9].reshape(-1, 3, 3).astype("d")


def polygons(p):
    if p.is_empty:
        return
    if isinstance(p, Polygon):
        yield p
    elif hasattr(p, "geoms"):
        for a in p.geoms:
            yield from polygons(a)


def projection(a, minimum=0.006):
    D = a[:, 1, :2] - a[:, 0, :2]
    E = a[:, 2, :2] - a[:, 0, :2]
    footprint = np.abs(D[:, 0] * E[:, 1] - D[:, 1] * E[:, 0])
    xy = a[footprint > 2 * minimum, :, :2]
    return S.union_all(S.polygons(xy), grid_size=0.005)


def shape(*idx):
    return projection(np.concatenate([data(*i) if isinstance(i, tuple) else data(i) for i in idx]))


def rect(i, m=None):
    a = data(i, m).reshape(-1, 3)
    return S.minimum_rotated_rectangle(S.MultiPoint(a[:, :2]))


def shift(poly, r):
    return poly.buffer(r, join_style=2).buffer(-r, join_style=2)


def zones():
    out = []

    def add(place, poly, k=30, label=None, close=0.27, tol=0.13, minarea=3):
        if close:
            poly = shift(poly, close)
        poly = poly.simplify(tol, preserve_topology=True)
        for a in sorted(polygons(poly), key=lambda z: -z.area):
            if a.area < minarea:
                continue
            xy = np.asarray(a.exterior.coords)[:-1, :2].round(2).tolist()
            if not Polygon(xy).is_valid:
                xy = np.asarray(a.exterior.coords)[:-1, :2].round(3).tolist()
            z = dict(place=place, polygon=xy, priority=k)
            if label:
                z["label"] = label
            out.append(z)

    add("south-gate", shape(76, 77).convex_hull, 45)
    add("spring-plaza", shape(120), 7)
    add("dripping-wall", shape(71, 73), 45)
    add("east-gate", projection(data(6153)[(data(6153)[:, :, 0] > 180).all(1)]).convex_hull, 35)
    add("office", shape(314, 441, 442, 261, 312, 6756, 6789, 6796), 25, close=0.6)
    add("office", shape(311), 18, "行政楼西阶")
    add("clock-tower", shape(6703, 6715), 43)
    add("glass-tower", shape(6723, 6749, 6751).convex_hull, 45)
    add("zhongyun", shape(865, 450, 975, 983, 866), 42)
    add("xiwen", shape(1043, 1224, 1219), 42)
    add("zhongyun", shape(1256, 6373), 23, "教学楼西侧连楼")
    add("zhongyun", shape(6379, 6380), 17, "临湖敞廊与石阶")
    add("xiwen", shape(1273), 23, "希文楼至钱宁楼连廊")
    add("qianning", shape(1299, 1546), 40)
    add("dafu", shape(1554, 1646, 1650, 1651, 1657, 1663, 6507), 41)
    add("dafu", shape((6506, [0, 1, 2, 4, 5])), 20, "图书馆前阶", close=0.21)
    add("bell-plaza", shape(1667), 9)
    add("bell", rect(1668), 50)
    add("dorm-1", shape(1670, 1671, 1930), 40)
    add("dorm-2", shape(1943, 1944, 2154), 40)
    add("dorm-annex", shape(2161), 44)
    add("canteen", shape(2232, 2341, 2350, 6621), 37)
    add("staff-apartment", shape(2484), 41)
    add("heqin", shape(2536), 44)
    add("pool", shape(3159), 40)
    add("gym", shape(123, 257, 244, 253, 228, 231), 40)
    add("canopy", shape((3161, 0)), 40)
    add("stand", shape(3195, 3201, 3204, 3274).intersection(box(104.34, 69, 120, 169)), 41, close=1.3)
    add("stand", shape((3336, 1)), 90, "看台后南北通道", close=0, tol=0.028)
    add("track", shape((3369, 0), (3370, 0)), 25)
    add("track", shape((3384, 0)), 22, "投掷区")
    add("track", shape((3385, 0)), 21, "体育馆东助跑区")
    add("flag-plinth", shape(3391), 65)
    add("ball-courts", shape(3408), 38)
    add(
        "west-campus",
        shape(3411, 3504, 3623, 3626, 3628, 3842, 3845, 3846, 6911, 6897, 6946, 6949, 6982, 6983, 6988),
        26,
    )
    add("west-campus", shape(3850, 3909, 3913, 4144, 4276), 26)
    add("west-field", shape((4273, 0)), 35)
    add("music-hall", shape(4314, 4296, 6397, 6405, 6412, 6413, 6420, 6421), 40)
    add("droplet", rect(4322), 49)
    add("gazebo", shape(4325), 40)
    add("lake", shape((6247, 1)), 23, close=0.05, tol=0.19)
    add("bridge", shape(6254, 6255, 6260), 55, close=0.1, tol=0.08)
    add("bridge", shape(6261), 38, "桥头石径")
    add("lake-gallery", shape((6270, [0, 2])), 40)
    add("book-kiosk", shape(6629, 6630), 38)
    out.sort(key=lambda z: (-z["priority"], z["place"]))
    return out


if __name__ == "__main__":
    layers = zones()
    (P / "zones.json").write_text(
        json.dumps(layers, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    for z in layers:
        p = Polygon(z["polygon"])
        print(
            z["place"],
            z.get("label", ""),
            len(z["polygon"]),
            int(p.area),
            *[round(a, 1) for a in p.bounds],
            "" if p.is_valid else "invalid",
        )
