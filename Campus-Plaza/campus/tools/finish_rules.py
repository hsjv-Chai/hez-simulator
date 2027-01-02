"""Compile source material names to finish families once, before packing.

Both the live campus and the unplaced architectural studies use the same
IDs. No material-name tests run in the browser. An explicit key overrides
the more general naming conventions of the various model revisions.
"""

import json
import re
from pathlib import Path

import numpy as np

families = json.loads(Path(__file__).with_name('finishes.json').read_text())
ids = {name: i for i, name in enumerate(families, 1)}
exact = {key: i for i, keys in enumerate(families.values(), 1) for key in keys}
assert len(exact) == sum(map(len, families.values())) and len(ids) <= 255

# These are the suffixes used by the source scripts, including variants
# ending in a number or an axis. A sign or a window keeps its own shading.
preserve = re.compile(r'标识|标牌|校徽|铭牌|插画|墨纹|纸面|画纸|反光膜|文字|标语|图板|屏幕|灯罩|灯泡|题字|灯珠|页码|书脊|书页|叶片|亮膜|花瓣|标线|白线|玻璃(?!砖)|明窗|透窗|透玻|灯管|发光')
rules = [(ids[family], re.compile(expr)) for family, expr in (
    ('LEATHER', r'皮革|橙皮|皮面|真皮|皮座|坐垫皮'),
    ('TEXTILE', r'织物|布面|帘布|纱帘|棉帘|暗帘|灰帘|红帘|帷幕|呢面|绒面|软包|扪布|酒红布|勃艮第|伞布|地毯|绛红毡|岩灰毯|靠垫|软墙|蓝灰软板'),
    ('RUBBER', r'胶粒|红胶|胶面|场漆|胶地板|拼垫|弹性地面|包管|护垫|球场旧|粗砂|旧补面|活塞垫|防撞|胶地$'),
    ('BARK', r'树皮|树干|枝皮|灰干|木廊细枝|紫褐冬枝|苍老树枝|涂干|白干|棕榈毛干|茶褐冬枝'),
    ('TURF', r'草坡|草地|冬草地|裸土|短草|草坪|草皮|阴阳草|短苔|枯苔|草色老缝|灌木下土|短绒|腐殖土'),
    ('BRUSHED', r'不锈钢|拉丝钢|发纹钢|镀铬|亮钢|抛光钢|拉丝铝|银镜|铝本色|银灰铝|磨砂钢|亮铝'),
    ('ENAMEL', r'铜|锻铁|铁艺|铸铁|铝|烤漆|铸花|钢|灰铁|铁栏|铁条|黑铁|铁花|金属|栏杆|花铁|门把|灯杆|雨棚压条|实色青绿门|白铁|银灰$|门窗框|铁皮|锈铁|铅灰'),
    ('UPRIGHT', r'^(?:黑胡桃|胡桃|面枫|白栎|餐枫|米木|橡木|杉木|漆桐|玫棕)z|木门|实木栏|木柱|木条|木格|木护墙|护墙|木框|饰面木|木板墙|门板|竖纹木|褐框|立板'),
    ('PLANK', r'^(?:黑胡桃|胡桃|面枫|白栎|餐枫|米木|橡木|杉木|漆桐|玫棕)y|木地板|馆地板|拼木|舞台木|拼花地板'),
    ('TIMBER', r'木|胡桃|白桦|榉|白栎|枫|橡|栗褐|柜体|课桌|桌面|木枋|正行(曲栏|飞椽)|椅背|漆桐|玫棕|檐下|椅座|白蜡|榫|樟板'),
    ('GLAZED', r'釉|瓷|抛光|镜黑|磨光|马赛克|玉石|陶盆|钢琴漆|白玉|教室米色地砖|玻璃砖·灰白|云白砖|洗手盆'),
    ('TERRACOTTA', r'陶砖|红砖|面砖|条砖|陶土|立砖|竖砌|墙砖|红褐砖|清水砖|砖[浅褐粉红赭暗]|砖墙|砖柱|暖砂|红陶|劈开砖|砖带|旧砖'),
    ('ROOF', r'筒瓦|陶瓦|脊瓦|底瓦|正行瓦|瓦片|屋面瓦|灰瓦|青瓦|脊灰|盖灰|檐板|瓦[0-9]+$'),
    ('ASPHALT', r'沥青|柏油'),
    ('PAVING', r'水磨石|磨石|花岗|麻石|灰麻|芝麻|铺地|地坪|步道|铺装|凿石|石缝|灰缝|浅缝|砖缝|踢面|踏石|园路|阶面|阶边|台阶|踏步|台基|踏面|石阶|浅阶|石板|石英|石路|汀步|石地|石材|石坪|石面|地砖|桥砖|石灰岩|水泥|混凝土|斧面|火烧面|路板|路缘|路面|卵石|砂岩|粗石|暖砖|台面|院路|碎石|花台|砖面|奶油石|大理石|石灰石|石膏板|墙脚|陶白板|浅灰阶|磨砂砖|平台|水刷石|仿石|泛水|骨料|岩面|砂石|抱鼓|栏石|花池|压顶'),
    ('COLUMN', r'抹灰|抹面|墙漆|暖墙|白墙|粉墙|粉刷|石膏|白灰|象牙墙|墙裙|墙体|柱身|灰柱|涂料|米白墙|吊顶|顶面|顶板|平顶|漆面|白砂|吸声面|凹口背面|蓝灰墙|白柱|暖灰缝|灰顶|墙面|浅顶|乳灰|背墙|食堂白|浅灰墙|吸音板|矿棉板|门廊暖灰|防水砂浆'),
)]


def finish(key, kind):
    if kind in (2, 4, 5, 8, 9, 11, 12, 18, 20, 21, 24):
        return 0
    if key in exact:
        return exact[key]
    # These surfaces already have a distinct base shader classification.
    if kind in (1, 3, 6, 7, 16, 22, 23):
        return 0
    name = key.removeprefix('室内 · ')
    if kind == 13 and name.endswith('z'):
        return ids['UPRIGHT']
    if not preserve.search(name):
        # Strip only the collection prefix, retaining compound material names.
        if name.startswith('J'):
            name = re.sub(r'^J\d+·(?:湖廊·|达夫厅·|圆窗·|廊材·|憩·|塔内·)?', '', name)
        for index, pattern in rules:
            if pattern.search(name):
                return index
    return {13: ids['TIMBER'], 14: ids['ENAMEL'], 15: ids['PAVING'], 17: ids['PAVING']}.get(kind, 0)


def tagged(labels, colors):
    result = colors.copy()
    # Keep the base kind + pavement flag in the low six bits. The packer
    # puts the finish in byte 17 of the existing GLB paint stream.
    result[:, 3] += np.array([finish(k, int(c[3])) * 64 for k, c in zip(labels, colors)], dtype='f')
    return result
