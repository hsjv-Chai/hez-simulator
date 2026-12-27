# SPDX-License-Identifier: GPL-3.0-or-later
"""Axonometric edges and interval-based visibility for compact SVG diagrams."""
import math

from numba import njit
import numpy as np


def view(eye):
    axis = np.asarray(eye, dtype=float)
    axis /= np.linalg.norm(axis)
    right = np.array([axis[1] * -1, axis[0], 0.])
    right /= np.linalg.norm(right)
    down = np.cross(right, axis)
    down /= np.linalg.norm(down)
    return np.stack((right, down, axis), axis=1)


def edges(points, faces, slots, crease):
    """Return crease, contour and slot transitions, ordered by endpoint indices."""
    a, b, c = points[faces.T]
    n = np.cross(b - a, c - a)
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-15)[:, None]
    start = faces.T.ravel()
    end = faces[:, [1, 2, 0]].T.ravel()
    ids = np.minimum(start, end).astype(np.int64) * len(points) + np.maximum(start, end)
    keys, rev, sizes = np.unique(ids, return_inverse=True, return_counts=True)
    order = np.argsort(rev, kind="stable") % len(faces)
    begin = np.cumsum(sizes) - sizes
    l = order[begin]
    r = order[begin + (sizes > 1)]
    cosine = (n[l] * n[r]).sum(axis=1)
    boundary = (sizes != 2) | (n[l, 2] * n[r, 2] < -1e-10)
    selected = boundary | (slots[l] != slots[r]) | (cosine < math.cos(math.radians(crease)))
    rank = np.where(boundary, 2, (cosine < .5).astype(np.int64))
    return np.column_stack(divmod(keys[selected], len(points))), rank[selected]


def triangles(mesh):
    """Each row maps plane coordinates to barycentric weights and height."""
    vertex = mesh[:, 0]
    bounds = np.column_stack([mesh.min(1)[:, :2], mesh.max(1)])
    a, b = np.moveaxis(mesh[:, 1:] - vertex[:, None, :], 1, 0)
    den = a[:, 0] * b[:, 1] - b[:, 0] * a[:, 1]
    keep = abs(den) > 2e-6
    den = den[keep, None]
    a, b = a[keep], b[keep]
    a_grad = b[:, [1, 0]] * (1., -1.) / den
    b_grad = a[:, [1, 0]] * (-1., 1.) / den
    depth_grad = a_grad * a[:, 2:] + b_grad * b[:, 2:]
    return np.column_stack((bounds[keep], vertex[keep], a_grad, b_grad, depth_grad))


@njit(cache=True)
def bins(table, cell, width, height):
    """Make a linked list of triangle IDs for every intersected screen tile."""
    boxes = np.floor(table[:, :4] / cell).astype(np.int32)
    total = 0
    for a, b, c, d in boxes:
        total += (d - b + 1) * (c - a + 1)
    links = np.empty((total, 2), np.int32)
    heads = np.full((height, width), -1, dtype=np.int32)
    cursor = 0
    for i in range(len(boxes)):
        a, b, c, d = boxes[i]
        for y in range(b, d + 1):
            for x in range(a, c + 1):
                links[cursor, 0] = i
                links[cursor, 1] = heads[y, x]
                heads[y, x] = cursor
                cursor += 1
    return links, heads


@njit(cache=True, inline="always")
def hidden_interval(tri, start, dx, dy, dz):
    """Intersect one edge with a triangle and the half-space behind it."""
    u, v = start[0] - tri[5], start[1] - tri[6]
    a = u * tri[8] + v * tri[9]
    b = u * tri[10] + v * tri[11]
    da = dx * tri[8] + dy * tri[9]
    db = dx * tri[10] + dy * tri[11]
    h = tri[7] + u * tri[12] + v * tri[13] - start[2]
    dh = dx * tri[12] + dy * tri[13] - dz
    margins = (a + 1e-8, b + 1e-8, 1. - a - b + 1e-8, h - 2e-4)
    slopes = (da, db, -da - db, dh)
    first, last = 0., 1.
    for k in range(4):
        rate = slopes[k]
        if abs(rate) <= 1e-12:
            if margins[k] < 0:
                return 1., 0.
        elif rate > 0:
            first = max(first, -margins[k] / rate)
        else:
            last = min(last, -margins[k] / rate)
        if last <= first:
            return 1., 0.
    return first, last


@njit(cache=True)
def visible(strokes, tags, table, cell, min_length):
    """Union all covered intervals on each edge and return their complement."""
    links, heads = bins(table, cell, 1 + 1100 // cell, 1 + 500 // cell)
    visited = np.full(len(table), -1, dtype=np.int32)
    out = []
    for i in range(len(strokes)):
        start = strokes[i, 0]
        finish = strokes[i, 1]
        x, y = start[:2]
        u, v = finish[:2]
        dx, dy, dz = finish - start
        length = math.hypot(dx, dy)
        if length < min_length:
            continue
        near = min(start[2], finish[2]) + .00018
        blocked = []
        full = False
        # Sample tiles at most one tile apart; neighboring tiles cover corner crossings.
        steps = 1 + int(length / cell)
        for j in range(steps + 1):
            if full:
                break
            tx = int((x + dx * j / steps) / cell)
            ty = int((y + dy * j / steps) / cell)
            for row in range(max(0, ty - 1), min(ty + 2, heads.shape[0])):
                for col in range(max(0, tx - 1), min(tx + 2, heads.shape[1])):
                    z = heads[row, col]
                    while z >= 0 and not full:
                        index, z = links[z]
                        if visited[index] == i:
                            continue
                        visited[index] = i
                        tri = table[index]
                        if (tri[4] <= near or tri[0] > max(x, u) or tri[1] > max(y, v)
                                or tri[2] < min(x, u) or tri[3] < min(y, v)):
                            continue
                        first, last = hidden_interval(tri, start, dx, dy, dz)
                        if first < last:
                            blocked.append((first, last))
                            full = first == 0. and last == 1.
        if full:
            continue
        blocked.append((1., 1.))
        blocked.sort()
        cursor = 0.
        for a, b in blocked:
            if (a - cursor) * length >= min_length:
                out.append((x + dx * cursor, y + dy * cursor,
                            x + dx * a, y + dy * a, float(tags[i])))
            cursor = max(cursor, b)
    return out
