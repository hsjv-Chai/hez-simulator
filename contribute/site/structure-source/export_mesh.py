# SPDX-License-Identifier: GPL-3.0-or-later
"""Run from Blender 5.3.1 with the verified campus.blend already open.
Only selected world-space mesh coordinates, triangle indices and slot numbers
are transferred. No images, textures, object metadata or embedded scripts.
"""
import json
from pathlib import Path
import sys

import bpy
import numpy as np

source = Path(__file__).with_name("selection.json")
selection = json.loads(source.read_text(encoding="utf-8"))
args = sys.argv[sys.argv.index("--") + 1:]
dest = Path(args[0]).resolve()
dest.mkdir(exist_ok=True, parents=True)
names = args[1:] or list(selection)


def attribute(collection, key, width, dtype):
    data = np.empty(width * len(collection), dtype=dtype)
    collection.foreach_get(key, data)
    return data.reshape(-1, width)


def extract(name):
    entry = selection[name]
    scene = next(s for s in bpy.data.scenes if s.name.startswith(entry["scene"] + " "))
    if bpy.context.window.scene != scene:
        bpy.context.window.scene = scene
    bpy.context.view_layer.update()
    arrays = {}
    for slot, label in entry["parts"].items():
        obj = scene.objects.get(label)
        if obj is None or obj.type != "MESH":
            raise ValueError(f"{name} / {slot}: missing mesh {label}. Check BJ-GEO-1.2.0-r1.")
        if obj.hide_viewport or obj.hide_render or obj.hide_get():
            raise ValueError(f"{name} / {slot}: hidden mesh {label}")
        mesh = obj.data
        world = np.array(obj.matrix_world, dtype=np.float64)
        verts = attribute(mesh.vertices, "co", 3, np.float32)
        faces = attribute(mesh.loop_triangles, "vertices", 3, np.int32)
        ids = attribute(mesh.loop_triangles, "polygon_index", 1, np.int32).ravel()
        slots = attribute(mesh.polygons, "material_index", 1, np.int32).ravel()
        arrays["v" + slot] = verts @ world[:3, :3].T + world[:3, 3]
        arrays["f" + slot] = faces
        arrays["s" + slot] = slots[ids].astype(np.uint16)
    with (dest / (name + ".npz")).open("xb") as target:
        np.savez(target, **arrays)
    print("Extracted", name, len(entry["parts"]), flush=True)


for key in names:
    extract(key)
