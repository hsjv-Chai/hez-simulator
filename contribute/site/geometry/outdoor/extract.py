# SPDX-License-Identifier: GPL-3.0-or-later
"""Read the current joined campus, retaining just world-space exterior geometry for selection."""

import hashlib
import json
from pathlib import Path

import bpy
import numpy as np

source = Path(bpy.data.filepath)
with source.open("rb") as handle:
    digest = hashlib.file_digest(handle, "sha256").hexdigest()
P = Path(__file__).resolve().parent
scene = next(s for s in bpy.data.scenes if s.name.startswith("01"))
joined = next(s for s in bpy.data.scenes if s.name.startswith("31"))
# Scene 31 swaps in cutaway meshes for integrated interiors. The exterior shell
# must stay in the same coordinate system while remaining complete on its own.
shared = set(o.name for o in scene.objects).intersection(o.name for o in joined.objects)
if len(shared) != 6531 or any(
    scene.objects[i].name not in shared for i in (3159, 3175, 3336, 4327, 6247)
):
    raise RuntimeError(
        "The current exterior and merged campus are no longer aligned. Check the buildings and paths."
    )
bpy.context.window.scene = scene
bpy.context.view_layer.update()


def cols(data, key, t, n):
    a = np.empty((len(data), n), t)
    data.foreach_get(key, a.reshape(-1))
    return a


data = []
grids = {}
geo = P / "triangles.f32"
offset = 0
with geo.open("wb") as stream:
    for i, o in enumerate(scene.objects):
        if o.type != "MESH":
            continue
        m = o.data
        mw = np.asarray(o.matrix_world)
        w = np.asarray(o.bound_box) @ mw[:3, :3].T + mw[:3, 3]
        d = dict(
            i=i,
            name=o.name,
            origin=mw[:3, 3].round(4).tolist(),
            collections=[x.name for x in o.users_collection],
            root=o.parent and o.parent.name or "",
            bounds=np.concatenate([w.min(0), w.max(0)]).round(3).tolist(),
            hide=[o.hide_render, o.hide_viewport],
            mods=[mo.type for mo in o.modifiers],
            materials=[x.name if x else "" for x in m.materials],
            start=offset,
            n=0,
            polys=len(m.polygons),
        )
        data.append(d)
        if not d["root"] and i not in range(4327, 4333) and not (6151 <= i < 6163):
            continue
        if d["root"].startswith("门扇与拉手") or d["root"] in ("◎ 运动会布置",):
            continue
        if len(m.polygons) > 180000:
            continue
        if any(
            part in o.name
            for part in [
                "灌木 ·",
                "香樟",
                "榉树",
                "常绿阔叶",
                "悬铃木",
                "小客车",
                "灌木·",
                "路人",
                "草丛",
            ]
        ):
            continue
        if not len(m.polygons):
            continue
        v = cols(m.vertices, "co", np.float32, 3).astype("d") @ mw[:3, :3].T + mw[:3, 3]
        if i in [3175, 3177, 3178, 3181]:
            grids[str(i)] = v.astype("f4")
        tri = cols(m.loop_triangles, "vertices", np.int32, 3)
        if len(tri) == 0:
            continue
        f = np.empty((len(tri), 10), dtype=np.float32)
        f[:, :9] = v[tri].reshape(-1, 9)
        f[:, 9] = cols(m.loop_triangles, "material_index", np.int32, 1)[:, 0]
        f.tofile(stream)
        d["n"] = len(tri)
        offset += len(tri)
# Distinct builds of the same corrected model have different whole-file
# hashes. Check the inputs actually used by the exterior reducer instead.
signature = hashlib.sha256()
def add_json(value):
    signature.update(json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode())
    signature.update(b"\n")
for row in data:
    add_json([row[k] for k in ("i", "name", "origin", "root", "bounds", "materials", "n", "polys")])
for key, values in sorted(grids.items()):
    add_json(key)
    signature.update(np.rint(values.astype("d") * 10000).astype("<i4").tobytes())
with geo.open("rb") as stream:
    while raw := stream.read(4000000):
        values = np.frombuffer(raw, dtype=np.float32)
        signature.update(np.rint(values.astype("d") * 10000).astype("<i4").tobytes())
fingerprint = signature.hexdigest()
print("EXTERIOR_FINGERPRINT", fingerprint)
np.savez(P / "lattices.npz", **grids)
(P / "objects.json").write_text(
    json.dumps(
        {"blend_sha256": digest, "geometry_sha256": fingerprint, "scene": scene.name, "objects": data},
        ensure_ascii=False,
        separators=(",", ":"),
    ),
    encoding="utf8",
)
if fingerprint != "50e1a30f21e9d68299b2f3fc89acbf4492e0e50e7e0d8a71e07ede9666182931":
    raise RuntimeError("Exterior geometry changed. Check the object, material and projection indices before rebuilding.")
print(scene.name, digest, len(data), offset)
