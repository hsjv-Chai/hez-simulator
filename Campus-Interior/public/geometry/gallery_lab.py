# SPDX-License-Identifier: GPL-3.0-or-later
"""South face of the laboratory and the first bay of the lake arcade.

Only the combined walk gets the cases and the repositioned inner column.
The lower rooms and trimmings turn with the corrected south elevation.
"""
from math import atan, cos, pi, sin, tau
from random import Random

import bmesh
from mathutils import Matrix, Vector
from kit import Shape, scene
from gallery_cases import rim, splice
from gallery_fittings import TAG, disc, face, finish, letter
from gallery_surface import PREFIX
from survey_parts import ball, beam, clone, cuboid, cut_components, grain, require, section, tree


CASES = '两扇深柜与上亮窗'
LEFT = '左柜航天模型与层架'
RIGHT = '右柜机械搭建与奖章'
DOOR = '化学创新中心门口'
SIGNS = '化学基地铜牌和门右导览'
JAMB = '实验楼西端贴柱上收口'
EAVES = '实验楼廊口端檐与进深梁'
COURT = '实验楼转角和竹后高窗'
HALL = '化学创新中心内廊'
POSTERS = '化学内廊展板与端景'
BAYS = ((-78.811,-76.472),(-75.675,-73.284))
LEVELS = ((2.131,3.764),(4.019,4.791))
A,D,E,B = -79.714,-72.284,-69.964,-66.304
INNER = (-72.5994,147.622)
CORNER = (-65.75,147.864)
FLOOR = .8816
YAW = .02983218
BRICK_COLOURS = ((.574,.176,.069),(.635,.207,.091),(.578,.187,.076),
                 (.464,.128,.049),(.625,.198,.078),(.509,.151,.066))


def front(x):
    return 147.76278+YAW*(x+79.)


def sloping(g):
    g.verts[:] = [(x,front(x)+y,z) for x,y,z in g.verts]
    return g


class Skin:
    def __init__(self):
        self.cream = finish('实验楼灰白粉刷',(.682,.650,.574),.71)
        self.plinth = finish('实验楼浅米磨石',(.489,.409,.348),.58)
        self.shadow = finish('展柜内深灰',(.091,.102,.093),.67)
        self.grey = finish('展柜底板浅灰',(.219,.214,.185),.632)
        self.rim = finish('展柜黑茶色框',(.044,.031,.038),.361,.32)
        self.rail = finish('展柜内黑背架',(.059,.067,.061),.38,.54)
        self.silver = finish('柜内旧铝条',(.754,.793,.831),.168,.861)
        self.aqua = finish('实验楼高窗蓝玻璃',(.144,.339,.382),.22,.17)
        self.green = finish('实验楼翠绿目录',(.0005,.113,.061),.52,.0)
        self.azure = finish('航模奖牌湖蓝',(.018,.121,.164),.108,.37)
        self.purple = finish('奖带靛紫',(.075,.019,.141),.47)
        self.pink = finish('模型玫红',(.64,.093,.208),.41)
        self.brass = finish('内廊旧黄铜',(.337,.179,.067),.38,.69)
        self.tile = finish('实验楼磨花砖',(.453,.294,.175),.37)
        self.door = finish('内廊枣木',(.187,.055,.027),.44)
        self.glass = finish('展窗玻璃',(.26,.352,.352),.19,.095,.118)
        self.toplight = finish('上亮烟色夹层',(.179,.196,.197),.34)
        self.frost = finish('门内乳白玻璃',(.262,.295,.284),.37)
        self.strip = finish('实验楼门条绿漆',(.017,.079,.051),.45,.22)
        self.wood = finish('化学门樘深红棕',(.068,.027,.021),.38,.32)
        self.seam = finish('实验楼抹缝',(.247,.205,.185),.76)
        self.red = finish('展柜漆红',(.467,.055,.042),.5)
        self.joint = finish('展窗砖灰',(.371,.342,.282),.81)
        import gallery_awards as aw
        self.bricks = [aw.tile(i,c) for i,c in enumerate(BRICK_COLOURS)]
        self.amber = finish('淡金图钉',(.987,.739,.367),.26,.37)
        self.base = finish('科技柜侧片',(.137,.128,.11))
        self.indigo = finish('奖带靛青',(.011,.027,.251),.431)
        self.weft = finish('酒红绶带',(.42,.006,.029),.471)
        grain(self.plinth,112.,.00074,.20)
        grain(self.cream,81.,.00035,.14)


def infill(g,m,l,r,z,h,rng):
    cuboid(g,l,.006,z,r,POCKET+.043,h,m.cream)
    cuboid(g,l,-.00341,z,r,.013,h,m.joint)
    n = round((h-z)/.0567)
    dy = (h-z)/n
    for row in range(n):
        x = l-.1122*(row%2)
        while x<r:
            u,v = max(x,l),min(x+.2244,r)
            if v-u>.013:
                g.box(.5*(u+v),-.0006,z+(row+.5)*dy,
                      v-u-.004,rng.uniform(.008,.010),dy-.0038,rng.choice(m.bricks))
            x += .2244


LAB = '实验楼 · 五层组团'
FACET = '实验楼收进廊口与两翼'
FRAME = '实验楼上窗·'
POCKET = 1.227
CEILING = 4.947
JUNCTION = -57.120
BACK = 162.353
WINDOW = '铝合金窗组.'
# Windows 429..431 belong to gallery_court. The west windows and the
# raised transoms over the displays are now set out by gallery_facade.
RETIRED = (443,475,*range(509,521),607,608,609)
SOUTH_ROWS = ((143.619,(445,446,447,459,461,462,463,477,478,479,491,493,494,495,507)),)
END_ROWS = (610,615,620,625,630)


def _trims(bm,verts,mat):
    inv = mat.inverted()
    # Follow the southwest cut only as far as the third window. The long
    # classroom awnings and rails are solid boxes. Split their west ends at
    # the return, preserving every east end and the direction of each face.
    for k in (24,32,40,48,520,528,536,1008,1016,1024,1496,1504):
        block = verts[k:k+8]
        src = [mat@v.co for v in block]
        x,y,z = src[0]
        require(x<-66. and src[1].x>-24. and abs(src[2].y-143.62)<.49 if k!=24
                else abs(x+71.668)<.003,'Eave end')
        if k==24:
            # A shallow L-shaped plinth below the garden. The return projects
            # slightly beyond the classroom rainwater pipe.
            fs = {f for v in block for f in v.link_faces}
            require(len(fs)==6,'Plinth topology')
            walls = []
            for f in list(fs):
                if block[0] in f.verts and block[1] in f.verts:
                    walls.append(f)
            south = next(f for f in walls if block[4] in f.verts)
            for f in (south,*[f for f in fs if all(v in block[:4] for v in f.verts) or
                              all(v in block[4:] for v in f.verts)]):
                bm.faces.remove(f)
            for j in (0,4):
                bm.edges.remove(bm.edges.get((block[j],block[j+1])))
            rings = []
            for j in (0,4):
                h = src[j].z
                a = JUNCTION-.32
                block[j].co = inv@Vector((x,front(x)-.323,h))
                one = bm.verts.new(inv@Vector((a,front(a)-.323,h)))
                two = bm.verts.new(inv@Vector((a,y,h)))
                loop = [block[j],one,two,*block[j+1:j+4]]
                bm.faces.new(loop if j else loop[::-1]).material_index = 1
                rings.append(loop)
            for i in range(3):
                low,high = rings
                bm.faces.new([low[i],low[i+1],high[i+1],high[i]]).material_index = 1
            continue
        if k in (40,48,520):
            # The first classroom has a brick lintel over a second bank of
            # lights. Keep the original awning and belt course on the east wing only.
            for v,p in zip(block,src):
                if p.x<JUNCTION:
                    p.x = JUNCTION
                    v.co = inv@p
            continue
        west = {}
        for i,(pt,v) in enumerate(zip(src,block)):
            a = pt.copy()
            if a.x>JUNCTION:
                a.x = JUNCTION
            else:
                if k in (528,536,1016,1024):
                    a.x += 1.139
                pt.x = JUNCTION
                v.co = inv@pt
            a.y += front(a.x)-143.619
            west[v] = bm.verts.new(inv@a)
        for f in {f for v in block for f in v.link_faces}:
            bm.faces.new([west[v] for v in f.verts]).material_index = f.material_index
    bars = set(verts[56:160])
    require(all(all(n in bars for n in f.verts) for v in bars for f in v.link_faces),
            'Lower awning bars')
    bmesh.ops.delete(bm,geom=list(verts[56:160]),context='VERTS')
    for start in (544,1032):
        for v in verts[start:start+104]:
            p = mat@v.co
            require(-66.2<p.x<JUNCTION,'Awning mullions')
            p.x = JUNCTION+(p.x-JUNCTION)*.866
            p.y += front(p.x)-143.619
            v.co = inv@p
    # Carry the full downpipe, its elbow and all clips to the new return.
    for v in verts[1972:2064]:
        p = mat@v.co
        require(-70.6<p.x<-70.2 and 144.78<p.y<144.96,'End rainpipe')
        p.x += JUNCTION+70.371
        p.y += 143.875-144.872
        v.co = inv@p


def _fold(ob):
    # Reuse every original corner. The three closed solids have independent
    # south elevations and different heights. Recess only the lower band for
    # the counters and the visible part of the entrance behind its open doors.
    bm = bmesh.new()
    mat = ob.matrix_world.copy()
    inv = mat.inverted()
    try:
        bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        verts = list(bm.verts)
        for k,ref in ((0,143.619),(8,144.668),(16,143.917)):
            block = verts[k:k+8]
            x0,old,z0 = mat@block[0].co
            x1,y1,z1 = mat@block[6].co
            require(abs(old-ref)<.002 and y1>163. and z1>10.,'Science wing corner')
            fs = {f for v in block for f in v.link_faces}
            require(len(fs)==6 and all(f.material_index==0 for f in fs),'Science wing material')
            # Keep the original north face and its four vertices.
            rest = [f for f in fs if block[0] in f.verts or block[1] in f.verts or
                    block[4] in f.verts or block[5] in f.verts]
            require(len(rest)==5,'Science wing topology')
            for f in rest:
                bm.faces.remove(f)
            for v in block:
                for e in list(v.link_edges):
                    if not e.link_faces:
                        bm.edges.remove(e)
            # The full-height eastern wall continues south to the classroom
            # block. Turn only its last bay to meet the new arcade.
            end = JUNCTION if k==0 else x1
            h = CEILING+.004*(k//8)
            offset = (.036,.017,.0)[k//8]
            low = [(x0,front(x0)+POCKET+offset)]
            # The inner corridor winds up at a T. Leave the north face of the
            # building and its original rear windows on the far side intact.
            if k==8:
                low.extend(((D-.085,front(D)+POCKET+offset),(D-.391,158.240),
                            (-73.774,158.240),(-73.774,BACK)))
            if k==0:
                low = [(x0,BACK+.033)]
            if k!=16:
                low.extend(((-68.598+offset,BACK+(k==0)*.033),
                            (-68.598+offset,158.212-offset),
                            (E-.186+offset,158.212-offset),
                            (E+.104+offset,front(E)+POCKET+offset)))
            low.append((end,front(end)+POCKET+offset))
            high = [(x0,front(x0)+offset),(end,front(end)+offset)]
            tail = [(end,old),(x1,old)] if not k else []
            vs = {}

            def vertex(pt,original=None):
                if pt not in vs:
                    c = inv@Vector(pt)
                    if original is None:
                        original = bm.verts.new(c)
                    else:
                        original.co = c
                    vs[pt] = original
                return vs[pt]

            def panel(points):
                f = bm.faces.new([vertex(q) for q in points])
                f.material_index = 0

            def ring(points,z):
                return [(x,y,z) for x,y in points]

            for j,(edge,z) in enumerate(((low,z0),(high,z1))):
                line = edge+tail
                polygon = ring(line+[(x1,y1),(x0,y1)],z)
                for i,pt in enumerate((polygon[0],*polygon[-3:])):
                    vertex(pt,block[4*j+i])
                panel(polygon if j else polygon[::-1])
            for seq,u,v in ((low,z0,h),(high,h,z1),(tail,z0,z1)):
                for a0,b0 in zip(seq,seq[1:]):
                    panel(ring([a0,b0],u)+ring([b0,a0],v))
            panel(ring(low+high[::-1],h))
            left = [(x0,y1,z0),(*low[0],z0),(*low[0],h),(*high[0],h),
                    (*high[0],z1),(x0,y1,z1)]
            panel(left)
            right = [(*low[-1],z0),(end,old if tail else y1,z0),
                     (end,old if tail else y1,z1),(*high[-1],z1),
                     (*high[-1],h),(*low[-1],h)]
            panel(right)
            if tail:
                panel([(x1,old,z0),(x1,y1,z0),(x1,y1,z1),(x1,old,z1)])
        _trims(bm,verts,mat)
        bm.normal_update()
        require(all(e.is_manifold and e.is_contiguous for v in verts[:24] for e in v.link_edges),
                'Laboratory returns')
        bm.to_mesh(ob.data)
    finally:
        bm.free()
    ob.data.update()


def originals():
    sc = scene('31')
    ob = clone(LAB,TAG+FACET)
    require(len(ob.data.vertices)==2064 and scene('01').objects[LAB].data!=ob.data,'Laboratory shell')
    _fold(ob)
    ob['HZ2_依据'] = '三段南墙退至展窗与廊柱，保留原北端，西侧上窗与退台另计。内廊截断深度及东转角估计。'
    changes = {LAB:ob}
    for i in RETIRED:
        changes[WINDOW+str(i)] = None

    # The last side window crosses the back of the T. Its north-most light
    # is still visible beyond the shorter wing and must keep its position.
    key = WINDOW+'606'
    partial = clone(key,TAG+FRAME+'606')
    mat = partial.matrix_world
    inv = mat.inverted()
    erase = set()
    for k in range(0,208,8):
        block = partial.data.vertices[k:k+8]
        if max((mat@v.co).y for v in block)<BACK+.057:
            erase.update(range(k,k+8))
        else:
            for v in block:
                p = mat@v.co
                if p.y<BACK+.057:
                    p.y = BACK+.057
                    v.co = inv@p
    cut_components(partial,erase,208)
    partial['HZ2_依据'] = '只收回被内廊占用的南半段，原北端和外露窗扇不动。'
    changes[key] = partial

    def translate(i,y=None):
        key = WINDOW+str(i)
        source = sc.objects[key]
        require(source==scene('01').objects[key],'Laboratory window source')
        inst = source.copy()
        inst.name = TAG+FRAME+str(i)
        if y is None:
            tr = Matrix.Translation((JUNCTION+70.371,0,0))
        else:
            x = sum((source.matrix_world@Vector(u)).x for u in source.bound_box)/8
            # A shared mesh remains unchanged, including all of its UVs.
            tr = (Matrix.Translation((x,front(x),0)) @ Matrix.Rotation(atan(YAW),4,'Z') @
                  Matrix.Translation((-x,-y,0)))
        inst.matrix_world = tr@source.matrix_world
        inst['HZ2_基准'] = key
        inst['HZ2_原窗高度'] = source.matrix_world.translation.z
        inst['HZ2_校核中心'] = tuple(inst.matrix_world.translation)
        inst['HZ2_依据'] = '随上墙和转角平移。保留原窗框、开启状态与楼层标高。'
        changes[key] = inst

    for y,indices in SOUTH_ROWS:
        for i in indices:
            translate(i,y)
    for i in END_ROWS:
        translate(i)
    return changes


def surround(st,m):
    g = Shape()
    rng = Random(1602)
    a,b = LEVELS[0]
    c,d = LEVELS[1]
    # The white pier on the left belongs to the long arcade. A narrow return
    # separates its rough finish from the first stretcher of the brickwork.
    cuboid(g,A-.017,-.043,.873,A+.139,POCKET+.024,CEILING+.024,m.cream)
    for l,r in ((A+.138,BAYS[0][0]),(BAYS[0][1],BAYS[1][0]),(BAYS[1][1],D),
                (E,-67.81),(-66.711,B)):
        infill(g,m,l,r,a,CEILING,rng)
    for l,r in ((A,D),(E,B)):
        cuboid(g,l,-.021,.876,r,POCKET+.043,a,m.plinth)
        cuboid(g,l,-.046,.881,r,-.018,.946,m.plinth)
        cuboid(g,l,-.062,2.036,r,-.018,2.064,m.seam)
        cuboid(g,l,-.073,2.051,r,.097,2.088,m.plinth)
        cuboid(g,l,-.082,2.087,r,.185,a,m.plinth)
        cuboid(g,l,-.023,1.51,r,-.019,1.513,m.seam)
        for i in range(1,round((r-l)/1.16)):
            g.box(l+i*1.16,-.022,1.471,.003,.002,1.122,m.seam)
    for l,r in BAYS:
        x,w = .5*(l+r),r-l
        infill(g,m,l,r,b,c,rng)
        infill(g,m,l,r,d,CEILING,rng)
        for j,(u,v) in enumerate(LEVELS):
            z,h = .5*(u+v),v-u
            rim(g,x,z,w,h,.621,1.298,.038,m.rim)
            rim(g,x,z,w-.012,h-.012,.111,.114,.058,m.rim)
            rim(g,x,z,w-.149,h-.146,.139,.011,.012,m.rail)
            g.box(x,.129,z,w-.124,.008,h-.128,m.glass)
            g.box(x,1.142,z,w-.023,.066,h-.044,m.toplight if j else m.grey)
            if j:
                g.box(x,.338,v-.098,w-.122,.017,.033,m.shadow)
            else:
                g.box(x,.638,u+.055,w-.039,1.013,.045,m.cream)
                g.box(x,.64,v-.057,w-.121,.962,.055,m.cream)
                for k in range(8):
                    t = l+.215+k*(w-.43)/7
                    g.rod((t,.489,v-.091),(t,.489,v-.071),.061,m.rim,14)
                    g.rod((t,.489,v-.093),(t,.489,v-.089),.05,m.cream,14)
    st.add('科技展窗',CASES,sloping(g),
           note='两组上下窗及错缝面砖依近景四角和侧面校正。玻璃反射、背衬及顶灯深度估计。')


def end_post(st,m):
    g = Shape()
    # Cap the gap from the old two-storey wing to the arcade roof.
    cuboid(g,A+.115,-.021,4.901,-79.358,1.198,5.063,m.cream)
    cuboid(g,A+.104,-.024,.876,A+.145,.925,4.986,m.plinth)
    cuboid(g,A+.113,.974,.876,-79.358,1.254,4.93,m.cream)
    for z in (1.506,2.093):
        cuboid(g,A+.093,-.026,z,A+.135,.218,z+.006,m.seam)
    st.add('科技展窗',JAMB,sloping(g),note='接直廊末柱，原柱与横梁保留在直廊组。')

    g = Shape()
    rng = Random(402)
    infill(g,m,-67.81,-66.711,LEVELS[0][0],4.043,rng)
    infill(g,m,-67.81,-66.711,4.598,CEILING,rng)
    x,z = -67.2605,4.3205
    rim(g,x,z,1.099,.555,.137,.217,.051,m.cream)
    g.box(x,.145,z,1.026,.032,.48,m.aqua)
    g.box(x,.089,z,.039,.092,.505,m.cream)
    cuboid(g,-67.815,.199,4.029,-66.706,POCKET+.034,4.736,m.cream)
    st.add('科技展窗',COURT,sloping(g),
           note='右侧门楣高窗和面砖。院内教室窗在竹院分组。')


BED = 2.2085
ROCKETS = ((-78.59,.427,.976,4),(-77.149,.825,.626,2),(-76.851,.84,.741,2))
# Left and right edge, height at front of shelf, then colour groups on ribbons.
ORBIT = ((-78.52,-77.927,2.874,'rbr'),(-77.755,-77.175,2.874,'bpp'),
         (-78.121,-77.533,3.253,''),(-77.34,-76.742,3.253,''))
ROBOT = ((-75.363,-74.755,2.710,'p'),(-74.931,-74.348,3.234,'pgp'),
         (-74.112,-73.54,3.044,'pp'))


def _star(g,x,y,z,r,m):
    path = [(x+r*sin(i*pi/5)*s,z+r*cos(i*pi/5)*s)
            for i in range(10) for s in (.47 if i%2 else 1.,)]
    face(g,path,-y-.01,-y+.009,m)


def _shelf(g,l,r,z,bands,m,p,lab):
    # Glass shelf with a brass front strip. Dark carrier rails sit behind it.
    x = .5*(l+r)
    g.box(x,.938,z,r-l,.314,.014,p.grey)
    g.box(x,.779,z,r-l,.026,.036,m.satin)
    for a in (l+.055,r-.055):
        g.box(a,.947,z-.012,.012,.312,.012,p.rail)
    colours = dict(r=p.weft,b=p.indigo,p=p.purple,g=m.green)
    for j,key in enumerate(bands):
        a = l+(r-l)*((j+.5)/len(bands) if len(bands)>1 else .191)
        bottom = z-(.205+.019*(j%2))
        for s in (-1,1):
            u = (a+s*.031,.769,z+.021)
            v = (a+s*.004,.747,bottom+.021)
            beam(g,(u[0],.844,z+.008),u,.024,.004,colours[key])
            beam(g,u,v,.023,.004,colours[key],(1.,0.,0.))
            beam(g,(u[0],.765,u[2]-.008),(v[0],.743,v[2]+.013),
                 .0035,.0022,m.paper,(1.,0.,0.))
        disc(g,a,bottom,.022,-.752,-.741,p.brass if key!='p' else p.silver,24)
        disc(g,a,bottom,.0165,-.742,-.739,m.gold if key!='p' else p.rim,24)
    for j in range(3):
        a = l+(r-l)*(.17+.32*j)
        h = z+.012
        if lab:
            if not bands and x>-77.2:
                if j:continue
                g.box(a,.938,h+.026,.169,.105,.052,m.iron)
                g.rod((a,.93,h+.043),(a,.93,h+.168),.019,m.satin,9)
                _star(g,a,.93,h+.185,.05,m.gold)
                continue
            col = p.azure if j!=2 or bands else m.paper
            g.box(a,.934,h+.008,.085,.061,.016,m.paper)
            face(g,[(a-.034,h+.014),(a-.048,h+.158),(a+.002,h+.201),
                    (a+.038,h+.183),(a+.038,h+.014)],-.952,-.922,col)
            if (not bands and j!=2) or j==2 and x>-78.:
                face(g,[(a-.045,h+.192),(a+.037,h+.192),
                        (a+.037,h+.147),(a-.025,h+.072)],-.922,-.919,m.satin)
        else:
            if j==1:
                _star(g,a,.897,h+.185,.045,m.gold if z>3.1 else p.red)
                g.rod((a,.9,h+.041),(a,.9,h+.167),.013,p.silver,8)
            else:
                g.box(a,.951,h+.139,.137,.036,.221,m.paper if z>2.8 else p.grey)
                for i in range(2):
                    g.box(a,.931,h+.205-.016*i,.083,.004,.007,p.rail)
            g.box(a,.925,h+.032,.142,.082,.064,p.rim)


def _launcher(g,x,y,h,n,m,p):
    z = BED
    def tube(a,b,r,t,c,u=0.,v=0.):
        g.rod((x+u*h,y+v*h,z+a*h),(x+u*h,y+v*h,z+b*h),r*h,c,12,t*h)
    tube(0,.022,.123,.121,p.rim)
    mount = .105 if n==4 else .035
    tube(.019,mount,.035,.015,p.rail)
    tube(mount,.77,.029,.029,m.white)
    tube(.77,.798,.029,.036,m.white)
    tube(.797,.926,.036,.036,m.white)
    tube(.925,.968,.036,.023,m.white)
    tube(.967,1.,.023,.006,m.white)
    for a in (.164,.501,.775,.923):
        t = .030 if a<.75 else .0367
        tube(a,a+.008,t,t,p.indigo)
    for j in range(n):
        u,v = .053*cos(tau*j/n),.053*sin(tau*j/n)
        tube(mount,.483,.022,.022,m.white,u,v)
        tube(.483,.527,.022,.006,m.white,u,v)
        tube(mount+.047,mount+.074,.0228,.0228,p.indigo,u,v)
        tube(mount-.009,mount+.018,.013,.017,p.rail,u,v)

    if x>-77.:
        g.rod((x,y,z+h-.016),(x,y,z+h+.029),.0026,p.rail,7)


def _orbiter(g,m,p):
    # Gold-and-white modules on their supports and a small lunar lander.
    x,y,z = -77.66,.758,2.492
    g.box(x,y,BED+.031,.293,.162,.062,p.brass)
    g.rod((x-.047,y,BED+.055),(x,y,z),.012,p.rail,10)
    for a,b,r,c in ((-.237,-.163,.035,m.gold),(-.163,-.033,.045,m.satin),
                    (-.035,.106,.023,m.gold),(.105,.223,.034,m.gold)):
        g.rod((x+a,y,z),(x+b,y,z),r,c,14)
    g.rod((x-.062,y-.014,z),(x+.078,y-.046,z-.164),.034,m.white,14)
    for s in (-1,1):
        a,b = x+.065+s*.155,z-.152+s*.132
        beam(g,(x+.065,y-.037,z-.152),(a,y-.037,b),.053,.019,p.rail,(0,1,0))
        for i in (1,2,3):
            t = i*.25
            u,v = x+.065+s*.155*t,z-.152+s*.132*t
            beam(g,(u-.008,y-.067,v+.009),(u+.008,y-.067,v-.009),.004,.005,m.satin)
        g.box(x+s*.226,y,z,.076,.164,.008,p.brass)
    for x in (-77.827,-77.458):
        disc(g,x,BED+.014+.09,.095,-.617,-.596,m.satin,22)
        disc(g,x,BED+.014+.09,.086,-.597,-.591,m.blue,22)
        g.box(x,.596,BED+.102,.119,.01,.009,m.paper)
        g.box(x,.607,BED+.012,.123,.084,.024,p.brass)
    x,y = -76.798,.339
    g.box(x,y,BED+.011,.363,.205,.022,p.silver)
    g.box(x,y,BED+.118,.148,.111,.109,m.gold)
    for s in (-1,1):
        for k in (-1,1):
            g.rod((x+s*.126,y+.076*k,BED+.019),
                  (x+s*.056,y+.045*k,BED+.137),.006,m.satin,7)
    g.rod((x,y,BED+.154),(x+.079,y,BED+.256),.007,m.brass,8)
    g.rod((x+.053,y,BED+.203),(x+.099,y,BED+.262),.009,m.gold,14,.071)


def _robot(g,x,y,tilt,m,p):
    z = BED
    g.box(x,y,z+.027,.526,.269,.054,p.rim)
    g.box(x,y,z+.111,.429,.191,.073,p.rail)
    for s in (-1,1):
        a = x+s*.159
        disc(g,a,z+.116,.069,-y+.081,-y+.123,p.rim,14)
        disc(g,a,z+.116,.035,-y+.123,-y+.129,p.silver,12)
        for k in range(4):
            u = x+s*(.033+.042*k)
            for h in (z+.122,z+.185):
                g.box(u,y-.118,h,.016,.023,.011,m.iron)
        beam(g,(a,y-.107,z+.132),(a+tilt*.027,y-.12,z+.386),
             .019,.022,p.red if tilt>0 else p.silver)
        beam(g,(x,y-.111,z+.162),(a+tilt*.027,y-.12,z+.355),.013,.015,p.silver)
        g.box(a,y-.087,z+.364,.114,.097,.063,m.blue if s<0 else p.rail)
        g.rod((a,y,z+.209),(x,y-.035,z+.324),.012,m.satin,8)
    for h in (.132,.192):
        g.box(x,y-.109,z+h,.443,.016,.019,p.silver)
        for n in range(-7,8):
            g.box(x+.027*n,y-.119,z+h,.009,.005,.008,p.rim)
    g.box(x,y-.041,z+.313,.265,.087,.032,p.silver)
    a = x-.104
    beam(g,(a-.062,y-.145,z+.269),(a+.063,y-.145,z+.313),
         .071,.011,p.red,(-.32,0.,.947))
    for j in range(4):
        g.box(a-.031+.022*j,y-.152,z+.282+.006*j,.01,.004,.021,m.white)


def _book(g,m,p):
    # Open book with a sloping spine, turned covers and alternating columns.
    x = -74.411
    for s in (-1,1):
        def page(u,v,w=0.):
            return (x+s*u+.124*v,.276+.174*v+.089*u+w,BED+.013+.26*v+.078*u)
        g.shell([page(u,v,.012) for u,v in ((0,0),(.196,0),(.196,1),(0,1))][::s],
                [page(u,v) for u,v in ((0,0),(.196,0),(.196,1),(0,1))][::s],m.paper)
        for i in range(7):
            v = .143+.101*i
            if i in (3,4):
                beam(g,page(.032,v,-.002),page(.146,v,-.002),.022,.004,
                     m.blue if s>0 else p.grey,(.124,.174,.26))
            else:
                beam(g,page(.024,v,-.002),page(.132+.024*(i%2),v,-.002),
                     .004,.004,p.rail,(.124,.174,.26))


def exhibits(st,m,p):
    for j,bays in enumerate((ORBIT,ROBOT)):
        g = Shape()
        l,r = BAYS[j]
        # Dark uprights behind the trays, with a thin support at the rear.
        for k in range(5):
            g.box(l+.183+k*(r-l-.366)/4,1.076,2.938,.014,.023,1.47,p.rail)
        for a,b,z,groups in bays:
            _shelf(g,a,b,z,groups,m,p,not j)
        if j==0:
            for x,y,h,n in ROCKETS:
                _launcher(g,x,y,h,n,m,p)
            for k,x in enumerate((-78.144,-78.023,-77.932)):
                y = .323+.125*(k==1)
                z = BED+.208+.066*(k==1)
                g.box(x,y,BED+.026,.096,.085,.052,p.rim)
                g.rod((x,y,BED+.046),(x,y,z),.014,p.silver,8,.042)
                _star(g,x,y-.021,z+.022,.044,p.silver)
                _star(g,x,y-.032,z+.022,.022,m.white)
            for i,x in enumerate((-78.38,-78.239)):
                g.box(x,.369+.314*i,BED+.136,.068,.037,.272,m.blue if not i else m.satin)
            _orbiter(g,m,p)
            st.add('科技展窗',LEFT,sloping(g),
                   note='三件白色航模、四架、绶带、星杯、组合舱和着陆器按近景分开摆放，内部结构简化。')
            continue
        for x,z,col in ((-74.991,3.102,p.azure),(-74.526,2.817,m.paper),(-74.144,2.954,p.grey)):
            g.box(x,1.098,z,.224,.013,.176,col)
            g.box(x,1.087,z-.055,.198,.012,.029,p.seam)
        for x,y,s in ((-74.908,.586,-1),(-73.883,.643,1)):
            _robot(g,x,y,s,m,p)
            g.box(x-.065,.305,BED+.097,.246,.029,.194,m.award)
            for i in range(4):
                g.box(x-.065,.287,BED+.149-.026*i,.182-.033*(i%2),.005,.006,m.white)
        _book(g,m,p)
        for x,y in ((-74.393,.827),(-73.506,.883)):
            g.rod((x,y,BED),(x,y,BED+.346),.012,m.yellow,9)
            g.rod((x,y,BED+.342),(x,y,BED+.38),.055,m.yellow,12,.014)
            for k in range(4):
                g.rod((x,y,BED+.056*k+.02),(x,y,BED+.056*k+.077),
                      .089,m.blue if k>1 else p.red,12)
        for i in range(3):
            ball(g,-75.488+.105*i,.34+.137*i,BED+.073,.076,.087,.087,
                 (m.award,p.pink,m.blue)[i],10,6)
        for k in range(7):
            x = -75.273+.082*(k%2) if k<3 else -73.468+.078*(k%2)
            y = .236+.099*(k==2)
            z = BED+.044+.081*(k>=5)
            ball(g,x,y,z,.044,.045,.045,m.blue if k%3 else p.red,8,5,.47)
        st.add('科技展窗',RIGHT,sloping(g),
               note='两台机械作品、斜立折书、三排奖项与彩色件按实拍摆放，旧照片和铭文以色块代替。')


SILL = 3.463
CLEAR = 4.014
TECH = '化学创新中心'
SCHOOL = '浙江省杭州第二中学'
LABMARK = (-79.206,3.901)
MAP = (-69.237,2.853)
# Single-line marks for small print. The room numbers and room types are
# visible on the ten removable inserts. No names from the notices are used.
MINI = {
    '0':'103041453616050110','1':'022026 0646','2':'01103041420646',
    '3':'003041423313 3344453606','4':'300444 3036','5':'4000033344453606',
    '6':'40100105163645443303','7':'004016','8':'103041453616050110 0343',
    '9':'43130201103041453606','(':'30111536',')':'10313516',
    'L':'000646','a':'0212424636040343','b':'0006 03123344453616',
    'o':'123243453616050312','r':'0206 031232','t':'10051535 0232',
    'y':'023545 42453617','B':'0006 003041423303 3344453606',
    'u':'0205163645 4246','i':'2226 2021','l':'2026',
    'd':'4046 43321203153646','n':'0206 0312324346',
    'g':'423212031535 42463717',
    '浙':'0011 0213 0614 1121 2026 031333 403136 3242 4246',
    '江':'0011 0213 0614 2141 3136 1646',
    '省':'1022 2022 3142 41321303 13164542 1444 1545',
    '第':'1002 1020 1122 3022 3040 3142 134443 041424 2126 254546 0416',
    '实':'2021 02014142 1223 1324 323426 0444 243546',
    '验':'002011 0113331606 0514 12203142 2343 2334 3344 4336 1646',
    '室':'2021 02014142 1242 211334 3344 1444 2426 0646',
    '综':'1002120313 0514 3021 22214142 2343 2444 2426 3446 2536',
    '合':'032042 1232 1416363414',
    '准':'0011 0614 211316 3041 1242 1343 1444 1646 3236',
    '备':'1002 114120033106 023344 1416464414 2426 1545',
    '药':'0141 1012 3032 1203130414 0615 3223 32424636 2334',
    '品':'1012323010 0306161303 2326464323'
}


def print_line(g,txt,x,y,z,step,h,ink):
    for j,ch in enumerate(txt):
        if ch==' ':
            continue
        a = x+(j-(len(txt)-1)*.5)*step
        if ch not in MINI:
            letter(g,ch,a,z,min(h,step*.96),-y,.0014,ink)
            continue
        for code in MINI[ch].split():
            path = [(a+(int(u)-2)*step*.184,y,z+(.5-int(v)/6)*h)
                    for u,v in zip(code[::2],code[1::2])]
            for u,v in zip(path,path[1:]):
                if u!=v:
                    beam(g,u,v,.00145,min(h,step)*(.157 if ch.isascii() and h>.03 else .091),ink,(0,1,0))


def entrance(st,m,p):
    g = Shape()
    centre,w = .5*(D+E),E-D
    infill(g,p,D,E,CLEAR,CEILING,Random(403))
    # Brick reveals turn inward as far as the head and side jambs.
    rim(g,centre,(FLOOR+CLEAR)*.5,w,CLEAR-FLOOR,.219,.119,.082,p.door)
    cuboid(g,D-.031,-.089,.874,E+.029,.397,.903,p.rim)
    rim(g,centre,3.715,w-.135,.567,.201,.106,.049,p.door)
    g.box(centre,.214,3.717,w-.228,.033,.493,p.frost)
    g.box(centre,.184,SILL,w-.093,.11,.087,p.door)
    g.box(centre,.115,SILL-.046,w-.198,.071,.016,m.bronze)
    # Both leaves swing inside. Each is built in its own vertical frame
    # before rotation so the school seal and the pull rods turn with it.
    for s in (-1,1):
        a = Shape()
        w = (E-D-.235)*.5
        rim(a,0.,2.161,w,2.496,0.,.061,.082,p.door)
        a.box(0.,0.,1.165,w-.13,.063,.493,p.door)
        a.box(0.,0.,2.342,w-.146,.012,1.943,p.glass)
        a.box(0.,0.,2.352,w-.16,.019,.205,p.green)
        for z in (2.266,2.44):
            a.box(0.,0.,z,w-.16,.022,.006,m.paper)
        u = -s*(w/2-.127)
        for t in (-1,1):
            for z in (2.094,2.426):
                a.rod((u,t*.027,z),(u,t*.094,z),.011,p.brass,9)
                a.rod((u,t*.083,z-.024),(u,t*.083,z+.024),.019,p.brass,10)
            a.rod((u,t*.086,2.016),(u,t*.086,2.519),.012,p.brass,10)
            a.rod((u,t*.086,2.101),(u,t*.086,2.419),.017,p.door,12)
            for z in (2.016,2.519):
                ball(a,u,t*.086,z,.014,.014,.016,m.satin,8,5)
        print_line(a,SCHOOL,.031,-.011,2.369,.071,.071,m.paper)
        disc(a,-.342,2.355,.057,.009,.013,m.satin,16)
        disc(a,-.342,2.355,.043,.012,.014,p.green,16)
        for j in range(16):
            a.box(-.235+.036*j,-.012,2.312,.027,.002,.009,m.paper)
        x = centre+s*((E-D)/2-.132)
        v = -s*(pi/2-.047)
        a.verts[:] = [(x+cos(v)*(u-s*w/2)-sin(v)*b,
                     .221+sin(v)*(u-s*w/2)+cos(v)*b,z) for u,b,z in a.verts]
        splice(g,a)
    st.add('科技展窗',DOOR,sloping(g),
           note='依近景内外两向复原双扇内开、横条、双面拉手与上亮。门扇固定在拍摄时的敞开角附近。')


def signs(st,m,p):
    g = Shape()
    x,z = LABMARK
    g.box(x,-.015,z,.674,.038,.411,p.rim)
    import gallery_labtype as dies
    import gallery_awards as aw
    g.box(x,-.034,z,.666,.005,.402,aw.lacquer())
    dies.stamp(g,dies.LAB,x,-.0365,z,.0023,p.amber)
    g.box(x,-.0376,z-.0577,.514,.0025,.0032,p.amber)
    x,z = -69.547,3.593
    g.box(x,-.017,z,.589,.036,.405,aw.brass())
    rim(g,x,z,.556,.372,-.036,.005,.0035,p.brass)
    for u in (-.264,.264):
        for v in (-.174,.174):
            rim(g,x+u,z+v,.031,.026,-.039,.003,.005,p.brass)
    dies.stamp(g,dies.BASE,x,-.035,z,.0019,p.wood)
    dies.stamp(g,dies.FOOT,x,-.035,z,.001,p.wood)
    x,z = MAP
    g.box(x,-.017,z,1.118,.036,.773,p.green)
    for u in (-.531,.531):
        for v in (-.36,.36):
            disc(g,x+u,z+v,.012,.034,.042,p.silver,10)
    print_line(g,SCHOOL,x-.296,-.036,z+.316,.037,.035,p.amber)
    dies.stamp(g,dies.TITLE,x,-.035,z,.0024,p.amber)
    disc(g,x-.434,z+.311,.033,.035,.039,m.satin,16)
    disc(g,x-.434,z+.311,.022,.038,.04,p.green,16)
    # Miniature two-row plan at the top right, then the numbered inserts.
    for j in range(6):
        for s in (-1,1):
            g.box(x+.066+.091*j,-.036,z+.164+.047*s,.003,.004,.069,m.paper)
    for v in (.081,.151,.177,.248):
        g.box(x+.294,-.036,z+v,.461,.004,.003,m.paper)
    for i in range(5):
        for j in (0,1):
            print_line(g,str(106+i if j else 105-i),x+.111+.091*i,-.037,
                       z+.115+.096*j,.015,.019,m.paper)
    for j in (0,1):
        for i,die in enumerate(dies.ROOMS):
            a,b = x-.222+j*.546,z-.0232-i*.0734
            g.box(a,-.037,b,.399,.006,.052,m.paper)
            print_line(g,str(101+5*j+i),a-.257,-.037,b,.021,.029,p.amber)
            dies.stamp(g,die,x+j*.546,-.04,z,.0013,p.rail)
    st.add('科技展窗',SIGNS,sloping(g),
           note='实验楼双语牌、铜牌、中心导览与十室编号按门口近景制作。小字、图例与底纹从简。')


HALL_END = 10.395


def _inside(g):
    # Along the corridor instead of along a fixed world northing.
    g.verts[:] = [(x-YAW*y,front(x)+y,z) for x,y,z in g.verts]
    return g


def hallway(st,m,p):
    a,b = D+.036,E-.036
    x = .5*(a+b)
    g = Shape()
    grain(p.tile,21.,.00046,.19)
    end = HALL_END
    cuboid(g,a-.083,.188,.634,b+.084,end+.027,.876,p.shadow)
    cuboid(g,a-.05,.19,.875,b+.05,end+.041,.895,p.rim)
    cuboid(g,a-.065,.239,.872,a,end+.023,4.232,p.cream)
    cuboid(g,b,.239,.872,b+.086,end+.023,4.232,p.cream)
    cuboid(g,a-.085,.225,4.162,b+.086,end+.218,4.968,p.cream)
    for u in (a,b):
        g.box(u,end*.5+.12,.987,.045,end-.213,.186,p.rim)
        g.box(u,end*.5+.12,1.081,.052,end-.213,.012,p.seam)
        g.box(u,end*.5+.12,4.145,.053,end-.213,.034,p.plinth)
    for s in (-1,1):
        for i in range(11):
            start = .229+(end-.224)*i/11
            stop = .229+(end-.224)*(i+1)/11
            g.box(x+.471*s,(start+stop)*.5,.896,.939,stop-start-.002,.012,p.tile)
        g.box(x+s,.5*end+.114,.896,.112,end-.227,.011,p.rail)
    # Left utility panel, recessed timber door and fixed transom.
    g.box(a+.01,1.917,2.12,.033,1.148,2.462,p.plinth)
    g.box(a+.031,1.917,2.108,.021,1.074,2.394,p.cream)
    g.box(a+.049,1.536,2.05,.019,.096,.039,p.rail)
    for y in (7.614,8.802):
        g.box(a+.018,y,2.35,.057,.09,2.938,p.wood)
    g.box(a+.018,8.205,3.789,.056,1.246,.086,p.wood)
    g.box(a+.016,8.205,2.147,.026,1.13,2.489,p.door)
    g.box(a+.016,8.205,3.57,.025,1.131,.376,p.frost)
    for z,h in ((1.409,.627),(2.556,1.21)):
        g.box(a+.033,8.205,z,.012,.937,h,p.wood)
        g.box(a+.039,8.205,z,.018,.877,h-.064,p.door)
    g.box(a+.066,7.868,1.954,.055,.057,.19,p.brass)
    g.box(a+.103,7.951,1.979,.021,.174,.021,p.silver)
    for y in (.708,4.691,8.644):
        g.rod((x,y,4.116),(x,y,4.179),.114,p.plinth,16)
        g.rod((x,y,4.112),(x,y,4.121),.101,m.lamp,16)
    g.box(x,.437,4.043,.375,.072,.141,p.strip)
    g.box(x,.475,4.048,.205,.009,.053,m.white)
    g.box(x,end-.057,4.014,b-a,.273,.302,p.cream)
    st.add('实验楼内廊',HALL,_inside(g),
           note='木门、细蓝边黑踢脚、门楣及两列磨石砖据由内向外、反向回看的镜头定位。门后房间不展开。')

    g = Shape()
    # Two notices on the left, a narrow strip of display panels opposite.
    # The headings and diagrams are reduced to grouped coloured bars.
    for i in range(2):
        y = 5.052+i*.71
        g.box(a+.023,y,2.67,.042,.623,.904,m.paper)
        g.box(a+.045,y,3.037,.008,.413,.021,m.blue)
        for k in range(4):
            z = 2.933-k*.187
            g.box(a+.046,y,z,.006,.522,.029,m.blue)
            for j in range(4):
                g.box(a+.046,y+.016*(j%3),z-.043-.025*j,.006,.476-.042*(j%3),.009,p.rail)
    g.box(a+.014,6.38,2.702,.027,.482,.716,p.cream)
    g.box(a+.03,6.38,2.942,.01,.482,.207,p.green)
    g.box(a+.138,7.476,3.231,.28,.052,.388,m.white)
    g.box(a+.141,7.446,3.382,.251,.014,.038,m.blue)
    for i in range(6):
        y = 2.617+i*.829
        g.box(b-.023,y,2.607,.043,.826,2.167,m.paper)
        g.box(b-.047,y,3.547,.011,.57,.035,p.rail)
        g.box(b-.049,y,3.052,.015,.767,.687,(p.grey,p.azure,p.seam)[i%3])
        for k in range(4):
            g.box(b-.049,y,2.578-.049*k,.013,.682-.043*(k%3),.014,p.rail)
        if i%2:
            g.box(b-.05,y,2.018,.018,.674,.423,p.shadow)
        else:
            for k in range(3):
                g.box(b-.05,y+.197*(k-1),1.982,.018,.176,.353,p.grey)
    st.add('实验楼内廊',POSTERS,_inside(g),note='两组说明板及对面长展板，只画边框、蓝标题和分组图示。')

    g = Shape()
    # The transverse gallery ends locally at the two returns. The photographs
    # show its frosted, metal-framed display with chemistry pictograms.
    u,v = -73.761,-68.677
    near,far = 158.286,162.28
    cuboid(g,u,near,.627,v,far,.901,p.tile)
    cuboid(g,u,near,4.112,v,far,4.966,p.cream)
    for x in (u,v):
        g.box(x,.5*(near+far),2.544,.052,far-near,3.383,p.shadow)
        g.box(x,.5*(near+far),.976,.078,far-near,.173,p.rim)
    for l,r in ((u,-72.566),(-70.318,v)):
        cuboid(g,l,near-.053,.899,r,near+.075,4.19,p.cream)
        cuboid(g,l,near-.055,.888,r,near+.085,1.054,p.rim)
    for i in range(4):
        g.box((u+v)/2,near+.973*i,.901,v-u,.004,.002,p.seam)
    for i in range(5):
        g.box(u+1.019*i,near+1.99,.901,.004,3.979,.002,p.seam)
    cx = -71.258
    cuboid(g,u,far-.074,.891,v,far,4.191,p.cream)
    rim(g,cx,2.599,4.235,2.612,far-.107,.078,.084,p.silver)
    g.box(cx,far-.137,2.6,4.105,.032,2.472,p.frost)
    for z in (1.75,1.797,3.186,3.233):
        g.box(cx,far-.158,z,4.099,.016,.014,p.rail)
    for i in range(4):
        x = cx+(i-1.5)*.905
        z = 2.486+.12*(i%2)
        y = far-.163
        if i%2:
            pts = [(x+.25*cos(j*tau/6),y,z+.25*sin(j*tau/6)) for j in range(6)]
            for a,b in zip(pts,pts[1:]+pts[:1]):
                beam(g,a,b,.011,.021,p.rail,(0,1,0))
                disc(g,a[0],a[2],.043,-y-.013,-y+.002,p.rail,10)
        else:
            pts = [(x+s*a,y,z+b) for s in (-1,1) for a,b in ((.068,.297),(.068,.101),(.238,-.21))]
            for a,b in zip(pts[:2]+pts[3:5],pts[1:3]+pts[4:]):
                beam(g,a,b,.011,.026,p.rail,(0,1,0))
            g.box(x,y,z-.211,.48,.013,.029,p.rail)
            g.box(x,y,z+.296,.194,.013,.031,p.rail)
    st.add('实验楼内廊','横廊尽端磨砂展窗',g,
           note='内廊尽端见磨砂玻璃、化学图案及横向过道。仅复原从入口可见的区段，深度及两侧收口估计。')


def join_line(x):
    a,b = INNER
    u,v = CORNER
    return b+(v-b)*(x-a)/(u-a)-.26


def connection():
    """South edge of the strip attached to the laboratory. World metres."""
    return dict(start=(INNER[0]-.26,join_line(INNER[0]-.26)),
                end=(CORNER[0]+.26,join_line(CORNER[0]+.26)),
                beam=(4.628,4.892),roof=(4.892,5.194),columns=(INNER,CORNER))


def canopy(st,m,p):
    g = Shape()
    edge = connection()
    lo,hi = edge['beam']
    left,right = edge['start'],edge['end']
    x0,x1 = left[0],right[0]
    back = ((x1,front(x1)+.058),(x0,front(x0)+.058))
    section(g,[left,right,(x1,right[1]+.52),(x0,left[1]+.52)],lo,hi,p.cream)
    section(g,[left,right,*back],hi-.001,edge['roof'][1],p.cream)
    for x,y in (INNER,CORNER):
        for z,h,r,mat in ((.878,1.023,.255,p.plinth),(1.022,1.039,.253,p.seam),
                          (1.037,4.632,.25,p.cream)):
            g.rod((x,y,z),(x,y,h),r,mat,32)
        for i in range(3):
            z = 4.462-i*.166
            g.rod((x,y,z),(x,y,z+.012),.251,p.shadow,32)
    # The pale downpipe and capped lateral fall just in front of the east post.
    x,y = -65.978,147.629
    g.rod((x,y,.876),(x,y,4.66),.066,m.chalk,18)
    for z in (.96,2.113,2.347,3.112,4.162):
        g.rod((x,y,z),(x,y,z+.035),.075,p.plinth,18)
        g.rod((x,y,z+.004),(x,y,z+.027),.076,m.chalk,18)
    for k in (1.44,3.117,4.168):
        g.box(x+.115,y+.08,k,.223,.051,.022,p.brass)
    for a,b,r,mat in ((0.,.089,.066,m.chalk),(.087,.111,.074,p.plinth),
                      (.103,.126,.059,m.chalk),(.121,.143,.024,p.cream)):
        g.rod((x-.814*a,y-.581*a,2.217),(x-.814*b,y-.581*b,2.217),r,mat,12)
    st.add('柱廊',EAVES,g,
           note='两根贴墙圆柱、脚套、柱头三圈凹槽与东端落水管按反看和出门镜头制作。梁高、屋面搭接估计。')


def install(st,m):
    import gallery_awards as aw
    p = Skin()
    surround(st,p)
    end_post(st,p)
    exhibits(st,m,p)
    entrance(st,m,p)
    signs(st,m,p)
    aw.install(st,m,p)
    hallway(st,m,p)
    canopy(st,m,p)


def verify():
    sc,src = scene('31'),scene('01')
    labels = (CASES,LEFT,RIGHT,DOOR,SIGNS,JAMB,EAVES,COURT,HALL,POSTERS,'横廊尽端磨砂展窗')
    pieces = [sc.objects[TAG+n] for n in labels]
    shell = sc.objects[TAG+FACET]
    require(all(list(ob.users_scene)==[sc] for ob in pieces+[shell]) and
            LAB not in sc.objects and shell.data!=src.objects[LAB].data and
            len(src.objects[LAB].data.vertices)==2064 and len(shell.data.vertices)==2068,
            'Laboratory face in scene 31')
    require(TAG+'展窗转角红筒' not in sc.objects,'Previous corner cylinder')
    for i in RETIRED:
        require(WINDOW+str(i) in src.objects and WINDOW+str(i) not in sc.objects and
                TAG+FRAME+str(i) not in sc.objects,
                'Old laboratory sashes')
    partial = sc.objects[TAG+FRAME+'606']
    require(len(src.objects[WINDOW+'606'].data.vertices)==208 and
            len(partial.data.vertices)==144 and WINDOW+'606' not in sc.objects and
            list(partial.users_scene)==[sc],'North sash return')
    inst = [*END_ROWS,*(i for _,ids in SOUTH_ROWS for i in ids)]
    for i in inst:
        key = WINDOW+str(i)
        ob = sc.objects[TAG+FRAME+str(i)]
        old = src.objects[key]
        require(key not in sc.objects and ob.data==old.data and list(ob.users_scene)==[sc] and
                ob.parent==old.parent and abs(ob.matrix_world.translation.z-ob['HZ2_原窗高度'])<.0001 and
                (ob.matrix_world.translation-Vector(ob['HZ2_校核中心'])).length<.0001,
                'Moved laboratory sashes')
    bvh = tree([*pieces,shell],Matrix.Identity(4))

    def probe(x,z,depth,msg):
        y = front(x)
        q = bvh.ray_cast(Vector((x,y-1.,z)),Vector((0,1,0)),2.3)[0]
        require(q is not None and abs(q.y-y-depth)<.001,msg)

    for l,r in BAYS:
        for a,b in LEVELS:
            for t in (.16,.5,.84):
                probe(l+(r-l)*t,(a+b)*.5,.125,'Science case glazing')
    for j in (0,1):
        for i in range(5):
            probe(MAP[0]-.415+.546*j,MAP[1]-.026-.0711*i,-.040,'Room insert')
    probe(-79.433,3.88,-.0365,'Bilingual plaque')
    probe(-69.541,3.736,-.035,'Chemistry plaque')
    probe(-67.541,4.213,.129,'High laboratory window')
    cases = tree(pieces[1:3],Matrix.Identity(4))
    for x,y,h,_ in ROCKETS:
        a = front(x)
        q = cases.ray_cast(Vector((x,a+.105,BED+.584*h)),Vector((0,1,0)),1.)[0]
        require(q and abs(q.y-a-y+.029*h)<.004,'Spacecraft positions')
    for x,y in ((-74.908,.586),(-73.883,.643)):
        x += .185
        a = front(x)
        q = cases.ray_cast(Vector((x,a+.144,BED+.024)),Vector((0,1,0)),1.)[0]
        require(q and abs(q.y-a-y+.1345)<.001,'Robot stands')
    for x,y in (INNER,CORNER):
        q = bvh.ray_cast(Vector((x,y-.57,2.73)),Vector((0,1,0)),1.)[0]
        require(q and abs(q.y-y+.25)<.001,'Doorway columns')
    probe(D+.435,SILL,.129,'Laboratory door header')
    x = (D+E)*.5
    for t in (1.37,4.95,9.43,11.28,13.14):
        q = bvh.ray_cast(Vector((x-YAW*t,front(x)+t,1.837)),Vector((0,0,-1)),1.3)[0]
        require(q and .891<q.z<.908,'Continuous vestibule floor')
    for s in (-1,1):
        q = bvh.ray_cast(Vector((x,front(x)+.734,2.312)),Vector((s,0,0)),1.6)[0]
        require(q and .908<abs(q.x-x)<1.051,'Inward-open leaves')
    for t in (-.27,0.,.27):
        pos = Vector((x+t,front(x)-.08,2.365))
        q = bvh.ray_cast(pos,Vector((-YAW,1.,0)),15.)[0]
        require(q and 161.925<q.y<162.21,'Entrance to frosted display')
    for y in (144.861,145.581,146.385):
        require(bvh.ray_cast(Vector((-78.49,y,2.63)),Vector((-1,0,0)),5.)[0] is None,
                'Sight line to hall')
    import gallery_awards as aw
    return dict(inlays=aw.verify(),cases=2,transoms=2,glazing_samples=12,display_bounds=BAYS,levels=LEVELS,
                white_slots=10,launchers=len(ROCKETS),shelves=len(ORBIT)+len(ROBOT),
                window_instances=len(inst),partial_sash=1,retired_windows=len(RETIRED),link=connection(),
                hall=round(BACK-front(x),3),door_leaves=2)
