"""Readers shared by the navigation, lighting and web geometry pipelines."""

import json
from collections import defaultdict

import numpy as np
from render import CAMPUS, WORK

manifest = json.loads((WORK / 'scene.json').read_text())
materials = np.array(list(manifest['materials'].values()), dtype='f')
labels = np.array(list(manifest['materials']))
mesh_names = manifest['meshes']
out = CAMPUS / 'assets'
placed = defaultdict(list)
for obj in manifest['objects']:
    placed[obj['key']].append(obj)


def load(key):
    with np.load(WORK / 'source' / (str(key) + '.npz')) as mesh:
        return mesh['p'], mesh['n'], mesh['m']


def world(points, obj):
    mat = np.asarray(obj['matrix'], dtype='f')
    return (points.reshape(-1, 3) @ mat[:, :3].T + mat[:, 3]).reshape(points.shape)


def is_shell(obj):
    return not obj['house'] or obj['facade']
