"""Build bounded, height-aware walk grids and the visitor plan from the delivered scene."""

import base64
import ctypes as ct
import json
import math
import sys

import numpy as np
import OpenImageIO as oiio
import international
from render import stations
from source import WORK, is_shell, labels, load, manifest, materials, out, placed, world

lib = ct.CDLL(str(WORK / 'raster.dylib'))
ptr = ct.c_void_p


class Grid(ct.Structure):
    _fields_ = (
        [('nx', ct.c_int), ('ny', ct.c_int)]
        + [(k, ct.c_float) for k in ['x', 'y', 'step', 'floorMin', 'floorMax', 'clearance']]
        + [(k, ptr) for k in ['ground', 'height', 'barrier', 'category']]
    )


lib.raster.argtypes = (ct.POINTER(Grid), ct.c_int, ptr, ptr, ptr, ct.c_int)
lib.raster.restype = None
lib.flood.argtypes = (ct.c_int, ct.c_int, ptr, ptr, ct.c_int, ct.c_float)
lib.flood.restype = ct.c_int

# X/Y bounds, plausible floor heights, body radius, floor meshes. Upper
# floor and stage entrances are separate and never snap down to the street.
rooms = {
    'classroom': (-9, 83, 10, 94, 4.48, 4.65, 0.165, ('24 本层楼板',)),
    'dafu': (-20, 146, 5, 159, 1.88, 2.86, 0.17,
             ('J5·达夫厅·门厅与低厅', 'J5·达夫厅·磨石分仓', 'J5·达夫厅·六级直段和弧段')),
    'roundhall': (-119, 55, -112, 63, 8.05, 12.22, 0.16,
                  ('J6·圆窗·黑边平台和两层廊端', 'J6·圆窗·水磨石梯和防滑条')),
    'foyer': (120, 206, 170, 226, 0.71, 0.95, 0.21, ('26 进厅',)),
    'lecture': (
        122,
        211,
        169,
        241,
        0.75,
        6.6,
        0.165,
        ('26 三步台口', '26 报告厅 · 前厅地坪', '26 中央与两侧过道'),
    ),
    'studio': (152, 206, 175, 226, 0.73, 0.95, 0.17, ('26 乐室',)),
    'dining': (-136, 165, -77, 232, 0.52, 0.67, 0.19, ('27 水磨石',)),
    'court': (47, 26, 103, 68, 1.88, 2.03, 0.23, ('28 界外', '28 分色长拼地板', '28 球场')),
    'grandstand': (50, 29, 99, 45, 6.1, 9.9, 0.18, ('28 悬挑平台',)),
    'hall': (-137, 104, -85, 156, 0.82, 3.6, 0.18, ('29 舞台前平区', '29 踏步',
                                                   'J9·湖廊·原弧形座席及退入的末排板底')),
    'piano': (-132, 140, -102, 156, .82, 1.83, .17, ('J9·湖廊·门厅·入口拼花', 'J9·湖廊·门厅·双向石阶',
                                                    'J9·湖廊·门厅·下阶落地', 'J9·湖廊·门厅·转角斜铺')),
}

# The two runs of the east stair overlap the next storey's footprint.
# Keep separate height fields for each landing and each flight pair.
levels = dict(zhongone=1.1047, gallery=4.5527, zhongthree=8.6854, zhongfour=12.5287)
east = 'J5·仲云东梯·'
# The lounge extends underneath the stone stair, and the steel flight
# passes under the top floor. Clip each set of supports independently.
# Equal grid spacing and aligned origins keep overlapping treads identical.
tower = 'J5·塔内·'
stone = ('三层实铺板', '米黄通缝石面', '三段石阶', '屋面门前双阶')
steel = ('十七块花纹踏板', '出口红褐收边')
top = ('回形楼板', '洞口压条', '方砖与裁角')
for key, lower, upper, surfaces in (
    ('lounge', 12.41, 13.5, ('四层廊面', '三至四层试接段', *stone)),
    ('stone', 12.65, 16.92, stone),
    ('landing', 15.65, 20.7, (*stone, *steel)),
    ('tower', 19.05, 20.7, (*steel, *top)),
):
    left, bottom = (-62, 47) if key == 'lounge' else (-41, 68)
    rooms[key] = (left, bottom, -29, 81, lower, upper, 0.15, tuple(tower + name for name in surfaces))

stairs = {'stone': dict(id='stone', house='tower', x=-33.6, y=72.7)}
for i, (id, z) in enumerate(levels.items()):
    rooms[id] = (-27, 79, 31.08, 87, z - 0.94, z + 0.94, 0.18,
                 ('J6·仲云' + '一二三四'[i] + '层·双列水磨石', east))
    if i < 3:
        key = 'flight' + str(i + 1)
        stairs[key] = dict(id=key, house='teaching', x=34.0, y=83.44)
        span = ('', '二至三·', '三至四·')[i]
        supports = tuple(east + span + k for k in ('左跑', '右跑', '窗前转台'))
        rooms[key] = (29.1, 79, 36, 87, z - 0.04, list(levels.values())[i + 1] + 0.04, 0.18,
                      (*supports, east + '首二三'[i] + '道窗台和半层坪'))

for i, (id, z) in enumerate(zip(('xione', 'xiwen', 'xithree', 'xifour'), (1.1065, 5.3967, 9.7157, 14.0348))):
    rooms[id] = (-30, 112, 28, 118, z - 0.06, z + 0.04, 0.18,
                 ('J6·希文' + '一二三四'[i] + '层·双列水磨石',))

international.configure(rooms, stairs)

# Some meshes include the roof, curb or railing above the paving.
# Limit support by elevation without removing these from collision tests.
promenade = (
    'J11·湖廊·淳佑桥·坡身', 'J11·湖廊·淳佑桥·卵石和草缝', 'J9·湖廊·木廊错拼荔枝面石板',
    'J9·湖廊·红坪外侧石缘和草坡', 'J9·湖廊·蓝线背弧条石与转角草坡', 'J9·湖廊·长凳下面的起伏草坡',
    'J9·湖廊·四级弧形石阶与压边', 'J9·湖廊·直廊四跨石地和压边', 'J9·湖廊·木廊错缝弯道',
    'J9·湖廊·北出口·廊外平台与四级踏步', 'J9·湖廊·门前斜切石坪', 'J9·湖廊·主门五级宽阶',
    'J11·湖廊·东口弧顶与台基', 'J11·湖廊·展墙前廊与转向坐凳下的石坪',
    'J11·湖廊·廊口接弧阶的扇面收口', 'J11·湖廊·弧阶分石与倒角',
    'J11·湖廊·外侧花岗岩与下切滴水线', 'J9·湖廊·西端接直廊石坪',
    'J9·湖廊·五级弧形石阶与压边', 'J9·湖廊·梯脚至旧石坪补面',
    'J9·湖廊·浅石扇形拼花平台', '合 · 长廊出口 · 音乐厅侧石坪',
    'J9·湖廊·直廊与展窗端柱', 'J2·淳佑桥 · 草坡接卵石步道',
)

# Keep the steps and ramps, without standing on parapets or benches
# contained in the same source mesh.
terraces = tuple('J13·国际部·' + name for name in (
    '逐块花岗石与水泥拼缝', '南向大阶基体与接路铺地', '南阶侧石和东侧平台',
    '北侧沿墙两跑各十级', '北梯石板与圆鼻口', '北平台及竹院转角条凳',
    '竹院弧形扇步和上平台', '红檐石台与侧向木地板', '侧门坡道及西端绿柱棚',
))

def east_floor(name):
    if not name.startswith(east):
        return True
    return any(k in name for k in ('层廊口', '左跑', '右跑', '窗前转台', '半层坪'))

categories = np.array(
    [
        0
        if k in ('grass', 'roughGrass', 'soil', 'J11·湖廊·正行亭草坡', 'J13·东沿干草坪', 'J13·草地冬黄')
        else 2
        if k in ('water', 'pond', '室内 · 池水与波纹')
        else 3
        if k.startswith('pitch')
        else 4
        if k in ('track', 'trackUnder', 'courtR')
        else 5
        if k in ('courtB', 'court', 'courtG', 'J13·东沿蓝色场漆', 'J13·球场橄榄绿短绒')
        else 6
        if k == 'road'
        else 7
        if k.startswith(('leaf', 'shrub'))
        else 1
        for k in labels
    ],
    dtype='u1',
)


def image(path, a):
    a = np.ascontiguousarray(a, dtype='u1')
    f = oiio.ImageOutput.create(str(path))
    s = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], oiio.UINT8)
    s.attribute('compression', 'webp:88')
    assert f.open(str(path), s) and f.write_image(a) and f.close()


def rle(a):
    data = a.astype('<u2').ravel()
    i = np.flatnonzero(np.r_[True, data[1:] != data[:-1]] | (np.arange(data.size) % 60000 == 0))
    tokens = np.column_stack((np.diff(np.r_[i, len(data)]), data[i])).astype('<u2')
    return base64.b64encode(tokens.tobytes()).decode()


def draw(id, start):
    yard = id == 'yard'
    u, v, right, top, low, high, radius, allowed = (
        (-246, 10, 286, 252, -0.12, 5.0, 0.35, ()) if yard else rooms[id]
    )
    summit = start.get('house') == 'tower'
    ib = start.get('house') == 'international'
    step = 0.175 if yard else 0.04 if summit else 0.06 if ib else 0.066
    nx = math.ceil((right - u) / step)
    ny = math.ceil((top - v) / step)
    z = np.full((ny, nx), -99, dtype='f')
    topZ = z.copy()
    stop = np.zeros((ny, nx), dtype='u1')
    style = stop.copy()
    space = Grid(
        nx,
        ny,
        u,
        v,
        step,
        low,
        high,
        0.24 if yard else 0.254 if summit else 0.23 if id == 'ibroof' else 0.21,
        z.ctypes.data,
        topZ.ctypes.data,
        stop.ctypes.data,
        style.ctypes.data,
    )
    for mode in [0, 1]:
        for key, obs in placed.items():
            ob = obs[0]
            if ob['district']:
                continue
            chosen = [o for o in obs if (is_shell(o) if yard else o['house'] == start['house'])]
            if not chosen:
                continue
            if not yard and mode == 0 and not any(o['name'].startswith(allowed) for o in chosen):
                continue
            p, _, m = load(key)
            kind = materials[m, 3]
            for o in chosen:
                a = world(p, o)
                name = o['name']
                # World-facing surfaces determine support. Every surface,
                # including vertical walls and skinny posts, can obstruct it.
                if mode == 0:
                    n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
                    flat = np.abs(n[:, 2]) > np.linalg.norm(n[:, :2], axis=1) * 1.3
                    if yard:
                        top_z = a[:, :, 2].max(1)
                        base = top_z < 0.298
                        raised = any(
                            s in name
                            for s in (
                                '桥面 ·',
                                '石阶',
                                '花岗石台阶',
                                '广场地坪',
                                '斜阶',
                                '广场硬地',
                                '台阶铺地',
                                '轴线台阶',
                                '拱形半透明顶',
                                '接近球场的台阶',
                            )
                        )
                        if name.startswith(terraces):
                            raised = top_z <= 3.2
                        elif name.startswith(('J11·湖廊·淳佑桥·桥顶原石', 'J11·湖廊·淳佑桥·两端五级',
                                              'J9·湖廊·环亭石路与台阶', 'J9·湖廊·正行亭环形阶与石心',
                                              'J9·湖廊·正行亭草坡')):
                            raised = top_z <= 1.83
                        elif name.startswith(('J9·湖廊·校徽墙前上行石阶', 'J9·湖廊·上平台石面与分板',
                                              'J9·湖廊·斜边平台与下门圆柱')):
                            raised = top_z <= 3.61
                        elif name.startswith(promenade):
                            raised = top_z <= 0.95
                        elif name.startswith(('J11·湖廊·窗下侧阶与斜压顶', '希文楼至钱宁楼 · 高架连廊')):
                            raised = top_z <= 1.75
                        elif name.startswith('J9·湖廊·原侧梯及铁栏'):
                            raised = (top_z <= 3.46) & np.isin(labels[m], ['step', 'stepEdge'])
                        elif name == '东北侧 · 高侧窗与双层入口':
                            # The last riser belongs to the new stair, but
                            # its landing still belongs to the concert hall.
                            raised = (labels[m] == 'tilePale') & (np.abs(top_z - 3.449) < 0.01)
                        elif name.startswith(('J2·大阶·两段各四级', '第二段宽阶与石材铺地', 'J6·仲云一层·双列水磨石',
                                              'J6·希文一层·双列水磨石')):
                            raised = True
                        flat &= base | raised
                    else:
                        flat &= name.startswith(allowed) and east_floor(name)
                        if ib and flat.any():
                            flat &= international.support(id, name, a)
                    rule = np.where(flat, 1, 2).astype('u1')
                else:
                    rule = np.zeros(len(p), dtype='u1')
                rule[np.isin(kind, [5, 20, 21])] = 3
                colors = categories[m]
                lib.raster(ct.byref(space), len(p), a.ctypes.data, rule.ctypes.data, colors.ctypes.data, mode)
                if mode == 0 and id == 'roundhall' and name.startswith(allowed[0]):
                    # The two corridor ends share an XY footprint. Retain
                    # the third-floor surface at the western flight and the
                    # fourth-floor surface at the eastern one. The north
                    # landing connects them without a jump across floors.
                    lower = np.full_like(z, -99)
                    base = Grid.from_buffer_copy(space)
                    base.ground = lower.ctypes.data
                    base.floorMax = 8.6
                    lib.raster(ct.byref(base), len(p), a.ctypes.data, rule.ctypes.data, colors.ctypes.data, 0)
                    west_half = u + np.arange(nx) * step < -115.5
                    np.copyto(z, lower, where=west_half & (lower >= low) & (z > 11))
    yy, xx = np.ogrid[:ny, :nx]

    def ell(x, y, w, h):
        i = (x - u) / step
        j = (y - v) / step
        left = max(0, int(i - w / step) - 1)
        r = min(nx, int(i + w / step) + 2)
        b = max(0, int(j - h / step) - 1)
        t = min(ny, int(j + h / step) + 2)
        if left >= r or b >= t:
            return
        region = stop[b:t, left:r]
        region[((xx[:, left:r] - i) * step / w) ** 2 + ((yy[b:t] - j) * step / h) ** 2 <= 1] = 1

    if yard:
        # The site perimeter follows the model's angled east edge. Keep
        # pedestrians within the railings even where a gate is open.
        x = xx * step + u
        y = yy * step + v
        # This venue is exterior only. Close the whole footprint before
        # flood fill, including the new hall's side doors.
        stop[(x >= 56.2) & (x <= 90.35) & (y >= 176.64) & (y <= 240.66)] = 1
        stop[
            (x < -239.8 + (240 - y) * 0.008)
            | (y < 14.7 + (x + 236) * 0.011)
            | (y > 243.7 + (x + 232) * 0.006)
            | (x > 278.6 - (y - 18) * 0.38)
            | (x > 207.4 - (y - 208) * 0.85)
        ] = 1
        for k, east_m, h, b, w, *extra in manifest['plants']:
            if k == 'avenue' or h > 2:
                continue
            if not extra:
                ell(east_m, -b, min(0.39, w * 0.026), min(0.39, w * 0.026))
            else:
                ell(east_m, -b, w * 0.48, extra[1] * 0.48)
        for left, b, r, t in [
            (-6.08, 38.54, 10.93, 55.57),
            (-13.66, 63.86, 18.8, 71.08),
            (-24, 11, 24, 19.03),
        ]:
            stop[
                (xx * step + u >= left) & (xx * step + u <= r) & (yy * step + v >= b) & (yy * step + v <= t)
            ] = 1
    stop[z < low - 0.01] = 1
    # A single grid stores a height only where a visitor can stand upright.
    clear = np.ones_like(stop)
    # The narrow bamboo-court stair has a handrail on the arc. Use the
    # indoor body radius here, retaining the full swept barrier raster.
    if yard:
        narrow = (x > -183) & (x < -170) & (y > 67) & (y < 87)
    radius_px = round(radius / step)
    for dy in range(-radius_px, radius_px + 1):
        for dx in range(-radius_px, radius_px + 1):
            if dx * dx + dy * dy <= (radius / step + 0.13) ** 2:
                blocked = np.roll(stop, (dy, dx), axis=(0, 1))
                if yard and dx * dx + dy * dy > 1:
                    blocked[narrow] = 0
                clear &= ~blocked
    clear[:, [0, -1]] = 0
    clear[[0, -1], :] = 0
    ix = round((start['x'] - u) / step)
    iy = round((start['y'] - v) / step)
    if not clear[iy, ix]:
        rows, cols = np.nonzero(clear)
        if not len(rows):
            raise ValueError('empty walking region: ' + id)
        index = np.argmin((rows - iy) ** 2 + (cols - ix) ** 2)
        iy, ix = rows[index], cols[index]
        print('adjust', id, 'nearest open', u + ix * step, v + iy * step)
    count = lib.flood(nx, ny, z.ctypes.data, clear.ctypes.data, iy * nx + ix, 0.247)
    if yard:
        # The north-west practice field has a fully enclosed fence. The
        # visitor map can take you to this separate area without cutting a gate.
        field = round((216 - v) / step) * nx + round((-202 - u) / step)
        clear[clear == 2] = 3
        count += lib.flood(nx, ny, z.ctypes.data, clear.ctypes.data, field, 0.247)
    print(
        id,
        round(count * step**2, 2),
        'm2',
        round(float(z[iy, ix]), 3),
        'islands',
        round(float((clear == 1).sum() * step**2), 1),
        flush=True,
    )
    safe = clear >= 2
    field = np.where(safe, np.rint(z * 100) + 128, 0).astype('<u2')
    if yard:
        field[clear == 2] |= 0x8000
    (out / ('walk-' + id + '.json')).write_text(
        json.dumps(dict(x=u, y=v, w=nx, h=ny, step=step, runs=rle(field)), separators=(',', ':'))
    )
    np.savez(WORK / (id + '.npz'), x=u, y=v, step=step, safe=safe, stop=stop, style=style, z=z, heights=topZ)
    colors = np.array(
        [
            [192, 209, 166],
            [247, 239, 212],
            [98, 166, 174],
            [137, 177, 111],
            [204, 123, 93],
            [116, 168, 166],
            [226, 218, 196],
            [121, 157, 98],
        ],
        dtype='u1',
    )
    canvas = colors[style]
    canvas[topZ > 0.8] = [160, 153, 139]
    canvas[topZ > 3.5] = [150, 101, 76]
    canvas[clear == 1] = [218, 150, 191]
    canvas[safe] = 0.34 * canvas[safe] + np.array([30, 131, 112])
    canvas[topZ < -3] = [250, 248, 243]
    image(WORK / (id + '-nav.png'), canvas[::-1])


if __name__ == '__main__':
    ids = sys.argv[1:]
    for start in [dict(id='yard', x=12.9, y=36.15), *[s for s in stations() if s.get('house')], *stairs.values()]:
        if not ids or start['id'] in ids:
            draw(start['id'], start)
