"""Overlapping floor, bridge and stair supports measured in scene 31.

One continuous field per pair of upper floors, including both ramps.
B0 and C0 are physically separate. Each switchback has its own small grid
which overlaps the floor grids on the first and last several treads.
"""

import json
from pathlib import Path

import numpy as np

layout = json.loads((Path(__file__).parent.parent / 'src/ib.json').read_text())
floors = {
    'iblibrary': (-189, 48, -138, 111, .181, .181),
    'ibarch': (-189, 132, -138, 159, .196, .196),
    'ibhall': (-189, 48, -138, 159, 3.315, 3.663),
    'ibglass': (-189, 48, -138, 159, 7.106, 7.572),
    'ibred': (-189, 48, -138, 159, 11.187, 11.478),
    'ibroof': (-189, 138, -150, 159, 14.685, 14.742),
}


def configure(rooms, stairs):
    for key, (x, y, r, t, lo, hi) in floors.items():
        rooms[key] = (x, y, r, t, max(.12, lo-.82), hi+.82, .155, ('J14·',))
    for well in layout['wells']:
        wing, name = well['wing'], well['name']
        x, y, dx, dy = (well[k] for k in ['x', 'y', 'dx', 'dy'])
        levels = layout['heights'][wing]
        for i, (low, high) in enumerate(zip(levels, levels[1:])):
            # Aligned with the floor's 60 mm lattice. Anchor the initial
            # flood on the intermediate landing, away from both railings.
            key = well['id'] + str(i)
            u = np.floor((x+dx*3)/3)*3
            v = np.floor((y+dy*3)/3)*3
            stairs[key] = dict(id=key, house='international', x=x+dx*4.38, y=y+dy*4.38)
            mesh = f'J14·{wing}·{name}{i}–{i+1}·踏步与平台'
            rooms[key] = (u-6, v-6, u+9, v+9, low-.02, high+.02, .155, (mesh,))


def support(key, name, points):
    if key not in floors or name.endswith('踏步与平台'):
        return True
    z = points[:, :, 2].max(1)
    if key == 'ibroof' and name.endswith(('绿门竖槽与门坎', '屋面沟槽与管道')):
        # The open roof door sits on a 206 mm sill between two landings.
        return (z >= 14.68) & (z <= 14.95)
    if '走道与浅色吊顶' in name or '防滑坡道与分缝砖' in name:
        return True
    if '径向三级蓝台与木地板' in name:
        return z < 4.05
    # Furniture, ceiling panels of the level below and the mirrored room
    # must not become accidental walking planes. Use each wing's own datum.
    wing = name.split('·')[1]
    levels = layout['levels'][wing]
    if key not in levels:
        return False
    height = layout['heights'][wing][levels.index(key)]
    return (z >= height-.07) & (z < height+.09)
