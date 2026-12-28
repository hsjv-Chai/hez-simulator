# SPDX-License-Identifier: GPL-3.0-or-later
"""Collect the current outdoor scene's projected faces, in native metres. No Blender file or image is written."""

import hashlib
import json
import re
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent
SOURCE = Path(bpy.data.filepath)
scene = next(s for s in bpy.data.scenes if s.name.startswith("01 "))
bpy.context.window.scene = scene
bpy.context.view_layer.update()
index = []
arrays = {}
for source_id, ob in enumerate(scene.objects):
    if ob.type != "MESH" or not ob.data.vertices:
        continue
    is_tree = bool(
        re.fullmatch(
            r"(?:(?:J3·泳馆周边·)?(?:香樟|悬铃木|常绿阔叶|榉树)|阶前桂树|低翼前常绿树|J0·看台 \| 树池小乔木 [01])(?:\.\d+)?",
            ob.name,
        )
    )
    if not is_tree and (
        not ob.parent
        and source_id not in {4327, 4328, 4329, 4330, 4331, 4332, 6151, 6152, 6153}
        or any(k in ob.name for k in ("灌木", "花丛", "草丛", "小客车", "路人"))
        or ob.parent
        and ob.parent.name.startswith("门扇与拉手")
    ):
        continue
    mesh = ob.data
    verts = np.empty(len(mesh.vertices) * 3, "f")
    mesh.vertices.foreach_get("co", verts)
    tr = np.asarray(ob.matrix_world)
    points = verts.reshape(-1, 3) @ tr[:3, :3].T + tr[:3, 3]
    mins = points.min(0)
    maxes = points.max(0)
    entry = dict(
        id=source_id,
        tree=is_tree,
        name=ob.name,
        mesh=mesh.name,
        vertices=len(points),
        faces=len(mesh.polygons),
        low=mins.round(4).tolist(),
        high=maxes.round(4).tolist(),
        materials=[m.name if m else "" for m in mesh.materials],
        collections=[c.name for c in ob.users_collection],
        mods=[m.type for m in ob.modifiers],
        hide=ob.hide_render,
    )
    index.append(entry)
    if maxes[0] < -249 or mins[0] > 291 or maxes[1] < -19 or mins[1] > 281:
        continue
    if is_tree:
        h = (maxes[2] - mins[2]) * 0.17 + mins[2]
        trunk = points[points[:, 2] < h, :2]
        if len(trunk) > 0:
            entry["trunk"] = np.median(trunk, axis=0).round(3).tolist()
        continue
    if maxes[2] < -0.4:
        continue
    mesh.calc_loop_triangles()
    faces = np.empty(len(mesh.loop_triangles) * 3, "i")
    mesh.loop_triangles.foreach_get("vertices", faces)
    faces = faces.reshape(-1, 3)
    mid = np.empty(len(mesh.loop_triangles), "i")
    mesh.loop_triangles.foreach_get("material_index", mid)
    if not len(faces):
        continue
    tris = points[faces]
    a = tris[:, 1] - tris[:, 0]
    b = tris[:, 2] - tris[:, 0]
    area2 = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    mask = (np.abs(area2) > 0.002) & (tris[:, :, 2].max(1) > -0.40)
    if not np.any(mask):
        continue
    # millimetre precision
    arrays[str(entry["id"])] = np.column_stack(
        (
            np.rint(tris[mask].reshape((-1, 9)) * 1000).astype("i"),
            mid[mask],
            np.sign(area2[mask]).astype("i"),
        )
    )
    entry["triangles"] = int(mask.sum())
    entry["area"] = round(float(np.abs(area2[mask]).sum() / 2.0), 2)
np.savez_compressed(ROOT / "plan.npz", **arrays)
meta = dict(
    model=SOURCE.name,
    sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    scene=scene.name,
    version=bpy.app.version_string,
    objects=index,
)
(ROOT / "plan-index.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print(
    "meshes",
    len(index),
    "total faces",
    sum(ob["faces"] for ob in index),
    "chosen triangles",
    sum(len(a) for a in arrays.values()),
)
