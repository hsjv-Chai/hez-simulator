# SPDX-License-Identifier: GPL-3.0-or-later
"""East reading hall, south entry and forecourt in the independent Dafu study.

V35, 94–218 s. The 42 model can include both north doors at their measured
separation. That span would cross the wing and stairs in the older campus.
Scene 31 keeps its original connected portal, exterior stair and western room.
"""
from math import cos, sin, tau, radians
from random import Random

from mathutils import Vector
from kit import Shape, d, scene
from survey_parts import ball, beam, check_views, colour, cuboid, grain, nearby, require, section, tree
import dafu_gallery as low


TAG = '东段·'
HI, JOIN = 2.840, 2.350
TOP, CAP = 6.222, 6.303
FAR, TURN, RETURN = 12.433, 1.696, 12.657
EAST, END = 14.331, 7.526
PITCH = 5.16552
OPENING = tuple(x+PITCH for x in low.OPENING)
FRONT, SIDE = -.439, -.363
# The two fixed lights use their own, slightly higher, transom.
FIXED = (10.797, 12.396, 13.987)
WINDOWS = (2.414, 4.131, 6.278, 7.385, 8.472, 10.139)
LAMP = ((4.830, 3.737), (7.779, 3.735))
# First through last *noses*, not the invisible joints behind them.
EDGE, TREAD, RISE, APRON = -8.866, .310, .124, 2.786
FOOT, BASE = EDGE-7*TREAD, APRON-8*RISE
LOCAL = '达夫东段仅用于 42。入口和厅内据多向影像，保留西段原高差，门后空间未推演。'
VIEWS = (
    ('正门与门牌', 91, (7.01, -5.414, 4.48), (4.682, .338, 4.351), 21.4),
    ('进门看北墙', 101, (4.916, .392, 4.449), (4.556, 7.233, 4.082), 21.),
    ('转角展陈', 111, (6.261, 3.946, 4.447), (12.413, 3.926, 4.108), 21.1),
    ('东侧短廊', 121, (12.975, .722, 4.488), (13.547, 7.477, 4.083), 21.),
    ('从东厅回望', 131, (11.204, 1.349, 4.471), (3.028, 4.273, 4.146), 21.),
    ('宽阶与雨篷', 141, (-10.271, -11.645, 3.513), (1.571, -5.566, 3.778), 22.))
CUT = {'展厅墙面', '叠级吊顶与收边', '四道轨灯', '两侧展墙示意', '上口红墙与右侧图板',
       '东窗·橙色双人沙发', '东窗·弧架茶几', '花盆和叶片05', '花盆和叶片06', '花盆和叶片08', '花盆和叶片09'}
COURT = {s+str(i) for s in ('折面红伞', '圆桌', '铁艺座椅') for i in (1, 2, 3)}


def shared(name):
    return '参照' not in name and TAG not in name


def part(source, keep=None, convert=None):
    # Operate on whole procedural solids, before any object is linked in 42.
    out = Shape()
    ids = {}
    for i, pt in enumerate(source.verts):
        if keep is not None and not keep(i, *pt):
            continue
        ids[i] = len(out.verts)
        out.verts.append(convert(i, *pt) if convert else pt)
    out.mats = source.mats[:]
    for face, idx, smooth in zip(source.faces, source.indices, source.smooth, strict=True):
        used = [v in ids for v in face]
        require(all(used) or not any(used), 'Dafu solid crosses split')
        if all(used):
            out.faces.append(tuple(ids[q] for q in face))
            out.indices.append(idx)
            out.smooth.append(smooth)
    return out


def shifted(g, x=0., y=0., z=0.):
    return part(g, convert=lambda i, a, b, c: (a+x, b+y, c+z))


class Room:
    """Leave the linked collections intact on 31. Fork only the study's links."""
    def __init__(self, st):
        self.st, self.split, self.local = st, {}, {}

    def __getattr__(self, name):
        return getattr(self.st, name)

    def add(self, group, label, g, origin=None, **kwargs):
        if label=='北墙双扇弧纹磨砂门':
            self.door = g
        if label in CUT or label in COURT:
            self.split[label] = (group, g, origin)
            if not self.st.full:
                return
        if label in ('前庭尺度参照', '树池方位参照'):
            require(kwargs.get('local'), 'Dafu cabinet context shared')
            self.local[label] = g
            return
        return self.st.add(group, label, g, origin, **kwargs)

    def put(self, group, label, g, origin=None, angle=0., note=LOCAL):
        return self.st.add('独立东段·'+group, TAG+label, g, origin, local=True, angle=angle, note=note)

    def finish(self, p):
        import dafu as h
        st = self.st
        require(self.split.keys()==CUT|COURT and h.E==JOIN and h.HI==HI, 'Dafu source changed')
        if st.full:
            names = {st.key+n for n in self.split}
            for (name, local, master), group in tuple(st.groups.items()):
                if local or master or not any(o.name in names for o in group.objects):
                    continue
                keep = [o for o in group.objects if o.name not in names]
                if keep:
                    branch = st.group('独立留用·'+name, local=True)
                    for o in keep:
                        branch.objects.link(o)
                st.s.collection.children.unlink(group)
        q = palette(st.key, p)
        for make in (apron, retain, room, short_hall, glass, ceiling, gallery, furniture, gate, upper_apron):
            make(self, q)
        for label, frame, eye, target, lens in VIEWS:
            st.view(label, frame, eye, target, lens)
        st.s['说明'] += ' 91 起看实尺东门、北墙、东廊及前庭。东厅接西厅处顶标高过渡。'
        st.s['独立东厅'] = LOCAL


def isolated(s, master):
    from dafu import KEY
    for name in CUT|COURT:
        require(KEY+name in master.objects and KEY+name not in s.objects, 'Dafu study split '+name)
    old = scene('01')
    local_views = {KEY+'视角·'+v[0] for v in VIEWS}
    for o in s.objects:
        if TAG in o.name or '参照' in o.name or o.name in local_views:
            require(o.name not in master.objects and o.name not in old.objects, 'Dafu study scope '+o.name)


def palette(key, p):
    q = dict(p)
    for k in ('乳白罩', '灯架铜', '细铜', '软白', '釉面', '背衬', '浅蓝弧膜', '釉砖', '细灰缝', '绯红', '铜框深', '栏衬', '暗边'):
        q[k] = d.materials[key+k]
    for k, a in {
            '枣木': ((.226,.044,.021),.334,.11), '木心': ((.303,.058,.027),.391,.062),
            '门套黑': ((.023,.020,.019),.396), '暗玻': ((.167,.151,.088),.352,.096),
            '蓝腰线': ((.112,.259,.442),.41), '象牙石': ((.713,.628,.487),.58),
            '花台青': ((.025,.059,.106),.216,.16), '弧槽': ((.082,.073,.058),.57),
            '浅红砖': ((.458,.164,.085),.635), '红砖灰': ((.485,.222,.159),.721),
            '哑砖': ((.338,.097,.059),.682), '朱砖': ((.409,.139,.077),.715),
            '楷金': ((.493,.315,.145),.357,.38), '墨绿': ((.025,.048,.038),.397,.17),
            '山石': ((.419,.420,.441),.9), '白石': ((.644,.645,.619),.81),
            '软红': ((.525,.037,.044),.436), '背板': ((.732,.496,.382),.67),
            '织纸': ((.881,.757,.606),.599), '霁蓝': ((.146,.293,.379),.458),
            '暖红': ((.279,.038,.042),.568), '新绿': ((.025,.167,.093),.42),
            '帽沿': ((.766,.741,.707),.53), '淡青': ((.168,.378,.343),.397),
            '外坪': ((.488,.408,.315),.61), '竖面': ((.364,.263,.187),.731)}.items():
        q[k] = colour(key+TAG+k, *a)
    for k in ('枣木', '木心'):
        grain(q[k], 7.3, .00024, .28, (5.5, 5.5, .68))
    for k, s in (('山石', 49.), ('白石', 112.), ('外坪', 173.), ('暖红', 34.), ('背板', 65.)):
        grain(q[k], s, .00118 if k=='山石' else .00039, .48 if k=='山石' else .054 if k=='背板' else .162)
    return q


def retain(st, p):
    def get(label):
        return st.split[label][1]
    walls = get('展厅墙面')
    require(len(walls.verts)==56 and abs(walls.verts[32][0]-JOIN)<1.e-6, 'Dafu east end')
    west = part(walls, lambda i, *pt: i<32 or 40<=i<48)
    cuboid(west, .877, .309, HI, 1.834, .365, 5.536, p['暖墙'])
    st.put('衔接', '西段墙面', west)
    g = get('叠级吊顶与收边')
    require(len(g.verts)==48, 'Dafu ceiling edge')
    st.put('衔接', '西段吊顶', part(g, lambda i, *pt: i<24 or i>=40))
    g = get('四道轨灯')
    require(len(g.verts)==2384 and abs(g.verts[1024][0]-1.561)<.0001, 'Dafu light track')
    st.put('衔接', '西段轨灯', part(g, lambda i, *pt: i<1024 or i>=1788))
    g = get('两侧展墙示意')
    st.put('衔接', '西端展板', part(g, lambda i, x, y, z: x<0))
    g = get('上口红墙与右侧图板')
    panels = part(g, convert=lambda i, x, y, z:
                  (.737+(x-.737)*2.2252/1.418, y, z+.016) if x>0 else (x, y, z))
    st.put('衔接', '红墙和展板全幅', panels,
           note='两门之间图板宽 2.225 米。以线组代替正文，不含肖像。')


def route(samples, full):
    # Same entrance axes and same samples in both studies, projected onto
    # their respective eight treads, the apron, then the unmodified interior.
    for i, (x, y, z) in enumerate(samples):
        if full or i>=49:
            yield x, y, z
        elif i<6:
            yield x, FOOT-.873+i*.149, BASE
        elif i<14:
            yield x, FOOT+(i-5.5)*TREAD, BASE+(i-5)*RISE
        else:
            yy = EDGE+.389+(i-14)*(-.175-EDGE-.389)/34
            yield x, yy, APRON+(2.82821-APRON)*max(0., min(1., (yy+2.154)/1.75))


def apron(st, p):
    # 42 only. The original 31 forecourt and all 9 shade/table/chair objects
    # retain their exact world transforms. Lift their local copies as a group.
    g0 = st.local['前庭尺度参照']
    require(len(g0.verts)==31*8+160, 'Dafu forecourt parts')
    g = part(g0, lambda i, *pt: 144<=i<224,
             lambda i, x, y, z: (x, y, z+BASE-1.55155) if i<192 else (x, y, z))
    cuboid(g, .961, .0975, 2.7255, 1.834, .3065, 5.5305, p['砖面'])
    cuboid(g, -15.93, .095, 5.5335, 1.834, .329, 6.7085, p['砖面'])
    cuboid(g, -15.21, FOOT-11.14, 1.32, 15.281, FOOT, BASE, p['灰石'])
    # Both original door thresholds sit at 2.82821. Blend that 42 mm
    # difference only over the last 1.75 m of the west part of the apron.
    cuboid(g, -15.20, EDGE+TREAD, 1.52, 15.281, -2.154, APRON, p['外坪'])
    profile = ((-2.154, 1.52), (.19, 1.52), (.19, 2.82821), (-.404, 2.82821), (-2.154, APRON))
    g.shell([(-15.20, y, z) for y, z in profile], [(1.834, y, z) for y, z in profile], p['外坪'])
    cuboid(g, 1.834, -2.154, 1.52, 15.281, -.331, APRON, p['外坪'])
    # Dressing along the eastern entrance. V35 rectifications put the
    # transverse joints about 0.64 m apart, with half-depth stair plates.
    pitch = .638
    marks = [-15.20]+[7.819+j*pitch for j in range(-36, 12)]+[15.281]
    for i in range(8):
        y, z = FOOT+i*TREAD, BASE+(i+1)*RISE
        cuboid(g, -15.20, y, 1.53, 15.281, y+TREAD, z-.032, p['竖面'])
        profile = ((y, z-.032), (y+TREAD, z-.032), (y+TREAD, z), (y+.004, z),
                   (y-.006, z-.003), (y-.012, z-.011), (y-.013, z-.019), (y-.009, z-.028))
        for x0, x1 in zip(marks, marks[1:]):
            g.shell([(x0, a, b) for a, b in profile], [(x1, a, b) for a, b in profile], p['外坪'])
            cuboid(g, x0, y, z, x0+.0033, y+TREAD, z+.0007, p['交界'])
    for x in marks[1:-1]:
        cuboid(g, x, EDGE+TREAD, APRON, x+.0032, -.649 if x>1.834 else -2.154,
               APRON+.00068, p['交界'])
    for k in range(13):
        y = -1.363-k*pitch
        if y>EDGE+TREAD:
            cuboid(g, -15.20 if y< -2.154 else 1.834, y, APRON,
                   15.281, y+.0032, APRON+.00062, p['交界'])
    st.st.add('独立场景窗外', '前庭尺度参照', g, local=True,
              note='V35 八级落差约 0.99 米。两处原门槛与东侧石坪相差 42 毫米，沿进门方向接平。')
    trees = shifted(st.local['树池方位参照'], z=BASE-1.55155)
    st.st.add('独立场景窗外', '树池方位参照', trees, local=True, note='42 原树池方位，沿竖向接实测落地标高。')
    for label in sorted(COURT):
        group, a, (x, y, z) = st.split[label]
        st.put(group, label, shifted(a, z=BASE-1.55155), (x, y, z+BASE-1.55155),
               note='三处伞桌保留旧平面位置，仅按独立场景的石坪标高调整。')


def room(st, p):
    from dafu import BACK
    floor, walls, finish, edges = (Shape() for _ in range(4))
    cuboid(floor, JOIN, -.629, APRON, EAST, END, HI, p['石面'])
    cuboid(floor, JOIN, END, APRON, RETURN, BACK, HI, p['石面'])
    cuboid(floor, JOIN, -.331, 1.635, EAST, END, APRON, p['立板'])
    for i in range(20, 32):
        x = -16.48+.99*i
        if x<EAST:
            cuboid(edges, x, -.068, HI, x+.0032, END if x>RETURN else low.PLASTER, HI+.0007, p['交界'])
    for i in range(1, 8):
        y = .165+.99*i
        cuboid(edges, JOIN, y, HI, EAST, y+.0031, HI+.0006, p['交界'])
    for a, b, y in ((WINDOWS[0], WINDOWS[-1], FRONT), (FIXED[0], FIXED[-1], SIDE)):
        cuboid(edges, a, -.628, HI, b, -.009, HI+.0017, p['槽底'])
        cuboid(edges, a, -.642, APRON, b, -.629, HI, p['灰石'])
        cuboid(edges, a, -.646, HI-.013, b, -.638, HI, p['象牙石'])
        for x in (a, b):
            edges.box(x, -.278, HI+.002, .065, .707, .003, p['瓷黑'])
    st.put('地面', '延长磨石和门前石坎', floor)
    st.put('地面', '分仓与门带', edges)
    # Continue the north face, matching the western timber return depth.
    a, b = OPENING
    y, yf = low.PLASTER, low.FRAME_FRONT
    for x0, x1 in ((JOIN, a), (b, 6.274)):
        cuboid(walls, x0, y, HI, x1, BACK, TOP, p['暖墙'])
        cuboid(finish, x0, y-.012, HI, x1, y, HI+.061, p['灰石'])
    cuboid(walls, a, y, HI+2.506, b, BACK, TOP, p['暖墙'])
    cuboid(walls, a, yf+.145, HI, b, BACK, HI+2.506, p['暖墙'])
    for x in (a+.0055, b-.0055):
        walls.box(x, yf+.0725, HI+1.253, .011, .145, 2.506, p['暖墙'])
    # A shallow cased recess for the date panels wraps the inner corner.
    cuboid(walls, 6.274, 7.344, HI, RETURN, BACK, TOP, p['暖墙'])
    cuboid(walls, 6.274, y, 5.399, 12.491, 7.344, TOP, p['暖墙'])
    cuboid(walls, 12.491, TURN, HI, RETURN, 7.344, TOP, p['暖墙'])
    cuboid(walls, FAR-.106, TURN, HI, 12.491, 2.602, TOP, p['暖墙'])
    cuboid(walls, FAR-.106, 2.602, 5.399, 12.491, y, TOP, p['暖墙'])
    cuboid(finish, 6.274, 7.255, HI, 12.441, 7.344, HI+.061, p['灰石'])
    cuboid(finish, FAR-.016, 2.602, HI, 12.491, 7.255, HI+.061, p['灰石'])
    cuboid(finish, FAR-.12, TURN, HI, FAR-.106, 2.602, HI+.061, p['灰石'])
    # The narrower east return is not an entrance to the back of the exhibits.
    cuboid(walls, EAST, SIDE, HI, EAST+.168, 3.063, TOP, p['暖墙'])
    cuboid(walls, EAST, 4.759, HI, EAST+.168, END, TOP, p['暖墙'])
    cuboid(walls, EAST+.098, 3.063, HI, EAST+.168, 4.759, TOP, p['暖墙'])
    cuboid(walls, EAST, 3.063, 5.812, EAST+.098, 4.759, TOP, p['暖墙'])
    cuboid(walls, RETURN, END, HI, EAST+.168, END+.19, TOP, p['暖墙'])
    for x0, x1, start in ((1.834, 2.414, FRONT), (10.139, FIXED[0], FRONT), (FIXED[-1], EAST, SIDE)):
        end = -.094 if start==SIDE else .067
        cuboid(walls, x0, start, HI, x1, end, TOP, p['暖墙'])
        cuboid(finish, x0-.006, start, HI, x1+.006, end+.01, HI+.141, p['瓷黑'])
        cuboid(finish, x0-.004, start, 4.323, x1+.004, end+.004, 4.343, p['瓷黑'])
    # Existing western plaster ends at x 0.877. A plain infill transitions
    # from its shallow timber reveal to the deeper measured pier.
    cuboid(walls, 1.793, .053, HI, 1.834, .099, low.TOP, p['暖墙'])
    house_sign(finish, p)
    cuboid(walls, .923, .003, HI, .961, .309, low.TOP, p['暖墙'])
    st.put('围合', '黄门和展廊收墙', walls)
    st.put('围合', '踢脚和石带', finish)
    st.put('围合', '北墙第二对弧纹门', shifted(st.door, x=PITCH),
           note='实测两处门洞同宽，中心相距 5.166 米。门堂净深 0.404 米，两扇闭合。')


def short_hall(st, p):
    g, door, top = Shape(), Shape(), Shape()
    for a, b in ((-.094, 3.063), (4.759, END)):
        cuboid(g, EAST-.031, a, HI, EAST, b, HI+.148, p['瓷黑'])
        cuboid(g, EAST-.013, a, HI+.148, EAST, b, 4.322, p['釉砖'])
        cuboid(g, EAST-.024, a, 4.322, EAST, b, 4.344, p['瓷黑'])
        for i in range(1, 5):
            z = HI+.148+i*.266
            g.box(EAST-.0138, (a+b)*.5, z, .0018, b-a, .0025, p['细灰缝'])
        for i in range(1, 8):
            y = a+i*.426
            if y<b:
                g.box(EAST-.0137, y, 3.657, .0017, .002, 1.33, p['细灰缝'])
    cuboid(g, EAST-.296, -.097, HI, EAST, END, HI+.002, p['瓷黑'])
    cuboid(g, RETURN, END-.107, HI, EAST, END, HI+.148, p['收口'])
    for y in (.786, .899, 1.01, 1.122):
        g.box(EAST-.027, y, 4.438, .052, .102, .097, p['顶面'])
        g.box(EAST-.056, y, 4.44, .008, .058, .061, p['暖墙'])
    g.box(RETURN+.019, TURN+.098, 4.191, .038, .096, .154, p['暖墙'])
    g.box(RETURN+.045, TURN+.098, 4.203, .014, .064, .101, p['顶面'])
    # Cross on the end wall, split around the central square and its diagonal seams.
    x, z = 12.993, 5.115
    for a, b in ((RETURN+.038, x-.169), (x+.169, EAST)):
        g.box((a+b)*.5, END-.021, z, b-a, .042, .175, p['蓝腰线'])
    for a, b in ((HI+.039, z-.0875), (z+.0875, 5.805)):
        g.box(x, END-.021, (a+b)*.5, .338, .042, b-a, p['蓝腰线'])
        g.box(x, END-.044, (a+b)*.5, .004, .004, b-a, p['门套黑'])
    g.box(x, END-.021, z, .338, .042, .175, p['蓝腰线'])
    for a in (-1, 1):
        beam(g, (x-.159, END-.044, z-a*.085), (x+.159, END-.044, z+a*.085), .0038, .004, p['门套黑'], (0,1,0))
    # Narrow threshold, black safety door with two view slots. No route through it.
    y0, y1 = 3.063, 4.759
    x = EAST
    for u in (y0+.029, y1-.029):
        cuboid(door, x-.013, u-.029, HI+.002, x+.098, u+.029, 5.812, p['门套黑'])
    for h in (5.127, 5.774):
        door.box(x+.033, 3.911, h, .109, y1-y0-.116, .066, p['门套黑'])
    door.box(x+.048, 3.911, 5.45, .021, 1.584, .58, p['暗玻'])
    door.box(x+.044, 3.911, 2.848, .108, 1.58, .012, p['门套黑'])
    for sign in (-1., 1.):
        y = 3.911+sign*.395
        door.box(x+.047, y, 3.97, .091, .781, 2.241, p['门套黑'])
        door.box(x-.002, y, 4.363, .012, .349, .972, p['暗边'])
        door.box(x-.012, y, 4.363, .011, .31, .926, p['暗玻'])
        notice = 3.911+sign*.293
        door.box(x-.004, notice, 4.973, .012, .381, .108, p['绯红'])
        door.box(x-.012, notice+.104, 4.973, .004, .086, .083, p['帽沿'])
        for j in range(2):
            door.box(x-.012, notice-.047, 4.989-.031*j, .004, .166-.06*j, .012, p['帽沿'])
        # V35, 197.4–201 s. Two closer elbows project into the passage.
        # Their pivots sit on the transom and the lower arms meet the leaves.
        elbow = (x-.250, 3.911+sign*.594, 5.155)
        pivot = (x-.034, 3.911+sign*.605, 5.164)
        body = 3.911+sign*.446
        door.box(x-.031, body, 5.062, .066, .246, .048, p['墨钢'])
        door.box(pivot[0], pivot[1], 5.132, .029, .138, .054, p['铝边'])
        door.rod((pivot[0], pivot[1], 5.142), pivot, .016, p['铝边'], 10)
        door.rod((x-.054, body-sign*.093, 5.084), elbow, .008, p['墨钢'], 8)
        door.rod(elbow, pivot, .009, p['铝边'], 8)
        door.rod((elbow[0], elbow[1], 5.142), (elbow[0], elbow[1], 5.168), .014, p['铝边'], 10)
        door.rod((x+.003, 3.911+sign*.063, 3.927), (x-.048, 3.911+sign*.063, 3.927), .028, p['铝边'], 12)
    door.rod((x-.048, 3.844, 3.927), (x-.048, 3.682, 3.927), .012, p['墨钢'], 10)
    g.box(x-.031, 6.823, 4.377, .061, .671, .867, p['栏衬'])
    g.box(x-.065, 6.823, 4.377, .011, .609, .79, p['暗玻'])
    g.box(x-.107, 7.283, HI+.31, .214, .385, .62, p['暖红'])
    g.box(x-.111, 7.283, HI+.631, .222, .393, .022, p['软红'])
    for y in (2.368, 4.776, 6.371):
        top.box((EAST+RETURN)*.5, y, 5.979, EAST-RETURN, .131, .486, p['顶面'])
        top.box((EAST+RETURN)*.5, y+.09, 6.09, EAST-RETURN, .048, .264, p['弧槽'])
    for x in (RETURN+.12, EAST-.12):
        top.box(x, (END+TURN)*.5, 6.059, .239, END-TURN, .326, p['顶面'])
        for y in (2.147, 4.461, 5.962):
            top.rod((x, y, 5.893), (x, y, 5.896), .059, p['软白'], 14)
    st.put('短廊', '蓝饰带和墙裙', g)
    st.put('短廊', '深色门与门弓', door, note='实拍短廊右侧为闭合门，标贴使用色块，门后去向不明。')
    st.put('短廊', '短廊顶梁与嵌灯', top)


STROKES = {**low.LETTERS,
    '浙':'00 11|03 14|08 16|22 42|30 38 29|25 45|59 64 61 90|64 94|84 89',
    '江':'00 11|03 14|08 16|32 82|52 58|28 98',
    '省':'40 43 33|21 03|61 82|73 54 05|25 29 79 75 25|26 76|28 78',
    '达':'10 21|03 13 17 08|17 39 89|32 92|60 64 55 37|65 87',
    '夫':'12 72|04 94|40 45 36 18 09|45 67 89',
    '我':'40 22 02|03 93|20 28 19|05 45|50 63 68 89 98|83 58 39|70 81',
    '有':'01 91|40 34 05|29 24 84 89 79|26 86|28 88',
    '强':'00 30 33 13 05 35 28 19|50 90 92 52 50|44 94 96 46 44|72 78|48 88|87 99',
    '国':'00 80 89 09 00|22 62|24 64|42 47|56 66|17 77',
    '躬':'10 22|18 11 41 49 39|13 43|15 45|07 46|60 90 93 63 55 95 98 89 79',
    '耕':'11 41|02 42|04 44|20 29|24 07|25 47|52 92|54 94|60 65 59|80 89',
    '教':'12 42|20 24|04 54|50 15 06|25 45 27 29 19|08 47|70 54|62 92|83 76 59|64 76 99',
    '育':'40 51|02 92|32 14 84 73|29 25 75 79 69|26 76|28 78',
    '牢':'40 51|03 02 92 93|24 15|24 74|06 96|43 49',
    '记':'00 11|03 13 17 36|40 80 84 44 48 59 89 98',
    '嘱':'01 06 26 21 01|39 42 40 90 92 42|83 54|55 95 96 56 55|59 57 97 99|74 78|68 88',
    '托':'02 32|10 18 09|05 34|91 42|45 94|62 68 79 99 98',
    '忠':'01 05 85 81 01|40 46|17 09|36 38 49 79 88|56 67|87 98',
    '实':'40 51|03 02 92 93|24 35|15 26|50 55 47 19|06 96|67 89',
    '践':'00 30 33 03 00|13 18|05 08|24 34|08 47|42 91|45 94|50 64 78 99 98|85 57 39|70 81',
    '行':'20 01|23 05|15 19|41 81|34 94|74 79 69'}


def write(g, word, origin, right, size, material, vertical=False, thick=.002, stroke=.079):
    # Vector centre strokes only, with no external fonts, images or data.
    u, z = Vector(right), Vector((0., 0., 1.))
    n = u.cross(z)
    for i, char in enumerate(word):
        a = Vector(origin)+(-z if vertical else u)*(i-(len(word)-1)*.5)*size*(1.32 if vertical else 1.234)
        for path in STROKES[char].split('|'):
            pts = [a+(u*(int(c[0])-4.5)+z*(4.5-int(c[1])))*(size/9.) for c in path.split()]
            for v, w in zip(pts, pts[1:]):
                beam(g, v, w, thick, size*stroke, material, n)


def safety(g, p, a, b, y, count):
    mid, w, z = (a+b)/2, b-a, 4.064
    g.box(mid, y, z, w, .017, .173, p['新绿'])
    for side in (-1, 1):
        for t in (-1., 1.):
            g.box(mid, y+side*.0092, z+.072*t, w, .0015, .009, p['帽沿'])
        for j in range(count):
            x, v = a+w*(.5+j)/count, y+side*.0105
            xx = x+side*.269
            g.rod((xx, v-side*.002, z), (xx, v, z), .048, p['米金'], 16)
            g.rod((xx, v, z), (xx, v+side*.0016, z), .035, p['绿条'], 14)
            for k in range(3):
                aa = tau*k/3.
                u, h = xx+.019*sin(aa), z+.019*cos(aa)
                g.rod((u, v+side*.0016, h), (u, v+side*.0027, h), .012, p['米金'], 8)
            write(g, '浙江省杭州第二中学', (x-side*.023, v, z+.014), (-side,0,0),
                  .041, p['帽沿'], thick=.0018, stroke=.087)
            for k in range(5):
                g.box(x-side*(.023+.088*(k-2)), v, z-.032, .073, .0018, .006, p['米金'])


def glass(st, p):
    p = dict(p, 玻璃=single_pane(st.key))
    main = Shape()
    lower, head, cap = HI+.005, 5.452, 6.156
    for xs, y in ((WINDOWS, FRONT), (FIXED, SIDE)):
        primary = xs==WINDOWS
        upper = head if primary else 5.500
        for j, x in enumerate(xs):
            if not (primary and j==3):
                main.box(x, y, (lower+upper)*.5, .067, .101, upper-lower, p['枣木'])
            main.box(x, y, (upper+cap)*.5, .069, .092, cap-upper, p['枣木'])
        for z in (upper, cap):
            main.box((xs[0]+xs[-1])*.5, y, z, xs[-1]-xs[0], .097, .072, p['枣木'])
        for j, (x0, x1) in enumerate(zip(xs, xs[1:])):
            m = (x0+x1)*.5
            main.box(m, y, (upper+cap)*.5, x1-x0-.066, .012, cap-upper-.072, p['玻璃'])
            if primary and j in (1,2,3):
                continue
            a, b = x0+.033, x1-.033
            main.box(m, y, (upper+lower)*.5, b-a, .012, upper-lower-.043, p['玻璃'])
            main.box(m, y, lower+.022, b-a, .088, .044, p['枣木'])
            for sign in (-1, 1):
                main.box(m, y+sign*.014, upper-.042, b-a, .021, .016, p['木心'])
                main.box(m, y+sign*.014, lower+.051, b-a, .021, .016, p['木心'])
            safety(main, p, a, b, y, 2 if primary else 1)
    for pair, a, b in (('外', WINDOWS[1], WINDOWS[2]), ('内', WINDOWS[2], WINDOWS[4])):
        y = FRONT
        for sign, title in ((1, '左'), (-1, '右')):
            g = Shape()
            x0 = a+.04 if sign>0 else b-.04
            w = (b-a)*.5-.046
            hinge = x0+sign*.048
            m = x0+sign*.5*w
            low_z, high_z = lower+.007, head-.042
            h = high_z-low_z
            for x in (x0+sign*.055, x0+sign*(w-.055)):
                g.box(x, y, low_z+h*.5, .11, .081, h, p['枣木'])
                for side in (-1., 1.):
                    g.box(x, y+side*.041, low_z+h*.5, .092, .002, h-.013, p['木心'])
            for z in (low_z+.061, high_z-.061):
                g.box(m, y, z, w-.22, .081, .122, p['枣木'])
                for side in (-1., 1.):
                    g.box(m, y+side*.041, z, w-.222, .002, .101, p['木心'])
            g.box(m, y, low_z+h*.5, w-.22, .012, h-.244, p['玻璃'])
            safety(g, p, m-w*.5+.11, m+w*.5-.11, y, 1)
            for side in (-1., 1.):
                v = y+side*.114
                x = x0+sign*(w-.091)
                g.rod((x, v, 3.477), (x, v, 4.985), .02, p['木心'], 12)
                for z in (3.676, 4.765):
                    g.rod((x, y+side*.032, z), (x, v, z), .018, p['细铜'], 10)
                    g.rod((x, y+side*.042, z), (x, y+side*.056, z), .026, p['铝边'], 12)
                for z in (3.477, 4.985):
                    g.rod((x, v, z-.002), (x, v, z+.002), .019, p['细铜'], 10)
            x = x0+sign*(w-.038)
            g.rod((x, y-.046, 4.064), (x, y+.046, 4.064), .024, p['铝边'], 12)
            main.box(hinge+sign*.048, y, HI+.003, .177, .085, .005, p['铝边'])
            opened = pair=='外'
            ob = st.put('入口', ('入厅' if opened else '东窗')+title+'扇', g, (hinge, y, lower),
                        radians(sign*85.8) if opened else 0.,
                        '一对向内开、另一对闭合。依据开扇边和倒影外门中线估计角度。门扇可绕各自局部 Z 轴转动。')
            ob['东门转轴'] = 85.8*sign if opened else 0.
    st.put('入口', '外窗与通长上亮', main)
    g = Shape()
    g.box(2.112, -.705, 5.093, .292, .037, 1.088, p['暗边'])
    g.box(2.112, -.729, 5.093, .274, .012, 1.068, p['墨绿'])
    write(g, '达夫图书馆', (2.112, -.738, 5.093), (1,0,0), .153, p['米金'], True, .006, .073)
    for x in (1.989, 2.235):
        for z in (4.589, 5.597):
            g.rod((x, -.733, z), (x, -.7385, z), .005, p['铝边'], 8)
    g.box(6.023, FRONT+.081, 5.649, .371, .065, .151, p['墨钢'])
    for x in (5.916, 6.039, 6.097):
        g.box(x, FRONT+.116, 5.649, .049, .006, .066, p['新绿'])
    st.put('入口', '铜字门牌和方向灯', g, note='竖匾约 0.28×1.07 米。手绘公开题名，腰线小标志示意。')


def ceiling(st, p):
    slab, g, lights = Shape(), Shape(), Shape()
    from dafu import BACK
    cuboid(slab, JOIN, FRONT+.043, TOP, RETURN, BACK, CAP, p['顶面'])
    cuboid(slab, RETURN, SIDE+.044, TOP, EAST, END, CAP, p['顶面'])
    # V35 shows a light cross-beam, not a ceiling step. The change in level
    # at the joint is confined to that beam, preserving the old west section.
    cuboid(slab, JOIN, .067, low.TOP, JOIN+.084, low.PLASTER, TOP, p['顶面'])
    cuboid(slab, JOIN, .067, 5.892, 2.961, low.PLASTER, TOP, p['顶面'])
    cuboid(slab, 2.961, 1.983, 5.944, 3.143, 5.466, TOP, p['顶面'])
    cuboid(slab, 3.143, 1.983, 6.055, 3.232, 5.466, TOP, p['弧槽'])
    for x0, x1, y in ((2.414, 10.139, FRONT), (FIXED[0], FIXED[-1], SIDE)):
        cuboid(g, x0, y+.047, 5.861, x1, .069, TOP, p['顶面'])
        cuboid(g, x0, .069, 5.784, x1, .157, TOP, p['顶面'])
        cuboid(g, x0, .157, 5.946, x1, .723, TOP, p['顶面'])
        count = round((x1-x0)/1.47)
        for j in range(count):
            x = x0+(x1-x0)*(j+.5)/count
            g.rod((x, .42, 5.942), (x, .42, 5.946), .06, p['铝边'], 14)
            g.rod((x, .42, 5.939), (x, .42, 5.942), .049, p['软白'], 14)
    for sign, y in ((-1., 1.574), (1., 5.876)):
        for x0, x1 in ((2.961, 10.411), (11.281, 12.254)):
            width = x1-x0
            cx = (x1+x0)*.5
            g.box(cx, y, 6.179, width, .208, .086, p['弧槽'])
            n = round(width/.069)
            for i in range(n):
                g.box(x0+(i+.5)*width/n, y, 6.107, .037, .204, .058, p['收口'])
            for offset, w in ((.355, .503), (-.235, .262)):
                g.box(cx, y+sign*offset, 6.072, width, w, .30, p['顶面'])
            g.box(cx, y-sign*.418, 6.161, width, .102, .122, p['弧槽'])
            for i in range(max(1, round(width/1.282))):
                x = x0+(i+.5)*width/max(1, round(width/1.282))
                g.rod((x, y+sign*.362, 5.917), (x, y+sign*.362, 5.922), .053, p['铝边'], 12)
                g.rod((x, y+sign*.362, 5.913), (x, y+sign*.362, 5.917), .042, p['软白'], 12)
    cuboid(g, 10.411, .966, 5.884, 11.281, 6.483, TOP, p['顶面'])
    for x in (10.368, 11.333):
        g.box(x, 3.717, 6.144, .086, 3.42, .156, p['弧槽'])
    for i in range(6):
        y = 1.376+i*.946
        g.rod((10.813, y, 5.879), (10.813, y, 5.884), .064, p['铝边'], 14)
        g.rod((10.813, y, 5.873), (10.813, y, 5.879), .05, p['软白'], 14)
    cuboid(g, 2.961, 6.484, 5.941, 12.266, low.PLASTER, TOP, p['顶面'])
    cuboid(g, 12.254, 1.752, 5.941, 12.327, 6.484, TOP, p['顶面'])
    for xs, ys, east in (((6.522, 7.767, 8.646, 9.801, 10.711), (6.808,), False),
                         ((2.523, 3.147), (6.807,), False),
                         ((11.964,), (3.329, 4.124, 4.838, 5.514, 6.101, 6.659), True)):
        cx, cy = (xs[0]+xs[-1])/2, (ys[0]+ys[-1])/2
        z = TOP if east else 5.941
        lights.box(cx, cy, 5.904, xs[-1]-xs[0]+.262 if not east else .044,
                   ys[-1]-ys[0]+.252 if east else .044, .074, p['暖墙'])
        for x in xs:
            for y in ys:
                if east:
                    lights.rod((x, y, 5.941), (x, y, z), .012, p['顶面'], 8)
                a = Vector((x, y, 5.824))
                b = a+Vector((.091 if east else 0., 0. if east else .092, -.139))
                lights.rod((x, y, 5.878), a, .014, p['铝边'], 8)
                lights.rod(a, b, .041, p['顶面'], 14)
                lights.rod(b, a+(b-a)*1.017, .035, p['软白'], 14)
    cluster = Shape()
    for x, y in LAMP:
        low.chandelier(cluster, p, x, y)
    st.put('顶面', '两盏六臂吊灯', shifted(cluster, z=TOP-low.TOP))
    st.put('顶面', '高厅过梁和顶板', slab, note='西厅标高沿旧模型，东厅据实拍。x2.35 梁内的顶高变化仅为两种标高的过渡。')
    st.put('顶面', '高厅格栅和嵌灯', g)
    st.put('顶面', '三道轨灯', lights)


STROKES.update({
    '扬':'02 32|10 18 09|05 34|41 81 43 94 98 89 79|54 26|74 57 39',
    '弘':'00 40 43 13 05 45 38 29 19|70 54 48 98 85',
    '家':'40 51|03 02 92 93|23 73|43 14|34 56 58 49 39|35 16|46 18|76 56 79 99',
    '坛':'03 33|10 18|08 37|41 81|34 94|64 48 98 86',
    '精':'10 19|02 12|31 22|04 34|14 07|14 37|41 91|42 92|34 94|60 64|59 55 85 89 79|56 86|58 88',
    '神':'10 21|03 33 05|14 19|24 36|42 47 87 82 42|44 84|60 69'})


def gallery(st, p):
    wall, art, letters = Shape(), Shape(), Shape()
    cuboid(wall, 6.274, 7.273, HI+.061, FAR, 7.344, 5.399, p['背板'])
    cuboid(wall, FAR, 2.602, HI+.061, 12.491, 7.344, 5.399, p['背板'])
    for x0, x1 in ((6.039, 6.971), (8.765, FAR-.106)):
        cuboid(wall, x0, low.PLASTER-.008, 5.553, x1, low.PLASTER, 5.573, p['绯红'])
    cuboid(wall, 6.039, low.PLASTER-.008, HI+.061, 6.059, low.PLASTER, 5.553, p['绯红'])
    for y0, y1 in ((2.373, 4.614), (6.481, low.PLASTER)):
        cuboid(wall, FAR-.114, y0, 5.553, FAR-.106, y1, 5.573, p['绯红'])
    cuboid(wall, FAR-.114, 2.373, HI+.061, FAR-.106, 2.393, 5.553, p['绯红'])
    for x, t in ((7.419, '牢记嘱托'), (8.302, '忠实践行')):
        write(letters, t, (x, low.PLASTER-.009, 5.564), (1,0,0), .152, p['楷金'], thick=.018, stroke=.112)
    for y, t in ((6.018, '躬耕教坛'), (5.084, '强国有我')):
        write(letters, t, (FAR-.115, y, 5.564), (0,-1,0), .152, p['楷金'], thick=.018, stroke=.112)
    write(letters, '践行弘扬教育家精神', (FAR-.033, 5.071, 5.102), (0,-1,0),
          .126, p['暖红'], thick=.014, stroke=.107)
    rng = Random(214)
    def bar(side, u, z, w, h, d, t, colour):
        if side:
            art.box(FAR-d-t*.5, u, z, t, w, h, p[colour])
        else:
            art.box(u, 7.273-d-t*.5, z, w, t, h, p[colour])
    def lines(side, u, z, w, h, n, delta, colour):
        for i in range(n):
            width = w*rng.uniform(.686, .996)
            bar(side, u+(w-width)*(.5 if side else -.5), z-i*h, width, .012, delta, .0035, colour)
    def print_panel(side, u, z, w, h, theme):
        # Warm mounts and grouped colour fields stand for photos and archives.
        bar(side, u, z, w, h, 0., .021, '暖红' if theme else '暗边')
        colors = ('朱砂','绯红','背板','纸面') if theme else ('墨钢','霁蓝','纸面','背衬')
        for j in range(4):
            hh = h*rng.uniform(.293,.868)
            bar(side, u+(j-1.5)*w*.232, z+.432*h-hh*.5, w*.231, hh, .021, .004, colors[(j+int(u))%4])
        lines(side, u, z-h*.196, w*.832, h*.082, 3, .026, '纸面' if theme else '暖墙')
    # North. One prose tablet, a group of four pictures, and the press column.
    bar(False, 7.105, 4.566, .992, 1.397, 0., .024, '楷金')
    bar(False, 7.105, 4.566, .942, 1.348, .024, .009, '织纸')
    lines(False, 7.105, 5.153, .842, .044, 27, .033, '暗边')
    for u, z, w, h in ((8.415, 4.939, 1.156, .713), (9.476, 4.639, .813, .478),
                       (8.429, 4.009, .782, .497), (9.249, 4.009, .821, .497)):
        print_panel(False, u, z, w, h, False)
        if u<9.3:
            bar(False, u, z-h/2-.077, w, .114, 0., .019, '楷金')
            lines(False, u, z-h/2-.056, w*.82, .032, 2, .019, '深墨')
    bar(False, 9.469, 5.142, .805, .309, 0., .019, '暖红')
    lines(False, 9.469, 5.235, .677, .048, 5, .019, '织纸')
    bar(False, 10.496, 5.026, .432, .062, 0., .013, '暖红')
    bar(False, 11.11, 4.932, 1.634, .008, 0., .012, '暖红')
    for x, z, w, h in ((10.642, 4.614, .517, .327), (10.642, 4.073, .618, .549),
                       (11.251, 4.362, .438, .864), (11.849, 4.444, .481, .426)):
        bar(False, x, z, w, h, 0., .016, '织纸')
        lines(False, x, z+.412*h, w*.784, .046, round(h*.71/.046), .016, '暗边')
        bar(False, x, z-.255*h, w*.553, h*.224, .0195, .003, '灰石')
    # East return. The dates alternate above and below a continuous brass line.
    bar(True, 4.9275, 4.186, 4.651, .077, 0., .019, '细铜')
    bar(True, 5.071, 5.023, 1.41, .012, 0., .025, '绯红')
    for y in (5.435, 4.721):
        lines(True, y, 4.947, .636, .065, 3, 0., '展板')
    print_panel(True, 6.536, 4.953, .954, .491, True)
    print_panel(True, 3.736, 4.636, .917, .715, True)
    print_panel(True, 3.142, 3.762, .896, .462, True)
    for i in range(5):
        u = 6.691-.691*i
        bar(True, u, 3.521, .319, .034, 0., .011, '暖红')
        lines(True, u, 3.449, .529, .045, 4, 0., '展板')
    for i, year in enumerate(range(2013, 2026)):
        upper = i%2==0 and i!=12
        u = 6.848-.471*(i//2) if upper else 6.703-.471*(i//2)
        z = 4.536 if upper else 4.009
        bar(True, u+.128, 4.393 if upper else 3.963, .012, .338, 0., .014, '细铜')
        for col, char in enumerate(str(year)):
            mask = ('abcdef', 'bc', 'abdeg', 'abcdg', 'bcfg', 'acdfg', 'acdefg', 'abc', 'abcdefg', 'abcdfg')[int(char)]
            for seg, du, dz, w, h in (('a',0,.032,.032,.008), ('b',1,.016,.008,.032),
                    ('c',1,-.016,.008,.032), ('d',0,-.032,.032,.008), ('e',-1,-.016,.008,.032),
                    ('f',-1,.016,.008,.032), ('g',0,0,.032,.008)):
                if seg in mask:
                    bar(True, u-(col-1.5)*.048-du*.014, z+dz, w, h, 0., .008, '暖红')
        if i!=12:
            lines(True, u-.046, z-.074, .239, .033, 2, 0., '展板')
    st.put('展陈', '两面嵌板和红色收线', wall)
    st.put('展陈', '图文分组与年表', art, note='实拍年份与版块位置，框内用色块和线组概括，未取用人物和通告图文。')
    st.put('展陈', '展墙铜字和红字', letters, note='据两面展墙可辨的公开标题手拟轮廓。')


def bromeliad(g, p, x, y, z, rng):
    low.foliage(p)
    g.rod((x, y, z), (x, y, z+.034), .161, p['暗边'], 24, .188)
    g.rod((x, y, z+.034), (x, y, z+.531), .165, p['细铜'], 28, .185)
    for j in range(4):
        h = (.048, .067, .492, .508)[j]
        g.rod((x, y, z+h), (x, y, z+h+.008), .188 if j>1 else .174, p['黄铜'], 26)
    g.rod((x, y, z+.523), (x, y, z+.533), .178, p['花土'], 24)
    for i in range(39):
        a = 2.4*i+rng.uniform(-.27, .25)
        t = i/38.
        root = Vector((x,y,z+.53))+low.direction(a)*(.071-.04*t)
        low.blade(g, p, root, a, .266-.128*t, .096+.246*t, .102, .046, a,
                  low.shade_leaf(p, rng, i>26))
    for j in range(3):
        u = Vector((x,y,z+.531))+low.direction(j*tau/3)*.054
        t = u+Vector((.011, -.023, .274+.037*j))
        g.rod(u, t, .009, p['深青叶'], 8)
        for i in range(12):
            a, k = 2.4*i+.494*j, i/12.
            low.blade(g, p, t+low.UP*(k*.053), a, .074-.049*k, .05+.047*k, .016, .025,
                      a+.28*j, p['软红' if (i+j)%3 else '绯红'])


def furniture(st, p):
    rng = Random(9122)
    for label in ('东窗·橙色双人沙发', '东窗·弧架茶几'):
        item = st.split[label][1]
        st.put('家具', label, shifted(item, x=8.654+.133, y=.192-.772))
    # Pot centres resected from the floor contacts, adjusted for mature leaves.
    for i, (x, y, r, h, kind) in enumerate((
            (2.112, 6.728, .165, .897, 0), (6.668, 6.835, .184, .784, 0),
            (2.456, .957, .218, 1.74, 2), (6.684, .356, .159, .735, 0),
            (10.112, .621, .231, 1.831, 3), (13.685, .095, .142, .68, 0),
            (8.255, 6.849, 0., 0., 1), (11.958, 6.866, 0., 0., 1),
            (11.987, 1.925, 0., 0., 1))):
        g = Shape()
        if kind==1:
            bromeliad(g, p, x, y, HI, rng)
        else:
            low.plant(g, p, kind, x, y, HI, r, h, rng)
        st.put('绿植', '室内花盆%02d'%(i+1), g, note='盆底落点按多帧地面反投，小幅调整叶丛与门扇间距。')


def courses(g, p, u0, u1, z0, z1, plane, side, rng):
    # Exposed face of brick piers and side return. Keep the headers continuous.
    row = .061
    n = round((z1-z0)/row)
    row = (z1-z0)/n
    for j in range(n):
        z = z0+(j+.5)*row
        a = u0-(.107 if j%2 else 0.)
        while a<u1-.006:
            b = min(u1, a+.218)
            left, right = max(u0, a)+.001, b-.002
            a += .218
            if right-left<.009:
                continue
            shade = rng.choice(('浅红砖', '朱砖', '哑砖', '砖面', '砖面', '朱砖', '砖面'))
            u = (left+right)/2
            if side:
                g.box(plane-.005, u, z, .01, right-left, row-.004, p[shade])
            else:
                g.box(u, plane-.005, z, right-left, .01, row-.004, p[shade])


def gate(st, p):
    a, g, canopy = Shape(), Shape(), Shape()
    rng = Random(4321)
    base, lintel, crest = 2.947, 6.192, 6.871
    for left, right, y in ((1.834, 2.414, FRONT), (10.139, FIXED[0], FRONT), (FIXED[-1], EAST, SIDE)):
        cuboid(a, left, -.704, APRON, right, y, base, p['象牙石'])
        cuboid(a, left, -.678, base, right, y, lintel, p['红砖灰'])
        courses(g, p, left, right, base, lintel, -.678, False, rng)
    cuboid(a, 1.834, -.678, lintel, EAST, FRONT, crest, p['红砖灰'])
    cuboid(a, EAST, -4.789, APRON, EAST+.447, -.678, base, p['象牙石'])
    cuboid(a, EAST, -4.789, base, EAST+.447, -.678, crest, p['红砖灰'])
    cuboid(a, EAST, -.678, APRON, EAST+.447, SIDE, crest, p['红砖灰'])
    courses(g, p, EAST, EAST+.447, base, crest, -4.789, False, rng)
    courses(g, p, -4.789, -.678, base, crest, EAST, True, rng)
    courses(g, p, 1.834, EAST, lintel, crest, -.678, False, rng)
    cuboid(a, 1.834, FRONT, TOP, JOIN, .329, crest, p['砖面'])
    cuboid(a, 1.834, .067, low.TOP, JOIN, .26, TOP, p['顶面'])
    cuboid(a, 1.834, .26, 5.533, JOIN, .329, TOP, p['顶面'])
    cuboid(a, JOIN, FRONT, CAP, EAST, .329, crest, p['砖面'])
    cuboid(a, FIXED[0], FRONT, lintel, EAST, SIDE, CAP, p['红砖灰'])
    cuboid(a, JOIN, FRONT, TOP, FIXED[0], FRONT+.043, CAP, p['顶面'])
    cuboid(a, 12.657, SIDE, TOP, EAST, SIDE+.044, CAP, p['顶面'])
    cuboid(a, -15.93, -.678, 6.107, 1.834, .095, crest, p['红砖灰'])
    cuboid(a, -15.93, .095, 6.7085, 1.834, .329, crest, p['红砖灰'])
    courses(g, p, -15.93, 1.834, 6.107, crest, -.678, False, rng)
    cuboid(a, 1.834, FRONT, APRON, JOIN, -.12, HI, p['象牙石'])
    # The independent context references the glass overhang visible on the
    # western approach. Limit its east end to the pier between the two bays.
    x0, x1, y0, y1, z = -13.676, 10.652, -2.633, -.688, 6.669
    length = x1-x0
    canopy.rod((x0, y0, z+.066), (x1, y0, z+.066), .123, p['帽沿'], 22)
    cuboid(canopy, x0, y0, z, x1, y0+.208, z+.224, p['顶面'])
    cuboid(canopy, x0, y1-.108, z, x1, y1+.01, z+.204, p['帽沿'])
    count = 20
    width = (length-.16)/count
    for i in range(count+1):
        x = x0+.08+i*width
        cuboid(canopy, x-.08, y0+.208, z, x+.08, y1-.108, z+.208, p['顶面'])
        if i!=count:
            cuboid(canopy, x+.08, y0+.208, z+.197, x+width-.08, y1-.108, z+.21, p['玻璃'])
        if i%2==0:
            canopy.rod((x, y1-.108, z+.074), (x, y1+.102, z+.074), .042, p['铝边'], 10)
    st.put('外墙', '两跨入口与侧翼', a)
    st.put('外墙', '红砖错缝与转角', g)
    st.put('外墙', '玻璃雨篷和圆管', canopy, note='外庭参照雨篷。东端据台阶和玻璃门共帧，西向长度及分格为估计。')
    garden(st, p, rng)


def garden(st, p, rng):
    low.foliage(p)
    stone, flora, shrubs = Shape(), Shape(), Shape()
    contour = [(12.497, -.741), (12.474, -4.941), (12.489, -5.053), (12.546, -5.104),
               (12.937, -5.097), (13.407, -5.071), (13.944, -5.179), (14.205, -5.201),
               (14.292, -5.148), (14.318, -5.059), (14.318, -.741)]
    z = APRON+.044
    section(stone, contour, APRON, z, p['白石'])
    for (x, y), (u, v) in zip(contour, contour[1:]+[contour[0]]):
        beam(stone, (x,y,z-.018), (u,v,z-.018), .053, .015, p['墨钢'], (0,0,1))
    # Four pale rocks, the two ochre inlays and the dark steel edge.
    for x, y, a, b, h, lean in ((12.742,-1.488,.135,.246,.263,.007),
                                (12.874,-2.386,.223,.406,.622,-.139),
                                (12.808,-3.427,.236,.408,.455,.214),
                                (12.734,-4.727,.129,.215,.244,-.066)):
        n = 10
        rings = []
        for j, t in enumerate((0., .21, .52, .818, .978)):
            r = (1., .889, .664, .368, .134)[j]
            rings.append([(x+a*r*rng.uniform(.82, 1.07)*cos(tau*i/n),
                           y+b*r*rng.uniform(.74, 1.133)*sin(tau*i/n)+lean*t,
                           z+h*t+rng.uniform(-.021, .011)*(j>0)) for i in range(n)])
        faces = [(j*n+i, j*n+(i+1)%n, j*n+n+(i+1)%n, j*n+n+i)
                 for j in range(len(rings)-1) for i in range(n)]
        faces.extend((tuple(reversed(range(n))), tuple(range(4*n, 5*n))))
        stone.solid(sum(rings, []), faces, p['山石'], range(4*n))
    for x, y in ((12.664,-1.963), (12.724,-4.161), (13.66,-4.909)):
        shape = []
        for i in range(23):
            a = tau*i/23.
            r = rng.uniform(.8,1.18)
            shape.append((x+.113*r*cos(a), y+.189*r*sin(a)))
        section(stone, shape, z, z+.005, p['楷金'])
    for i in range(145):
        x = rng.uniform(12.512, 12.912)
        y = rng.uniform(-4.955,-.781)
        r = rng.uniform(.006,.017)
        ball(stone, x, y, z+.001, r, r*.81, r*.506, p['象牙石' if i%5 else '山石'], 5, 3)
    for i, (x, y, h, width, tone) in enumerate((
            (13.905,-1.061,1.277,.38,'豆青叶'), (13.909,-1.757,1.702,.427,'新芽'),
            (13.916,-2.398,1.526,.401,'墨绿叶'), (13.923,-3.003,1.381,.43,'新芽'),
            (13.882,-3.741,1.33,.444,'豆青叶'), (13.988,-4.437,.826,.326,'暗叶'),
            (13.454,-1.355,1.172,.342,'深青叶'), (13.377,-1.937,.925,.278,'绯红'),
            (13.412,-2.664,1.281,.486,'暗叶'), (13.386,-3.443,1.034,.409,'新芽'),
            (13.556,-4.131,.864,.332,'暗叶'), (13.48,-4.628,.382,.259,'豆青叶'),
            (13.079,-1.043,.557,.25,'暖红'), (13.083,-1.745,.497,.241,'楷金'),
            (13.153,-2.212,.424,.184,'豆青叶'), (13.142,-2.942,.738,.266,'新芽'),
            (13.103,-3.691,.485,.238,'朱砂'), (13.108,-4.307,.472,.211,'暖红'))):
        x = min(x, 14.296-.928*width)
        root = low._pot(flora, p, x, y, z, min(.168, h*.222), min(.239, h*.31), p['釉面'])
        crown = Vector((x, y, z+h*.777))
        flora.rod(root, crown, .014, p['枝皮'], 7, .008)
        for j in range(25):
            a = 2.402*j+rng.uniform(-.22, .24)
            t = j/24.
            centre = root.lerp(crown, .23+.728*t)
            petiole = centre+low.direction(a)*width*(.364-.206*t)
            flora.rod(centre, petiole, .0036, p['枝皮'], 5, .002)
            mat = p[tone] if j%3 else low.shade_leaf(p, rng, j>15)
            low.blade(flora, p, petiole, a, width*(.684-.179*t),
                      h*(-.133+.344*t), h*(.102-.064*t), min(.079, width*.193),
                      a+i*.142, mat)
    # Two glazed blue pots in the same oblique shot. Both are outside the
    # pivot sweep and retain the open facing of the entry sign.
    for x, y in ((.713,-1.096), (10.32,-1.146)):
        foot = APRON+(2.82821-APRON)*(y+2.154)/1.75 if x<1.834 else APRON
        root = low._pot(shrubs, p, x, y, foot, .214, .264, p['花台青'], False)
        shrubs.rod(root, root+low.UP*.28, .025, p['枝皮'], 10, .017)
        for j in range(146):
            a, t = 2.4*j, j/145.
            u = low.direction(a)
            tip = root+low.UP*(.131+.321*t)+u*(.394*(1.-t*t)**.5)
            start = tip-u*.069-low.UP*.022
            shrubs.rod(root+low.UP*.144, start, .0062, p['墨绿叶'], 5, .002)
            low.blade(shrubs, p, start, a, .083, rng.uniform(.016,.072),
                      .018, .048, a, low.shade_leaf(p, rng))
    # Keep the rear row in front of the return and clear of the glazing.
    def margin(a, stop):
        return a if a<stop-.053 else stop-.053+.23*(a-stop+.053)
    flora.verts = [(margin(x, EAST-.031), margin(y, -.769), z) for x, y, z in flora.verts]
    st.put('外墙', '白砾与四块景石', stone, note='组合花台按多帧同位角点，黄白砾石纹理概括。')
    st.put('外墙', '入口盆栽群', flora, note='按实拍丛高与叶形分组，盆数和株位为估计。')
    st.put('外墙', '两处蓝釉盆', shrubs)


BANDS = ((-10.257, -6.612), (-5.978, -2.337), (-1.853, 1.814),
         (2.418, 6.036), (6.529, 10.105), (10.708, 13.869))


def brick_finish(name, side):
    # The high band is seen at a distance. Continue the same 61 mm coursing
    # without modelling several thousand additional bricks behind the eaves.
    mat = colour(name, (.425,.143,.076), .713)
    t = mat.node_tree
    if t.nodes.get('Dafu bond'):
        return mat
    def node(label, x, y):
        n = t.nodes.new('ShaderNode'+label)
        n.location = (x,y)
        return n
    xyz = node('SeparateXYZ', -862, 160)
    t.links.new(node('NewGeometry', -1060, 160).outputs['Position'], xyz.inputs[0])
    uv = node('CombineXYZ', -646, 160)
    t.links.new(xyz.outputs[1 if side else 0], uv.inputs[0])
    t.links.new(xyz.outputs[2], uv.inputs[1])
    brick = node('TexBrick', -443, 160)
    brick.name = 'Dafu bond'
    brick.offset, brick.offset_frequency = .5, 2
    t.links.new(uv.outputs[0], brick.inputs[0])
    for key, value in (('Color1', (.448,.161,.084,1.)), ('Color2', (.337,.099,.055,1.)),
                       ('Mortar', (.487,.224,.161,1.)), ('Scale', 1.), ('Mortar Size', .00198),
                       ('Mortar Smooth', .71), ('Brick Width', .218), ('Row Height', .061)):
        brick.inputs[key].default_value = value
    bs = next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    t.links.new(brick.outputs[0], bs.inputs['Base Color'])
    bump = node('Bump', -208, -151)
    bump.invert = True
    bump.inputs['Strength'].default_value = .428
    bump.inputs['Distance'].default_value = .0032
    t.links.new(brick.outputs[1], bump.inputs['Height'])
    t.links.new(bump.outputs[0], bs.inputs['Normal'])
    return mat


def upper_apron(st, p):
    high, glass, ties = Shape(), Shape(), Shape()
    front = brick_finish(st.key+TAG+'砖墙横向', False)
    side = brick_finish(st.key+TAG+'砖墙返面', True)
    left, a, b, sill = -15.93, 9.756, 10.412, 11.529
    cuboid(high, left, -.688, 6.871, EAST, -.451, a, front)
    for x0, x1 in BANDS:
        cuboid(high, left, -.688, a, x0, -.451, b, front)
        cx, w = .5*(x0+x1), x1-x0
        glass.box(cx, -.51, .5*(a+b), w, .014, b-a, p['暗玻'])
        for j in range(4):
            glass.box(x0+.034+(w-.068)*j/3, -.539, .5*(a+b), .068, .072, b-a, p['栏衬'])
        for h in (a+.023, b-.023):
            glass.box(cx, -.54, h, w, .074, .046, p['帽沿'])
        glass.box(cx, -.618, a+.012, w, .179, .024, p['栏衬'])
        left = x1
    cuboid(high, left, -.688, a, EAST, -.451, b, front)
    cuboid(high, -15.93, -.688, b, EAST, -.451, sill, front)
    cuboid(high, -15.93, -.725, sill, EAST, -.423, 12.61, p['帽沿'])
    for h in (11.624, 12.137, 12.584):
        high.box((EAST-15.93)*.5, -.728, h, EAST+15.93, .01, .02, p['暗边'])
    cuboid(high, EAST, -4.789, 6.871, EAST+.447, SIDE, 16.789, side)
    cuboid(high, EAST, -4.802, 6.871, EAST+.447, -4.789, 16.789, front)
    for i in range(15):
        x = -12.985+1.665*i
        ties.box(x, -.713, 8.081, .118, .05, .129, p['铝边'])
        ties.rod((x,-.747,8.08), (x,-.798,8.08), .054, p['墨钢'], 10)
        ties.rod((x,-.765,8.08), (x,-2.518,6.875), .021, p['铝边'], 10)
    st.put('外墙', '雨篷上方砖带与侧翼', high, note='仅 42 外庭近景参照，延至实拍窗带与压边。未推断上层内室及远处邻楼。')
    st.put('外墙', '六组横高窗', glass)
    st.put('外墙', '雨篷斜拉杆', ties, note='外庭斜拉杆以多帧可见部分的间距估排。')


def east_route(offset=0.):
    """Entry from the eastern flight to the second yellow door."""
    for i in range(5):
        yield 5.199+offset, FOOT-.744+i*.151, BASE
    for i in range(8):
        yield 5.199+offset, FOOT+(i+.5)*TREAD, BASE+(i+1)*RISE
    for i in range(52):
        yield 5.199+offset, EDGE+.368+(-.74-EDGE-.368)*i/51, APRON
    for i in range(50):
        y = -.535+.158*i
        yield 5.199+offset-.765*max(0., min(1., (y-1.42)/2.33)), y, HI


def cross_route(offset=0.):
    """Through the hall, across the window return, up to the blue band."""
    for i in range(66):
        yield -.45+i*(11.259+.45)/65, 3.138+offset, HI
    for i in range(13):
        yield 11.259+offset, 3.138-i*.172, HI
    for i in range(17):
        yield 11.259+i*(13.445-11.259)/16, 1.019+offset, HI
    for i in range(38):
        yield 13.445+offset, 1.019+i*.161, HI


def verify(s):
    """Probe the actual 42 meshes, including open leaves and their handles."""
    import dafu as h
    check_views(s, h.KEY, [v[1] for v in VIEWS])
    def obj(label):
        return s.objects[h.KEY+TAG+label]
    def subset(*labels):
        return tree([obj(k) for k in labels], h.FRAME)
    def at(mesh, pt, ray, length):
        return mesh.ray_cast(Vector(pt), Vector(ray), length)[0]
    all_geom = tree(nearby(s, h.FRAME, (-.99, FOOT-.98, BASE-.15), (EAST+.15, END+.15, 6.26)), h.FRAME)
    n = 0
    for path in (east_route, cross_route):
        for offset in (-.345, -.218, 0., .218, .345):
            prev = None
            for x, y, z in path(offset):
                start = Vector((x, y, z+.018))
                ground = at(all_geom, start, (0,0,-1), .036)
                require(ground and abs(ground.z-z)<.007, f'Dafu east floor {x} {y} {z} {ground}')
                cap = at(all_geom, start, (0,0,1), 2.115)
                require(not cap, f'Dafu east clearance {x} {y} {z} {cap}')
                eye = Vector((x,y,z+1.61))
                if prev:
                    v = eye-prev
                    require(not at(all_geom, prev, v.normalized(), v.length), f'Dafu east walk {prev} to {eye}')
                prev = eye
                n += 1
    # Verify the crest, sill and threshold at both ends outside the entrance axis.
    for x in (-13.817, 2.373, 9.557, 13.78):
        for i in range(8):
            y, z = FOOT+i*TREAD, BASE+(i+1)*RISE
            step = at(all_geom, (x, y-.057, z-.062), (0,1,0), .091)
            require(step and abs(step.y-y)<.001, f'Dafu outer face {x} {i}')
            flat = at(all_geom, (x, y+.107, z+.016), (0,0,-1), .026)
            require(flat and abs(flat.z-z)<.001, f'Dafu outer tread {x} {i}')
    timber = subset('北墙第二对弧纹门')
    walls = subset('黄门和展廊收墙')
    for x in (OPENING[0]+.472, OPENING[1]-.472):
        pt = (x, 7., 4.132)
        hit = at(timber, pt, (0,1,0), .77)
        require(hit and abs(hit.y-low.FRAME_FRONT)<.022, 'Dafu second yellow door')
        require(not at(walls, pt, (0,1,0), .715), 'Dafu second reveal')
    for x in (OPENING[0]-.036, OPENING[1]+.038):
        hit = at(walls, (x, 7., 4.145), (0,1,0), .31)
        require(hit and abs(hit.y-low.PLASTER)<.001, 'Dafu north plaster')
    inner = subset('深色门与门弓', '蓝饰带和墙裙')
    for x in (12.997, 13.667):
        hit = at(inner, (x, 7.016, 5.119), (0,1,0), .612)
        require(hit and abs(hit.y-(END-.042))<.006, 'Dafu blue band')
    for y in (3.516, 4.306):
        hit = at(inner, (13.941, y, 4.329), (1,0,0), .535)
        require(hit and abs(hit.x-EAST)<.026, 'Dafu east side door')
    for x, y in LAMP:
        hit = at(all_geom, (x, y, TOP-.512), (0,0,1), .559)
        require(hit and TOP-.406<hit.z<TOP-.335, 'Dafu east chandelier')
    for x in (3.26, 5.133, 7.684, 9.335, 11.354, 13.643):
        hit = at(all_geom, (x,-.855,4.417), (0,1,0), .787)
        if x==5.133:
            require(not hit, 'Dafu open leaf axis')
        else:
            require(hit and abs(hit.y-(FRONT if x<10.5 else SIDE))<.023, 'Dafu south glass')
    windows = subset('六组横高窗')
    for a, b in BANDS:
        for j in range(3):
            hit = at(windows, (a+(b-a)*(j+.5)/3, -.816, 10.073), (0,1,0), .499)
            require(hit and abs(hit.y+.517)<.002, 'Dafu upper band')
    leaves = [o for o in s.objects if '东门转轴' in o]
    require(len(leaves)==4 and sum(abs(o['东门转轴'])>80 for o in leaves)==2, 'Dafu hinges')
    for o in leaves:
        t = h.FRAME.inverted()@o.matrix_world
        require(abs(t.to_euler().z-radians(o['东门转轴']))<.0001, 'Dafu hinge angle')
    return dict(scene=42, exterior_steps=8, stair_tread_m=TREAD, rise_m=RISE, first_y=FOOT, last_y=EDGE,
                path_samples=n, stair_faces=32, northern_gap_m=PITCH, side_wall_spacing_m=round(EAST-RETURN, 3),
                chandeliers=len(LAMP), glass_bays=2, hinged_leaves=4, open_leaves=2, upper_bands=len(BANDS))


def single_pane(key):
    # Two air/glass interfaces combined at entry. The back-facing hit is
    # transparent. The independent context supplies all reflected geometry.
    mat = colour(key+TAG+'木门单层清玻', (.157,.252,.222), .137)
    mat.diffuse_color = (.157,.252,.222,.128)
    t = mat.node_tree
    if t.nodes.get('Dafu glass'):
        return mat
    def node(kind, x, y):
        n = t.nodes.new('ShaderNode'+kind)
        n.location = (x,y)
        return n
    def math(op, x, source, scale):
        n = node('Math', x, 476)
        n.operation = op
        t.links.new(source, n.inputs[0])
        if isinstance(scale, float):
            n.inputs[1].default_value = scale
        else:
            t.links.new(scale, n.inputs[1])
        return n.outputs[0]
    fresnel = node('Fresnel', -1090, 492)
    fresnel.inputs[0].default_value = 1.512
    f = fresnel.outputs[0]
    num = math('MULTIPLY', -832, f, 2.)
    denom = math('ADD', -832, f, 1.)
    denom.node.location.y = 242
    alpha = math('DIVIDE', -599, num, denom)
    clear, back = node('BsdfTransparent', -625, 48), node('BsdfTransparent', -284, -187)
    clear.inputs[0].default_value = (.795,.832,.809,1.)
    metal = node('BsdfAnisotropic', -625, -114)
    metal.inputs['Roughness'].default_value = .044
    metal.inputs[0].default_value = (.955,.964,.968,1.)
    geometry = node('NewGeometry', -292, 608)
    sheet, mix = node('MixShader', -288, 144), node('MixShader', -18, 305)
    mix.name = 'Dafu glass'
    target = next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    for x, y in ((alpha, sheet.inputs[0]), (clear.outputs[0], sheet.inputs[1]), (metal.outputs[0], sheet.inputs[2]),
                 (geometry.outputs['Backfacing'], mix.inputs[0]), (sheet.outputs[0], mix.inputs[1]),
                 (back.outputs[0], mix.inputs[2]), (mix.outputs[0], target.inputs[0])):
        t.links.new(x, y)
    return mat


def house_sign(g, p):
    x, y, z = 2.218, .072, 4.986
    g.box(x, y, z-.068, .239, .01, .407, p['软白'])
    for j in range(22):
        a, b = tau*j/22., tau*(j+1)/22.
        beam(g, (x+.081*cos(a), y+.008, z+.081*sin(a)),
             (x+.081*cos(b), y+.008, z+.081*sin(b)), .006, .012, p['暖红'], (0,1,0))
    g.box(x, y+.007, z-.011, .102, .004, .018, p['墨钢'])
    g.box(x+.054, y+.007, z-.011, .011, .004, .018, p['收口'])
    beam(g, (x+.054, y+.012, z+.056), (x-.057, y+.012, z-.056), .005, .011, p['暖红'], (0,1,0))
    for i in range(3):
        g.box(x, y+.007, z-.119-i*.045, .158-.017*i, .004, .013 if i else .018, p['墨钢'])
