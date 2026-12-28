# SPDX-License-Identifier: GPL-3.0-or-later
"""Flatten the joined campus into an attributed, pickable shell. All coordinates remain in Blender metres."""

import re
from collections import Counter, defaultdict
from functools import lru_cache
from math import pi

import fast_simplification as fst
import numpy as np
import shapely as S

from zones import OBJECTS, TRIANGLES, P, data, polygons, projection, zones

brick = "#cf846d"
pale = "#e4ac90"
red = "#ba6b54"
sandstone = "#e8d2b0"
white = "#f5f0e4"
stone = "#d4c7af"
concrete = "#c1c6c6"
iron = "#6f8593"
sky = "#80abbf"
midnight = "#4e6474"
slate = "#657585"
smoke = "#c3d3d9"
timber = "#b58a69"
leaf = "#b1cfa8"
tarmac = "#a1aeb5"
floor = "#e4ded1"
sage = "#d6e8c8"
steel = "#afbec4"
rules = [
    ("电梯·弧玻|电梯·侧片", sky),
    ("棕红墙面|暖赭包|钟楼·橘红", brick),
    ("光伏·硅蓝", "#526c89"),
    ("运动场·绿旗", "#619e89"),
    ("国际部·棕红|暖色腰砖|砖柱收口|赭红", brick),
    ("西区·灰面砖|幕墙·冷灰|灰色压型屋面|浅灰压型屋面|看台·暖白圆柱", steel),
    ("包塑围网", "#5e8279"),
    ("细线·赭黄", "#efd387"),
    ("看台·塑胶铺地", "#d77c65"),
    ("悬臂·吊顶浅灰", smoke),
    ("灰色穿孔饰面", "#617b8c"),
    ("雕塑|铜|金色|黄铜", "#b88e51"),
    ("水滴|湖水|池水", "#7cc4cc"),
    ("球场·松绿|天然草场", "#96c69b"),
    ("球场·墨绿|草场·条带", "#82b190"),
    ("场地线|旧涂料·白|白色氟碳|球网·白灰", "#fffdf5"),
    ("坐阶·浅水蓝", "#abc7d9"),
    ("坐阶·水磨", "#c4d8e3"),
    ("塑胶·绛红|地毯|绛红台阶", "#d5755f"),
    ("球场·砖红", "#c98269"),
    ("场地线·黄|交通黄", "#f2ba69"),
    ("屏幕|黑色漆|黑色烤漆", "#384757"),
    ("膜结构·暖白", "#fcf0d5"),
    ("石墨|烤漆|护栏|栏杆|百叶|穿孔|窗框·暗部|深棕|铁栏", midnight),
    ("玻璃·暗|幕墙·深|电梯·深|茶玻|门洞·暗", "#4d6f83"),
    ("幕墙·蓝灰|钢窗|玻璃|国际部·窗|夹胶|天窗|推窗|翻板帘|梯厅·蓝灰", sky),
    ("台阶|踏步|花岗|灰混凝土|湿面|路缘|池畔|混凝土场地", concrete),
    ("大理石|石材铺装|水泥砖|灰石|石材压顶", floor),
    ("木纹|木色|松木|木板|木构|木格", timber),
    ("赤陶|红砖|橘红错缝|赭|面砖·暖陶", brick),
    ("面砖·浅红|浅色面砖|面砖·浅|立面·杏", pale),
    ("面砖·|深红|砖红|朱红|红漆|红色", red),
    ("石灰岩|砂岩|暖灰|米色|米灰|杏色|米白|墙脚", sandstone),
    ("毛石|天然石|刻石|花台|石材|浅米", stone),
    ("白灰泥|浅檐|墙面·白|白色|白漆|粉白|象牙|灰泥|石膏|分缝·浅", white),
    ("屋面防水|屋顶·灰|灰色面|平台·灰|浅色屋面|屋面·浅色|塔间平台", steel),
    ("双折坡|立边|金属面|金属外皮|屋盖·银灰|拱顶|屋面·铝|吊顶浅灰|塔冠·银白", smoke),
    ("瓦|坡屋面|瓦脊|青灰|灰顶|暗口|深灰|蓝棚", slate),
    ("银灰|钢板|铝合金|阳极|压顶|银白|银色|镀锌|不锈钢|石英|混凝土|檐板|清水|砂浆|铝板", steel),
    ("铁灰|深色|檐沟|包边|接缝|窗扇|立边|灰蓝|深蓝|窗框|金属", iron),
    ("种植土|绿地|苗圃|绿篱|园区·草坪|林下", leaf),
]


@lru_cache(maxsize=None)
def color(name):
    for pattern, c in rules:
        if re.search(pattern, name):
            return c
    return "#dfd5c4"


chunks = defaultdict(list)
profile = Counter()


def emit(place, part, col, t, decor=False):
    if len(t) == 0:
        return
    a = np.ascontiguousarray(t, dtype="d").reshape(-1, 3, 3).round(3)
    valid = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 0.000018
    a = a[valid]
    if not len(a):
        return
    if not (
        (a[:, :, 0] >= -249).all()
        and (a[:, :, 0] <= 291).all()
        and (a[:, :, 1] >= -19).all()
        and (a[:, :, 1] <= 281).all()
    ):
        raise ValueError((place, part, a.min((0, 1)), a.max((0, 1))))
    chunks[(place, part, col, decor)].append(a)


def qem(a, budget):
    if len(a) <= budget:
        return a
    v, ij = np.unique(np.round(a.reshape(-1, 3), 4), axis=0, return_inverse=True)
    ij = np.require(ij.reshape(-1, 3), dtype="i4", requirements=["C"])
    ij = ij[(ij[:, 0] != ij[:, 1]) & (ij[:, 1] != ij[:, 2]) & (ij[:, 2] != ij[:, 0])]
    if len(ij) <= budget:
        return v[ij]
    v2, ij2 = fst.simplify(v, ij, target_count=int(budget), agg=6)
    if not len(ij2):
        return a[:0]
    deviation = max(np.max(v2.max(0) - v.max(0)), np.max(v.min(0) - v2.min(0)))
    if deviation > 0.18:
        v2 = np.clip(v2, v.min(0), v.max(0))
    return v2[ij2]


def mesh(place, part, ids, threshold=0.165, cap=None, force=None, decor=False):
    """Keep structural faces and primary silhouettes; strip fine threads and lettering."""
    if isinstance(ids, int):
        ids = [ids]
    for sel in ids:
        i, slots = sel if isinstance(sel, tuple) else (sel, None)
        rec = OBJECTS[i]
        if not rec["n"] or any(rec["hide"]):
            continue
        d = TRIANGLES[rec["start"] : rec["start"] + rec["n"]]
        material = d[:, 9].astype(np.int32)
        f = d[:, :9].astype("d").reshape(-1, 3, 3)
        area = np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) * 0.5
        pick = area >= threshold
        if slots is not None:
            pick &= np.isin(material, slots)
        colors = defaultdict(list)
        for j in np.unique(material[pick]):
            name = rec["materials"][j] if len(rec["materials"]) else ""
            col = force if isinstance(force, str) else (force or {}).get(int(j), color(name))
            colors[col].append(j)
        nt = 0
        for col, indices in colors.items():
            m = np.isin(material, indices) & pick
            a = f[m]
            if cap is not None and len(a) > cap:
                a = qem(a, cap)
            emit(place, part, col, a, decor)
            nt += len(a)
        profile[i] += nt


def top(place, part, i, material, clr, tol=0.09, minimum=0.035, threshold=0.00005):
    a = data(i, material)
    z = a[:, :, 2].max()
    horizontal = a[:, :, 2].min(axis=1) > z - 0.004
    if np.count_nonzero(horizontal) < 2:
        return
    p = projection(a[horizontal], threshold).simplify(tol, preserve_topology=True)
    tris = []
    for poly in polygons(p):
        if poly.area < minimum:
            continue
        cdt = S.get_parts(S.constrained_delaunay_triangles(poly))
        if not len(cdt):
            continue
        coordinates = S.get_coordinates(cdt).reshape(-1, 4, 2)[:, :3, :]
        v = np.zeros((len(coordinates), 3, 3))
        v[:, :, :2] = coordinates
        v[:, :, 2] = z
        normal = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])[:, 2] < 0
        v[normal] = v[normal, ::-1]
        tris.append(v)
    if tris:
        a = np.concatenate(tris)
        emit(place, part, clr, a)
        profile[i] += len(a)


def public_realm():
    mesh("", "草坪", [(4327, 0)], 0, force=sage)
    mesh("", "场地边界", [(4327, 1)], 0, force="#b7c6a6")
    top("", "校园道路", 4328, 0, tarmac, 0.11)
    top("", "步道", 4328, 1, "#d7d7ce", 0.08)
    top("", "硬地", 4329, 0, floor, 0.1)
    top("", "小径", 4329, 1, "#e8ded0", 0.09)
    mesh("", "围墙", [6151, 6152], 0.73, force="#b1bfc2")
    mesh("", "林下花架", 4324, 0.13)
    mesh("gazebo", "木亭", 4325, 0.024)
    mesh("lake", "湖水", [(6247, 1)], 0, force="#79bcc8")
    mesh("lake", "驳岸", [(6247, 2)], 0.008)
    top("lake", "湖畔步道", 6266, 0, "#dbd8c8", 0.08)
    top("lake", "湖畔草地", 6267, 0, sage, 0.1)
    mesh("lake", "汀步", [(6267, [2, 4, 5])], 0.2, force="#e1d7bf")
    mesh("lake-gallery", "廊顶与平台", [(6270, [0, 2, 10])], 0.006)
    mesh("lake-gallery", "廊柱", [(6271, 0)], 0.006, cap=357, force="#d1d1c7")
    mesh(
        "lake-gallery",
        "廊檐",
        [(6270, [1, 3]), (6271, 4)],
        0.226,
        force={1: "#d1c8b5", 3: white, 4: white},
    )
    mesh(
        "bridge",
        "两端草坡与石径",
        [(6261, [1, 2, 3])],
        0,
        cap=146,
        force={1: leaf, 2: leaf, 3: "#dad3c5"},
    )
    mesh("lake", "桥畔小径", [(6268, 0)], 0.002, cap=222, force=floor)
    mesh("lake", "沿岸叠石", [6248, 6251], 0.002, cap=150, force="#a9ae9e")
    mesh("bridge", "石拱与桥台", [6254, 6255, 6260], 0.018)
    mesh("bridge", "石栏", 6256, 0.02)
    for i in [4322, 69, 1668]:
        p, k = {
            4322: ("droplet", "水滴雕塑"),
            69: ("spring-plaza", "涌泉石"),
            1668: ("bell", "铜钟与钟架"),
        }[i]
        mesh(p, k, i, 0.00008, cap=118, force=({0: "#94aeba"} if i == 4322 else {}))
    mesh("spring-plaza", "中心水池", 67, 0.078)
    mesh("spring-plaza", "广场铺装", 120, 0.04, force="#eadfcf")
    mesh("south-gate", "校名石与门廊", [76, 77, 88], 0.098)
    east = data(6153)
    east = east[(east[:, :, 0] > 180).all(1)]
    emit(
        "east-gate",
        "门房与石阶",
        sandstone,
        east[np.linalg.norm(np.cross(east[:, 1] - east[:, 0], east[:, 2] - east[:, 0]), axis=1) > 0.28],
    )
    mesh("dripping-wall", "石壁与水槽", [71, 73], 0.05)
    mesh("bell-plaza", "广场与台阶", 1667, 0.048, force={0: "#f1e6d4", 1: "#ddd0bb"})
    mesh("book-kiosk", "灰瓦与木架", [6629, 6630], 0.05)


def campus():
    mesh("office", "行政西翼", [314, 442], 0.16)
    mesh("office", "坡屋面", 441, 0.19)
    mesh("office", "门廊与台阶", [261, 311, 312, (6386, [0, 2, 5]), 6387, 6388, 6796, 6797], 0.17)
    mesh("office", "蕙兰之厅", [6756, 6759, 6760, 6763, 6774, 6785], 0.16)
    mesh("office", "蕙兰之厅屋顶", [6786, 6787, 6788, 6789, 6790, (6791, [0, 3, 4, 5, 6]), 6792], 0.28)
    mesh("clock-tower", "砖塔", [6703, 6704, 6713, 6711], 0.1)
    mesh("clock-tower", "时标与指针", [6705, 6706, 6708, 6709], 0.001, cap=144, force="#455a65")
    mesh("clock-tower", "弧形玻璃与塔顶", 6715, 0, cap=195, force=sky)
    mesh("clock-tower", "弧形玻璃与塔顶", 6718, 0.06, cap=120, force="#bd7859")
    mesh("glass-tower", "梯间与玻璃幕墙", [6723, 6725, 6726, 6740, 6742, 6743, 6744], 0.13)
    mesh("glass-tower", "塔冠", [6746, 6747, 6748, 6749, 6750, 6751, 6753, 6754], 0.1)
    mesh("zhongyun", "教学楼主体", [865, 450, 531, 863, 866, 975, 983, 986], 0.19)
    mesh("zhongyun", "教学楼屋顶", [864, 980, 981, 982], 0.235)
    mesh("zhongyun", "教学楼西侧连楼", [1256, 6373, 6378, 6379, 6380], 0.215)
    mesh("xiwen", "教学楼主体", [1043, 1110, 1219, 1228, 6382, 6383, 6384], 0.14)
    mesh("xiwen", "教学楼屋顶", 1224, 0.205)
    mesh("xiwen", "希文楼至钱宁楼连廊", 1273, 0.11)
    mesh("qianning", "实验楼主体", 1299, 0.13)
    mesh("qianning", "坡顶与天台", 1546, 0.21)
    mesh("dafu", "图书馆主体", [1554, 1646, 1650, 1651, 1665], 0.15)
    mesh("dafu", "图书馆屋顶", [1657, 1658, 1663, 1666], 0.16)
    mesh("dafu", "图书馆前阶", [6506, 6507, 6522, 6597], 0.15)
    mesh("dorm-1", "公寓楼体", [1670, 1671, 1809, 1940, 1941], 0.18)
    mesh("dorm-1", "公寓屋顶", 1930, 0.23)
    mesh("dorm-2", "公寓楼体", [1943, 1944, 2033, 2223, 2224, 2225, 2226], 0.18)
    mesh("dorm-2", "公寓屋顶", [2154, 2227, 2228], 0.24)
    mesh("dorm-annex", "公寓低翼", 2161, 0.14)
    mesh("staff-apartment", "公寓楼体", [2448, 2484], 0.19)
    mesh("canteen", "餐厅与露台", [2232, 2350, 6621], 0.136)
    mesh("canteen", "下沉屋面", 2341, 0.155)
    mesh("", "北侧服务带", [2485, 2486, 2487, 2488, 2489], 0.4)
    mesh("heqin", "门厅与主楼", [2536, 2570, 3118, (3119, [0, 1, 3, 5, 6, 8, 11]), 3120], 0.21)
    mesh("heqin", "屋顶与机房", [3075, 3121, 3122, 3123, 3124, 3125], 0.49)
    mesh("pool", "外墙与东南低翼", [3159, 3151, 3152, 3153, 3154, 3160], 0.12)
    mesh("pool", "金属拱顶", [(3155, [0, 1, 2, 4])], 0.09)
    mesh("pool", "弧形天窗", [(3156, [0, 1, 2])], 0.107, cap=265, force={0: "#749cb6"})
    mesh("gym", "砖墙与腰线", [123, 228, 231, 240, 241], 0.155)
    mesh("gym", "东门与台阶", [244, 252, 253], 0.135)
    mesh("gym", "双折坡屋顶", [257, 258, 260], 0.095)
    mesh("music-hall", "附翼与礼堂", [4296, 4314, 4316, 4319, 4321, 6397, 6405, 6413], 0.1)
    mesh("music-hall", "双坡屋顶", [4317, 4320], 0.03)
    mesh("music-hall", "门厅与台阶", [6412, 6420, 6421, 6423, 6424], 0.128)
    mesh("west-campus", "花格连桥与蓝棚", [3411, 3504, 3623, 3626], 0.18)
    mesh("west-campus", "白色拱架", [3628, 3842, 3846], 0.18)
    mesh("west-campus", "拱顶", 3845, 0.012, cap=250)
    mesh("west-campus", "白色场馆与庭院", [(3850, [0, 1, 2, 6, 7, 8, 10]), 3909], 0.13)
    mesh("west-campus", "西北附楼", [3913, 4144, 4276], 0.218)
    mesh(
        "west-campus",
        "国际部",
        [
            6897,
            6898,
            6899,
            6900,
            6908,
            6909,
            6911,
            6945,
            6946,
            6949,
            6975,
            6982,
            6983,
            6984,
            6988,
            6989,
            7023,
        ],
        0.19,
    )
    mesh("west-field", "小球场", [(4273, [0, 1])], 0.05)


def grid(v):
    # The front row of the membrane sits at the north end of the campus.
    ff = np.stack([v[:-1, :-1], v[1:, :-1], v[1:, 1:], v[:-1, 1:]], axis=2)
    return ff[:, :, [0, 1, 2, 2, 3, 0]].reshape(-1, 3, 3)


def tube(v):
    return grid(np.concatenate((v, v[:, :1]), axis=1))[:, ::-1]


def roof_and_posts():
    with np.load(P / "lattices.npz") as lattices:
        # Select vertices from the actual upper membrane. The app uses two-sided faces.
        membrane = lattices["3175"].reshape(2, 193, 49, 3)[0]
        assert np.allclose(membrane[0, 0], [62.97, 167.86, 8.01], atol=0.005)
        v = membrane[
            ::4, [0, 1, 2, 4, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36, 39, 42, 44, 46, 47, 48]
        ]
        emit("canopy", "十二跨膜顶", "#fcf0d5", grid(v))
        # Keep the two outer trusses and simplify the interior ribs to their lower chord.
        ribs = lattices["3177"].reshape(13, 2146, 3)
        a = []
        for i, r in enumerate(ribs):
            chords = r[:1460].reshape(2, 73, 10, 3)
            a.append(tube(chords[1, ::6][:, [0, 3, 6, 8]]))
            if i in (0, 12):
                a.append(tube(chords[0, ::6][:, [0, 3, 6, 8]]))
                for rod in r[1460:].reshape(49, 2, 7, 3):
                    a.append(tube(rod[:, [0, 2, 5]]))
        emit("canopy", "弧梁与系杆", "#e3e6e0", np.concatenate(a))
        mesh("canopy", "弧梁与系杆", [(3179, 1)], 0.01)
        # Two arched struts per bay, retaining the actual root and springing.
        a = []
        for post in lattices["3178"].reshape(24, 688, 3):
            for start in (24, 348):
                section = post[start : start + 300].reshape(25, 12, 3)
                a.append(tube(section[::6, ::3]))
        emit("canopy", "分叉支撑", "#f4f0e9", np.concatenate(a))
        mesh("canopy", "分叉支撑", [(3178, [0, 1, 2])], 0.135)
        a = []
        poles = lattices["3181"].reshape(-1, 2, 10, 3)
        for rod in poles:
            if np.linalg.norm(rod[1].mean(0) - rod[0].mean(0)) < 0.6:
                continue
            a.append(tube(rod[:, [0, 3, 6, 8]]))
        emit("canopy", "围网立柱", "#547773", np.concatenate(a))
    # The grandstand fascia is split into 44 extrusion panels. Omit the internal partitions.
    t = data(3239, [0, 2])
    lo, hi = t[:, :, 1].min(), t[:, :, 1].max()
    first = t[t[:, :, 1].max(1) < lo + 2.14]
    assert len(first) == 92
    first[:, :, 1] = np.where(first[:, :, 1] > (lo + 0.05), hi, lo)
    emit("stand", "立柱与上层", "#687d8a", first)
    mesh("stand", "运动剪影", [(3239, [4, 5])], 0.003, cap=378, force="#9eadb6")


def window_id(i, root):
    if root == "◎ 第二学生公寓" and i >= 2161:
        return "dorm-annex"
    if root == "◎ 连廊与楼梯间":
        return "zhongyun" if i < 1273 else "xiwen"
    for prefix, p in [
        ("校门", "south-gate"),
        ("君复体育馆", "gym"),
        ("行政楼", "office"),
        ("蕙兰之厅", "office"),
        ("仲云楼", "zhongyun"),
        ("教学连楼", "zhongyun"),
        ("希文楼", "xiwen"),
        ("实验楼", "qianning"),
        ("达夫", "dafu"),
        ("第一学生公寓", "dorm-1"),
        ("第二学生公寓", "dorm-2"),
        ("食堂", "canteen"),
        ("教师公寓", "staff-apartment"),
        ("鹤琴书院", "heqin"),
        ("游泳馆", "pool"),
        ("田径看台", "stand"),
        ("田径场", "track"),
        ("箴华音乐厅", "music-hall"),
        ("西北运动场", "west-campus"),
        ("花格连桥", "west-campus"),
        ("白色", "west-campus"),
        ("国际部", "west-campus"),
    ]:
        if root.startswith("◎ " + prefix):
            return p
    raise ValueError((i, root))


def windows():
    panels = defaultdict(list)
    total = 0
    for i, o in OBJECTS.items():
        door = "门扇与拉手" in o["name"]
        if not (door or "铝合金窗组" in o["name"]):
            continue
        if any(o["hide"]) or not o["n"]:
            continue
        place = window_id(i, o["root"])
        assert o["materials"][0] == "窗框·暗部"
        raw = TRIANGLES[o["start"] : o["start"] + o["n"]]
        verts = raw[:, :9].astype("d").reshape(-1, 3, 3)
        glass = verts[raw[:, 9] == 1]
        frame = verts[raw[:, 9] == 0].reshape(-1, 3)
        if not len(glass) or not len(frame):
            continue
        edges = (glass[:, :, :2] - np.roll(glass[:, :, :2], 1, 1)).reshape(-1, 2)
        u = edges[np.argmax(np.linalg.norm(edges, axis=1))]
        u = u / np.linalg.norm(u)
        n = np.array([-u[1], u[0]])
        glass = glass.reshape(-1, 3)

        # The glass lies in front of the dark reveal. Choose the corresponding normal.
        def v(points):
            return points[:, :2] @ n

        def centre(x):
            return (x.min() + x.max()) / 2

        if centre(v(glass)) < centre(v(frame)):
            n = -n
            u = -u
        w = frame[:, :2] @ u
        a, b = w.min(), w.max()
        c, d = frame[:, 2].min(), frame[:, 2].max()
        depth = max(v(glass).max() + 0.008, v(frame).max() + 0.008)
        trim = min(v(verts.reshape(-1, 3)).max(), depth + 0.076)
        if not (0.2 < b - a < 42 and 0.1 < d - c < 26):
            raise ValueError((i, a, b, c, d))

        def rect(col, x0, x1, y0, y1, z):
            points = [[*(x * u + z * n), h] for x, h in ((x0, y0), (x0, y1), (x1, y1), (x1, y0))]
            panels[(place, ("入口门扇" if door else "立面窗带"), col)].append(points)

        clr = (
            "#55798f"
            if door
            else ["#78a0b5", "#80a8bb", "#709bb3", "#86acc0"][(int(0.6 * c) + i // 6) % 4]
        )
        rect(clr, a, b, c, d, depth)
        if b - a > 1.95 or door:
            if b - a > 5.6:
                for f in (1 / 3, 2 / 3):
                    m = a + (b - a) * f
                    rect("#ccd4d2", m - 0.04, m + 0.04, c, d, trim)
            else:
                m = (a + b) / 2
                rect("#dce0d9", m - 0.043, m + 0.043, c, d, trim)
        if b - a > 3.2 or door:
            h = d - (d - c) * 0.23
            rect("#dce0d9", a, b, h - 0.04, h + 0.04, trim)
        total += 1
    for k, faces in panels.items():
        emit(*k, np.asarray(faces)[:, [0, 1, 2, 2, 3, 0]])
    print("window and door envelopes", total)


def sport():
    mesh("stand", "看台后南北通道", 3336, 0, force={0: "#ede1c9", 1: "#8b9aa2"})
    mesh("stand", "穿廊与侧阶", [3195, 3201, 3204, 3312, 3313, 3315, 3337], 0.08)
    mesh("stand", "观众坐阶", [3310, 3311], 0.055)
    mesh("stand", "立柱与上层", [3238, (3240, [0, 2])], 0.15)
    mesh("stand", "主席台与大屏", [3302, 3303, 3304], 0.053)
    mesh(
        "stand",
        "看台悬臂顶棚",
        [(3274, [0, 1, 2]), 3275],
        0.001,
        cap=495,
        force={0: "#c6d2d7", 1: "#c3cdd1", 2: "#cfdadc"},
    )
    mesh("canopy", "篮球场", 3161, 0.005)
    mesh("canopy", "篮球架", range(3162, 3174), 0.038)
    roof_and_posts()
    mesh("track", "八道跑道", [(3369, 0)], 0, force="#cd715f")
    mesh("track", "道线", [(3369, [3, 4])], 0.006, force="#fffdf7")
    mesh("track", "草坪与球门", [3370, 3372, 3373], 0.018)
    mesh("track", "内场区", [3374, 3375, 3376, 3377, 3378], 0.02)
    mesh("track", "照明灯杆与小屋", 3379, 0.05)
    mesh("track", "投掷区", 3384, 0.009)
    mesh("track", "助跑区与单杠", [3385, 3386], 0.044)
    mesh("track", "冲刺线", 3387, 0.015)
    mesh("track", "计时门架", [3393, 3394, 3395, 3396], 0.087)
    mesh("flag-plinth", "旗台", [3391, 3392], 0.01)
    mesh(
        "flag-plinth",
        "旗面",
        3389,
        0,
        cap=42,
        force={0: "#6ca388", 1: "#dd543e", 2: "#eec64d", 3: white},
    )
    mesh("ball-courts", "排球场", 3408, 0.015)
    mesh("ball-courts", "挡墙与围网", 3409, 0.1, force={0: "#567976"})


def landscape(zz):
    """A few low-poly proxies at real tree origins. Exclude walkways, landmarks and sightlines."""
    forbidden = S.union_all([S.Polygon(z["polygon"]) for z in zz]).buffer(1.85)
    S.prepare(forbidden)
    tree_data = []
    for i, o in sorted(OBJECTS.items(), key=lambda e: ((e[0] * 7919) % 10889)):
        if any(o["hide"]) or not re.search(r"^(香樟|榉树|常绿阔叶|悬铃木|阶前桂树)(?:\.|$)", o["name"]):
            continue
        x, y, z = o["origin"]
        lo = np.array(o["bounds"][:3])
        hi = np.array(o["bounds"][3:])
        h = hi[2] - z
        if h < 3.5 or not (-244 < x < 284 and 11 < y < 251):
            continue
        if S.contains_xy(forbidden, x, y):
            continue
        if any((xx - x) ** 2 + (yy - y) ** 2 < 9.8**2 for xx, yy in tree_data):
            continue
        r = min(3.1, (hi[0] - lo[0]) * 0.25, (hi[1] - lo[1]) * 0.25, 0.34 * h)
        tree_data.append((x, y))
        offset = (i % 10) * 0.61

        def ring(radius, lvl, sz=6, rot=0):
            a = np.arange(sz) * 2 * pi / sz + offset + rot
            return np.stack(
                [x + radius * np.cos(a), y + radius * np.sin(a), np.full(sz, z + h * lvl)], axis=-1
            )

        # 6 tri bole and 24 tri crown, colour determined by the source species.
        stem = tube(np.stack([ring(0.13, 0, 3), ring(0.085, 0.64, 3)]))
        crown = tube(
            np.stack([ring(0, 0.36), ring(r, 0.55), ring(0.79 * r, 0.83, rot=0.25), ring(0, 1)])
        )
        clr = {
            "香樟": "#8ab790",
            "榉树": "#aaca8f",
            "常绿阔叶": "#80a895",
            "悬铃木": "#97be87",
            "阶前桂树": "#a0bd87",
        }[o["name"].split(".")[0]]
        emit("", "树干", "#a08f76", stem, True)
        emit("", "树冠", clr, crown, True)
        if len(tree_data) >= 120:
            break
    print("scenery trees", len(tree_data))


def output():
    import json
    import os

    zz = zones()
    landscape(zz)
    g = []
    cnt = Counter()
    for (place, part, col, decor), li in chunks.items():
        arr = np.concatenate(li)
        # Drop coincident copies that survive decimation.
        code = np.sort(arr.view("V24").reshape(-1, 3), axis=1)
        keep = np.unique(code, axis=0, return_index=True)[1]
        if len(keep) < len(arr):
            arr = arr[np.sort(keep)]
        item = dict(place=place, part=part, color=col, xyz=arr.ravel().tolist())
        if decor:
            item["decor"] = True
        g.append(item)
        cnt[place] += len(arr)
    full = json.dumps(
        {"groups": g, "zones": zz}, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode("utf8")
    (P / "outdoor.next").write_bytes(full)
    os.replace(P / "outdoor.next", P / "outdoor.json")
    (P / "zones.json").write_text(
        json.dumps(zz, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    print(f"{len(g)} groups | {len(zz)} zones | {len(full):,} bytes | {sum(cnt.values()):,} triangles")
    print("by place", cnt.most_common())
    print("by id", profile.most_common(35))


if __name__ == "__main__":
    public_realm()
    campus()
    sport()
    windows()
    output()
