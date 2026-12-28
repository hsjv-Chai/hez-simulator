# SPDX-License-Identifier: GPL-3.0-or-later
"""Project selected outdoor meshes in their own world coordinates. Requires Shapely >=2.1, numpy."""

import hashlib
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import shapely as sh
from shapely.geometry import Polygon, box

ROOT = Path(__file__).resolve().parent
source_index = json.loads((ROOT / "plan-index.json").read_bytes())
triangles = np.load(ROOT / "plan.npz", allow_pickle=False)
objects = {ob["id"]: ob for ob in source_index["objects"]}
used_ids = set()


def merge(*parts):
    return sh.union_all(parts, grid_size=0.01)


def polygons(g):
    if g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    if not hasattr(g, "geoms"):
        return []
    return [p for piece in g.geoms for p in polygons(piece)]


def solid(g, area=0.05, hole=0.06):
    return merge(
        *(
            Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area >= hole])
            for p in polygons(g)
            if p.area >= area
        )
    )


@lru_cache(maxsize=80)
def load(i):
    used_ids.add(i)
    return triangles[str(i)]


def mesh(i, mat=None, z=-0.4, up=True, size=0.003):
    a = load(i)
    mask = a[:, [2, 5, 8]].max(1) >= z * 1000
    if up:
        mask &= a[:, 10] > 0
    if mat is not None:
        mask &= np.isin(a[:, 9], mat)
    xyz = a[mask, :9].reshape(-1, 3, 3).astype("f8") * 0.001
    if not xyz.size:
        return Polygon()
    t = sh.polygons(xyz[:, :, :2])
    t = t[sh.area(t) >= size]
    if not t.size:
        return Polygon()
    surface = sh.union_all(t, grid_size=0.003)
    return solid(surface, area=0.006, hole=0.008)


def f(*spec):
    return merge(*(mesh(*s) if isinstance(s, tuple) else mesh(s) for s in spec))


layers = {}


def make(k, *s, seal=0, tol=0.03):
    if len(s) == 1 and hasattr(s[0], "area"):
        g = s[0]
    else:
        g = f(*s)
    if seal:
        g = g.buffer(seal, join_style="mitre", mitre_limit=2).buffer(
            -seal, join_style="mitre", mitre_limit=2
        )
    g = sh.force_2d(sh.make_valid(g.simplify(tol)))
    if g.area <= 0.05:
        raise ValueError(f"no geometry for {k} {s}")
    print(
        k, len(polygons(g)), int(g.area), " ".join(f"{c:g}" for c in np.round(g.bounds, 1)), flush=True
    )
    layers[k] = g


def strokes(name, i, material, threshold=0.7, tol=0.06):
    """Use the middle of each strip of paint, preserving the model's markings."""
    a = load(i)
    t = a[(a[:, 9] == material) & (a[:, 10] == 1), :9].reshape(-1, 3, 3)[:, :, :2]
    start = np.roll(t, 1, axis=1)
    edges = np.linalg.norm(start - t, axis=2)
    paired = {}
    strokes = []
    for index, lo in enumerate(edges.argmin(1)):
        # Adjacent triangles share a diagonal, not necessarily their longest edge.
        candidates = [
            tuple(sorted((tuple(start[index, hi]), tuple(t[index, hi])))) for hi in range(3) if hi != lo
        ]
        center = (start[index, lo] + t[index, lo]) * 0.0005
        match = next((edge for edge in candidates if edge in paired), None)
        if match:
            previous, keys = paired[match]
            strokes.append([previous, center])
            for key in keys:
                paired.pop(key, None)
        else:
            for key in candidates:
                paired[key] = (center, candidates)
    lines = sh.line_merge(sh.multilinestrings(sh.linestrings(strokes)))
    parts = sorted(
        [p.simplify(tol) for p in getattr(lines, "geoms", [lines]) if p.length > threshold],
        key=lambda line: (-line.length, *line.bounds),
    )
    if not parts:
        raise ValueError(f"No strips for {name}")
    layers[name] = sh.multilinestrings(parts)
    print(name, len(parts), "painted lines", round(layers[name].length, 1), "m", flush=True)


make("campus", (4327, 0))
make("pave", (4329, 0), (4331, 1), (4331, 2), (120, 0), seal=0.3, tol=0.18)
make("roads", (4328, 0), (3385, 2), seal=0.14, tol=0.1)
make("curbs", (4328, 1), (4328, 4), seal=0.33, tol=0.16)
make("paths", (4329, 1), (6266, 0), (6267, [1, 4, 5]), (6481, 3), seal=0.26, tol=0.16)
make("south", (120, 0))
make("spring", (67, 2))
make("cascade", (71, 4))
make("gardens", (4332, 0), (6438, 3), (6523, 0), (6989, 1), seal=0.28)
make("lake", (6247, 1), tol=0.07)
make("bridge", 6254, 6255, 6260, seal=0.18)
make("lake-walk", (6261, [1, 3]), (6379, [0, 2]), seal=0.17, tol=0.12)
make("west-hall-court", (3842, 2))
make("west-field", (4273, 0))
strokes("west-field-lines", 4273, 1)
make("blue-court", (3626, 0))
make("east-court", (3408, 0))
make("east-court-green", (3408, 1))
strokes("east-court-lines", 3408, 2)
make("track", (3369, 0), tol=0.07)
strokes("lanes", 3369, 3, threshold=0.65, tol=0.09)
strokes("finish-lines", 3387, 0)
strokes("training-lines", 3374, 0)
strokes("throw-lines", 3384, 3)
make(
    "goals",
    merge(
        *(
            box(*objects[i]["low"][:2], *objects[i]["high"][:2])
            for i in [3372, 3373, 3375, 3376, 3377, 3378]
        )
    ),
)
used_ids.update([3372, 3373, 3375, 3376, 3377, 3378])
make("lawn", (3370, 0), tol=0.07)
make("stripes", (3370, 1), tol=0.07)
make("sector", (3384, 0))
make("run-up", (3385, 0), (4331, 3))
make("flag", (3391, None, 0.34))
make("canopy-base", (3161, 0))
make("canopy", (3175, 0), tol=0.09)
make("canopy-frames", (3177, 0, 9.0), seal=0.25, tol=0.13)
make("canopy-courts", (3161, 1))
make("canopy-hoops", (3161, 3))
strokes("canopy-lines", 3161, 2, tol=0.1)
make("stand-canopy", (3274, 1))
make("stand-steps", (3310, 0), seal=0.1)
make("stand-walk", (3336, 1))
make("stand-edges", 3336)
make("stand-hall", (3302, 0), seal=0.2)
make("gym-stage", (231, [11, 12, 15], 3.0), (244, 8, 5.0), (252, [0, 2], 6.0), seal=0.32)
make("gym", (240, 1, 14.0), (257, 0, 15.0), seal=0.14)
make("gym-crown", (257, 0, 15.0))
make("gym-trim", (258, 0, 15.0), tol=0.13)
make("gate", (77, [1, 5, 6], 2.8), seal=0.25)
make("side-gates", (6153, [0, 1, 5], 3.0), seal=0.2)
make("office-platform", (6796, 0), seal=0.24, tol=0.2)
make(
    "office",
    (441, [2, 3, 6, 7], 12.0),
    (442, 1, 12.0),
    (6785, 0, 15.0),
    (6786, 0, 16.0),
    (6788, 0, 16.0),
    (6791, [0, 1], 15.0),
    (6756, [0, 8, 9], 15.0),
    seal=0.2,
)
make("office-roof", (441, 5, 12.0), (6786, 2, 15.0), (6788, 2, 15.0), seal=0.24, tol=0.18)
make("clock-tower", (6703, [7, 8], 19.0))
make("glass-tower", (6749, 0, 24.0), (6753, [0, 1, 2], 28.0), seal=0.21)
make(
    "zhongyun",
    (865, 0, 14.0),
    (864, [0, 6, 8], 14.0),
    (975, [0, 1, 5], 13.0),
    (982, 0, 17.0),
    (981, 0, 17.0),
    seal=0.22,
)
make("zhongyun-roof", (864, 6, 14.0), (981, 0, 17.0), seal=0.2)
make("xiwen", (1224, [3, 5], 17.0), (1219, [0, 1, 5], 13.0), (1043, 0, 13.0), seal=0.18)
make("xiwen-roof", (1224, 7, 17.0), seal=0.2)
make("west-link", (1256, 6, 16.0), (6373, 6, 15.0), seal=0.23)
make("north-link", (1273, 5, 17.0), seal=0.14)
make("qianning", (1546, [0, 1, 5, 7], 9.0), seal=0.18)
make("qianning-roof", (1546, 7, 14.0), seal=0.2)
make(
    "dafu",
    (1554, [0, 2, 3], 11.0),
    (1650, 1, 12.0),
    (1657, [0, 1, 2], 13.0),
    (6507, [0, 1, 2, 3], 9.0),
    seal=0.23,
)
make("dafu-roof", (1663, 0, 15.0), seal=0.38)
make("dafu-steps", (6506, [4, 5]), seal=0.46)
make("bell", (1668, None, 1.0), seal=0.4)
make("lake-gallery", (6270, 2), (6274, 2), seal=0.32)
make("gazebo", (4325, [2, 3], 2.5), seal=0.23)
make("music-wing", (4296, 1, 4.0), (6421, 2, 2.0), seal=0.14)
make("music", (4317, 0, 9.0), seal=0.2)
make("music-steps", (6423, 0), (6424, 0), seal=0.23)
make("canteen", (2232, 2, 9.0), (2341, [0, 1], 8.0), seal=0.36)
make("canteen-roof", (2341, 1, 8.0), seal=0.3)
make("dorm-1", (1670, [0, 2], 16.0), (1930, [0, 3], 18.0), (1671, 4, 18.0), seal=0.3)
make("dorm-1-roof", (1930, 3, 19.0), seal=0.36)
make(
    "dorm-2", (1943, [0, 2], 16.0), (2154, [0, 3], 18.0), (2227, 0, 19.0), (2226, [2, 4], 20.0), seal=0.3
)
make("dorm-2-roof", (2154, 3, 19.0), (2227, 0, 19.0), seal=0.38)
make("dorm-annex", (2161, 1, 14.0))
make("staff", (2448, 0, 17.0), (2484, 0, 14.0), seal=0.22)
make("service", (2485, [5, 7]), (2486, 5), (2487, 5), seal=0.1)
make("book-kiosk", (6629, 0, 2.0))
make("pool", (3159, 8, 5.0), (3155, 0, 11.0), seal=0.25)
make("pool-roof", (3155, 0, 11.0))
make("pool-skylights", (3156, [0, 1], 11.0), seal=0.22)
make("heqin", (3075, [0, 5], 43.0), (2536, [2, 5], 7.0), seal=0.25)
make("heqin-roof", (3075, 5, 43.0), seal=0.24)
make("heqin-plant", (3121, 1, 48.0), seal=0.3)
make("heqin-solar", (3122, 1, 48.0), seal=0.27)
make("west-bridge", (3623, 5, 4.0), (3626, 1, 4.0), seal=0.2)
make("west-sports", (3850, [2, 7, 10], 5.0), seal=0.32)
make("west-sports-roof", (3850, 10, 5.0), seal=0.18)
make("west-wings", (3913, 2, 9.0), (4144, 2, 9.0), (3504, 2, 8.0), (3411, 2, 8.0), seal=0.26)
make(
    "west-south",
    (3628, 2, 8.0),
    (6946, [0, 2, 9], 9.0),
    (6949, 14, 10.0),
    (6897, [0, 2], 13.0),
    (6983, [0, 1], 9.0),
    seal=0.26,
)
make("west-arch", (3845, [2, 3, 4], 14.0), seal=0.28)
make("west-courtyard", (6988, [0, 4]), (3842, [0, 1]), (3846, 0), seal=0.22)
make("west-gate", (4276, 2, 3.0), (6982, 3, 3.0), seal=0.25)
make("west-tower", 6909, seal=0.18)
make("west-gazebo", (3909, None, 3.0), seal=0.23)
layers["tree-positions"] = [
    (
        round(o["trunk"][0], 3),
        round(o["trunk"][1], 3),
        round((o["high"][0] - o["low"][0] + o["high"][1] - o["low"][1]) * 0.25, 2),
        o["name"],
    )
    for o in objects.values()
    if o["tree"] and "trunk" in o
]
index = [(i, objects[i]["name"], objects[i]["materials"]) for i in sorted(used_ids)]
fingerprint = hashlib.sha256(json.dumps(index, separators=(",", ":")).encode("ascii")).hexdigest()
print("input object index", len(index), fingerprint)
if fingerprint != "02a8ddbd9767b5126009b0ab260d6dd9c0152e9474c582556b5140ab4180e7e8":
    raise ValueError(
        "Expected BJ-GEO-1.2.0-r2. Mesh order, names or materials changed. Check the projection selectors."
    )
payload = {
    k: (sh.to_wkt(v, rounding_precision=3) if hasattr(v, "area") else v) for k, v in layers.items()
}
payload["source"] = {k: source_index[k] for k in ("scene", "sha256", "version")}
(ROOT / "plan-geometry.json").write_text(
    json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf8"
)
