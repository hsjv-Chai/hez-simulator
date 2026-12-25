"""Read the source mesh layout created by nursery.py / geo.rod."""
import numpy as np


def read(seq, key, size=1, dtype=np.int32):
    array = np.empty((len(seq), size), dtype=dtype)
    seq.foreach_get(key, array.ravel())
    return array if size > 1 else array[:, 0]


def branch_data(m):
    co = read(m.vertices, 'co', 3, np.float32)
    offsets = read(m.polygons, 'loop_start')
    sizes = np.diff(np.r_[offsets, len(m.loops)])
    ids = read(m.loops, 'vertex_index')
    mats = read(m.polygons, 'material_index')
    rgb = np.array([ma.diffuse_color[:3] for ma in m.materials])
    tags = np.array([ma['key'] for ma in m.materials])
    wood = np.flatnonzero(sizes == 4)
    quads = ids[offsets[wood, None] + np.arange(4)]
    # One row per tube, using the distance between corresponding ring vertices.
    sides = quads[:, 3] - quads[:, 0]
    starts = np.flatnonzero(np.r_[True, np.diff(quads[:, 0]) != 1])
    assert np.all(np.diff(np.r_[starts, len(wood)]) == sides[starts])
    ring = co[quads[:, (0, 3)]]
    ends = np.add.reduceat(ring, starts, axis=0) / sides[starts, None, None]
    return co, offsets, sizes, ids, mats, rgb, tags, wood, quads, sides, starts, ends
