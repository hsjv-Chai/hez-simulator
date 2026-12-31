# SPDX-License-Identifier: GPL-3.0-or-later
"""South court study, kept out of the two source scenes.
Import is inert. apply() prepares geometry without linking to a scene.
activate() makes a separate review scene. set_enabled(review, bool) swaps
two branches on that review scene only. All functions return JSON data.
"""
import math
from mathutils import Matrix, Vector
import bpy


_PREFIX = "J2·"
_TAG = "hz2_joint130_west"
_VERSION = "west-1"
_REVIEW = "35  西区大阶 | 对照备选"
_SET = "J2·西区大阶 · 可选构件"
_BASE = "16 录屏校正"
_COURT = "国际部 · 前庭"
_ENTRANCE = "国际部 · 折角门厅"
_REVISED = "J2·西区大阶 · 替换支路"

_LOW, _DECK = .1194, 2.522
_RUN, _MID = .3615, .424
_RISE = (_DECK-_LOW)/21
_W, _E = -194.72, -184.30
_TOE = 44.125
_HEAD = _TOE+20*_RUN+_MID
_PIVOT = (-192.7257,61.5057)
_POSE = (-185.315554,38.572597,2.598495,
         -18.531698,4.813820,3.153533,1323.762762,-23.271367,59.412436)


def _mat(name, rgb, rough=.77, metal=0.0):
    key = _PREFIX + '西阶·' + name
    m = bpy.data.materials.get(key)
    if m is not None:
        if m.get(_TAG) != _VERSION:
            raise RuntimeError("同名材质已有其他用途 " + key)
        return m
    m = bpy.data.materials.new(key)
    m[_TAG] = _VERSION
    m.diffuse_color = (*rgb, 1.)
    m.roughness = rough
    m.metallic = metal
    m.use_nodes = True
    bs = next(node for node in m.node_tree.nodes if node.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = (*rgb, 1.)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    if name in ("荔枝面花岗岩","浅灰踏面","磨圆板边","平台灰岩","贴面墙"):
        # Keep the base swatch as a fallback in interchange formats.
        nodes,link=m.node_tree.nodes,m.node_tree.links.new
        tex=nodes.new('ShaderNodeTexCoord')
        tex.location=(-1000,130)
        fine=nodes.new('ShaderNodeTexNoise')
        fine.location=(-780,130)
        fine.inputs['Scale'].default_value=156.
        fine.inputs['Detail'].default_value=2.5
        fine.inputs['Roughness'].default_value=.625
        cast=nodes.new('ShaderNodeValToRGB')
        cast.location=(-472,240)
        for e,p,a in zip(cast.color_ramp.elements,(.27,.75),(.715,1.204)):
            e.position=p
            e.color=(*(min(1.,a*c) for c in rgb),1.)
        bump=nodes.new('ShaderNodeBump')
        bump.location=(-460,-10)
        bump.inputs['Strength'].default_value=.19
        bump.inputs['Distance'].default_value=.0014
        link(tex.outputs['Object'],fine.inputs['Vector'])
        link(fine.outputs['Fac'],cast.inputs['Fac'])
        link(fine.outputs['Fac'],bump.inputs['Height'])
        link(cast.outputs['Color'],bs.inputs['Base Color'])
        link(bump.outputs['Normal'],bs.inputs['Normal'])
    return m


def _finish():
    return dict(
        riser=_mat("荔枝面花岗岩",(.295,.284,.278),.87),
        stone=_mat("浅灰踏面",(.495,.478,.453),.81),
        edge=_mat("磨圆板边",(.517,.505,.491),.60),
        dark=_mat("踏面防滑槽",(.170,.164,.149),.92),
        side=_mat("贴面墙",(.52,.461,.394),.74),
        deck=_mat("平台灰岩",(.374,.365,.344),.85),
        joint=_mat("细拼缝",(.218,.215,.198),.9),
        silver=_mat("银灰收边",(.43,.46,.465),.31,.55),
        white=_mat("白色挑梁",(.704,.72,.710),.49,.09),
        shade=_mat("后衬",(.077,.083,.085),.79),
        linen=_mat("帘片",(.513,.536,.502),.87),
        film=_mat("玻璃腰带",(.251,.271,.283),.42),
        window=_mat("门玻璃",(.051,.078,.095),.245,.245),
        blue=_mat("门侧亮",(.091,.117,.132),.31,.218),
        skylight=_mat("夹层雨篷",(.525,.641,.675),.31,.07))


class _Mesh:
    """A small builder for closed components in metres."""

    def __init__(self):
        self.v, self.f, self.i, self.materials = [], [], [], []

    def _add(self, points, faces, mat):
        base = len(self.v)
        self.v.extend(points)
        if mat not in self.materials:
            self.materials.append(mat)
        slot = self.materials.index(mat)
        for f in faces:
            self.f.append(tuple(base+j for j in f))
            self.i.append(slot)

    def box(self,x0,x1,y0,y1,z0,z1,m):
        assert x0<x1 and y0<y1 and z0<z1
        self.span(x0,x1,[(y0,z0),(y1,z0),(y1,z1),(y0,z1)],m)

    def slab(self,xy,z0,z1,m):
        p=list(xy)
        if sum(x*yy-xx*y for (x,y),(xx,yy) in zip(p,p[1:]+p[:1]))<0:
            p.reverse()
        n=len(p)
        v=[(x,y,z) for z in (z0,z1) for x,y in p]
        f=[tuple(reversed(range(n))), tuple(range(n,2*n))]
        for i in range(n):
            j=(i+1)%n
            f.append((i,j,j+n,i+n))
        self._add(v,f,m)

    def span(self, x0,x1,yz,mat,fan=False):
        """Extrude a y,z side view between two x coordinates."""
        p=list(yz)
        if sum(y*zz-yy*z for (y,z),(yy,zz) in zip(p,p[1:]+p[:1])) < 0:
            p.reverse()
        n=len(p)
        v=[(x,y,z) for x in (x0,x1) for y,z in p]
        if fan:
            # Bottom rear corner sees all steps. An explicit fan avoids
            # slivers from tessellating the collinear stair noses.
            f=[(0,i+1,i) for i in range(1,n-1)]
            f.extend((n,n+i,n+i+1) for i in range(1,n-1))
        else:
            f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        for i in range(n):
            j=(i+1)%n
            f.append((i,j,j+n,i+n))
        self._add(v,f,mat)

    def rod(self, a, b, r, mat, sides=8):
        a,b = Vector(a),Vector(b)
        d = (b-a).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        pts = [tuple(p+r*(math.cos(k*math.tau/sides)*u+
                          math.sin(k*math.tau/sides)*v))
               for p in (a,b) for k in range(sides)]
        f = [tuple(reversed(range(sides))),tuple(range(sides,2*sides))]
        for i in range(sides):
            j = (i+1)%sides
            f.append((i,j,j+sides,i+sides))
        self._add(pts,f,mat)

    def emit(self, label, col, origin, note):
        key = _PREFIX+label
        if bpy.data.objects.get(key):
            raise RuntimeError("已存在同名对象 " + key)
        me = bpy.data.meshes.new(key)
        me.from_pydata(self.v,[],self.f)
        for m in self.materials:
            me.materials.append(m)
        me.polygons.foreach_set('material_index',self.i)
        me.update()
        if me.validate(verbose=False):
            raise RuntimeError("构件网格校验失败 " + label)
        ob = bpy.data.objects.new(key,me)
        col.objects.link(ob)
        ob[_TAG] = _VERSION
        ob["复原依据"] = note
        ob.matrix_basis = Matrix.Translation(Vector(origin))
        return ob


def _step_geometry(col,mat):
    # Ascending north. The broad intermediate tread follows the tenth rise.
    g=_Mesh()
    width=_E-_W
    length=_HEAD-_TOE
    run_end=length+_RUN
    top=[i*_RUN+(_MID if i>=10 else 0.) for i in range(21)]
    tread=top[1:]+[run_end]
    levels=[(i+1)*_RISE for i in range(21)]
    side=[(run_end,-.18)]
    for y0,y1,z in reversed(list(zip(top,tread,levels))):
        side.extend(((y1,z-.046),(y0,z-.046)))
    side.append((0,-.18))
    g.span(0,width,side,mat['riser'],fan=True)
    for i,(y0,y1,z) in enumerate(zip(top,tread,levels)):
        g.span(0,width,
               [(y0-.023,z-.046),(y1,z-.046),(y1,z),(y0-.017,z),
                (y0-.027,z-.0055),(y0-.031,z-.017),(y0-.031,z-.035)],
               mat['stone'])
        for k in range(1,11):
            x=(k+(.23 if i%2 else -.23))*width/11
            g.box(x-.003,x+.003,y0-.014,y1-.001,z-.007,z+.0015,mat['joint'])
            g.box(x-.003,x+.003,y0-.0325,y0-.026,z-.036,z-.011,mat['joint'])
        # Two narrow grooves and a separate drip just below each nosing.
        for j in (.029,.045):
            g.box(.001,width-.001,y0+j,y0+j+.007,z-.004,z+.0009,mat['dark'])
        g.box(.001,width-.001,y0-.008,y0+.007,z-.058,z-.047,mat['dark'])
    st=g.emit("南阶 · 花岗岩下十上十一",col,(_W,_TOE,_LOW),
              "车窗近照的两段石阶和中段加宽踏面。左端受遮，西界暂按落客道拟合。")
    st['下段级数']=10
    st['上段级数']=11
    st['踏面进深']=_RUN
    st['单级升高']=_RISE
    st['中段加宽']=_MID
    # The street meets the western half lower than the existing paving.
    a=_Mesh()
    a.span(-.180,-190.464-_W,
           [(-.75,-.166),(.075,-.166),(.075,0),(-.25,0),(-.75,-.104)],
           mat['deck'])
    a.emit("南阶 · 接路铺地",col,(_W,_TOE,_LOW),
           "按现有路面与前庭标高补短接坡。车窗下缘未拍全，形状待核。")
    h=_Mesh()
    stations=[(0,levels[0]+.106),(top[9],levels[9]+.106),
              (top[9]+_MID,levels[9]+.106),(length,levels[-1]+.106),
              (run_end,levels[-1]+.106)]
    for x0,x1 in ((-.17,0),(width,width+.17)):
        for j,((y0,z0),(y1,z1)) in enumerate(zip(stations,stations[1:])):
            h.span(x0,x1,[(y0,-.16),(y1,-.16),(y1,z1-.048),(y0,z0-.048)],
                   mat['side'])
            h.span(x0-.009,x1+.009,[(y0,z0-.048),(y1,z1-.048),
                   (y1,z1),(y0,z0)],mat['edge'])
            if j in (0,2):
                for k in range(1,5):
                    t=k/5
                    y=y0+(y1-y0)*t
                    z=z0+(z1-z0)*t
                    h.box(x0-.011,x1+.011,y-.004,y+.004,z-.05,z+.002,mat['joint'])
    h.emit("南阶 · 侧石与压顶",col,(_W,_TOE,_LOW),
           "近照可见东侧石边。西侧被遮，按同高度收口，未推定栏杆。")


def _landing(col,mat):
    g=_Mesh()
    # Align the northern end with the original court's visible gray plinth.
    start=_HEAD+_RUN
    boundary=[(_W,start),(_E,start),(_E,63.190),(-189.062,63.190),
              (-189.062,64.10),(-190.27,64.10),(-190.27,63.50),
              (-194.75,59.02),(-196.48,59.02),(-196.48,57.16),
              (_W,54.88)]
    xy=[(x-_W,y-start) for x,y in boundary]
    g.slab(xy,-.17,_DECK-_LOW-.067,mat['side'])
    g.slab(xy,_DECK-_LOW-.067,_DECK-_LOW,mat['deck'])
    h=_DECK-_LOW
    for k in range(1,9):
        x=(_E-_W)*k/9
        y=min(63.18,59.0057+x-.01)-start
        g.box(x-.004,x+.004,.005,y,h-.011,h+.001,mat['joint'])
    for k in range(1,11):
        y=k*.98
        x=max(.01,start+y-59.00)
        g.box(x,_E-_W-.005,y-.004,y+.004,h-.012,h+.0015,mat['joint'])
    g.box(_E-_W,_E-_W+.17,0,57.70-start,-.147,h+.058,mat['side'])
    g.box(_E-_W-.009,_E-_W+.179,0,57.70-start,h+.058,h+.106,mat['edge'])
    g.emit("南阶 · 门前高台与拱架衔接",col,(_W,start,_LOW),
           "高台接原拱架基座。西侧收分、深度和东侧门廊间接缝尚无完整航拍。")


def _portal(col,mat):
    g=_Mesh()
    opening=1.315
    for x0,x1 in ((-1.635,-opening),(opening,1.635)):
        g.box(x0,x1,-.564,-.307,.002,2.956,mat['side'])
        g.box(x0+.012,x1-.012,-.569,-.557,.024,.126,mat['edge'])
    g.box(-opening,opening,-.54,-.311,2.73,2.956,mat['side'])
    g.box(-opening,opening,-.481,-.31,.002,2.73,mat['shade'])
    lines=(-opening,-.777,0,.777,opening)
    for j,(x0,x1) in enumerate(zip(lines,lines[1:])):
        a,b=x0+.014,x1-.014
        g.box(a,b,-.494,-.479,.035,2.715,mat['blue' if j in (0,3) else 'window'])
        g.box(a+.002,b-.002,-.497,-.491,.935,1.043,mat['film'])
        g.box(a,b,-.498,-.492,2.018,2.713,mat['linen'])
        for k in range(1,9):
            x=a+(b-a)*k/9
            g.box(x-.006,x+.006,-.501,-.496,2.03,2.70,mat['white'])
    for x in lines:
        g.box(x-.017,x+.017,-.536,-.464,.017,2.731,mat['silver'])
    for z in (.031,2.012,2.726):
        g.box(-opening-.003,opening+.003,-.544,-.452,z-.02,z+.02,mat['silver'])
    for x in (-.101,.101):
        for z in (.59,1.463):
            g.rod((x,-.495,z),(x,-.643,z),.013,mat['silver'],10)
            g.rod((x,-.499,z),(x,-.517,z),.027,mat['silver'],12)
        g.rod((x,-.642,.506),(x,-.642,1.547),.016,mat['silver'],12)
    g.box(-1.36,1.36,-.666,-.363,.0001,.023,mat['riser'])
    o=g.emit("西区折角 · 双扇玻璃门与侧亮",col,(*_PIVOT,_DECK),
             "门廊升至石阶上平台，四片玻璃、横向磨砂带、上部帘片和拉手按近照。")
    o.rotation_euler.z=math.pi/4
    h=_Mesh()
    for i in range(5):
        x=.888*(i-2)
        h.box(x-.052,x+.052,-.691,-.355,2.853,3.161,mat['white'])
        h.span(x-.048,x+.048,
               [(-2.455,3.03),(-.493,2.968),(-.493,3.176),(-2.455,3.153)],
               mat['white'])
        h.rod((x,-.642,2.909),(x,-1.83,3.069),.024,mat['white'])
    for i in range(4):
        x=.888*(i-2)
        h.span(x+.008,x+.880,
               [(-2.452,3.157),(-.493,3.18),(-.493,3.205),(-2.452,3.182)],
               mat['skylight'])
    for y in (-2.452,-.51):
        h.box(-1.848,1.848,y-.034,y+.034,3.076,3.181,mat['silver'])
    h.rod((-1.85,-2.484,3.187),(1.85,-2.484,3.187),.027,mat['silver'],12)
    g=mat['skylight']
    g.diffuse_color=(*g.diffuse_color[:3],.42)
    bs=next(n for n in g.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Alpha'].default_value=.42
    if hasattr(g,'surface_render_method'):
        g.surface_render_method='DITHERED'
    o=h.emit("西区折角 · 五挑梁玻璃雨篷",col,(*_PIVOT,_DECK),
             "近照横向前梁、薄面板和五个白色托臂。材质通透度估计。")
    o.rotation_euler.z=math.pi/4


def _camera(scene):
    x,y,z,az,el,roll,f,sx,sy=_POSE
    a,b,g=map(math.radians,(az,el,roll))
    s,k=math.sin,math.cos
    i=Vector((k(a),-s(a),0.))
    j=Vector((-s(a)*s(b),-k(a)*s(b),k(b)))
    d=Vector((s(a)*k(b),k(a)*k(b),s(b)))
    pose=Matrix((i*k(g)+j*s(g),j*k(g)-i*s(g),-d)).transposed().to_4x4()
    pose.translation=(x,y,z)
    label=_PREFIX+"西区南阶 · 车窗近照对照"
    data=bpy.data.cameras.new(label)
    ob=bpy.data.objects.new(label,data)
    ob[_TAG]=_VERSION
    scene.collection.objects.link(ob)
    ob.matrix_world=pose
    data.sensor_fit='HORIZONTAL'
    data.sensor_width=36.
    data.lens=f*36./1280
    data.shift_x=-sx/1280
    data.shift_y=sy/1280
    data.clip_start=.1
    data.clip_end=1800.
    data.dof.use_dof=False
    scene.camera=ob
    scene.render.resolution_x=1280
    scene.render.resolution_y=1706
    scene.render.resolution_percentage=100
    scene.render.pixel_aspect_x=scene.render.pixel_aspect_y=1.
    scene.render.use_border=False
    scene.render.use_crop_to_border=False
    return ob


_FLOWER="长方形花台 · 白色石压顶"
_PLANTS="双排盆栽 · 苏铁与棕榈"
_POT="西侧草坪与散植灌木"
_BENCH="条凳 · 浅色端板和坐面"
_SHRUB="灌木 · 桂.679"
_LIGHT="白色窗下板与深色钢窗"
_PORTAL="深门洞 · 双扇门及侧亮"
_CANOPY="薄雨篷与门侧标板"
_COPIES=(_FLOWER,_PLANTS,_POT,_BENCH,_LIGHT)
_OMIT=(_PORTAL,_CANOPY,_SHRUB)


def _check_source(scene):
    base=scene.collection.children.get(_BASE)
    if base is None:
        raise ValueError("对照源需直接包含 "+_BASE)
    for name,names in ((_COURT,(_FLOWER,_PLANTS,_POT,_BENCH,_SHRUB)),
                       (_ENTRANCE,(_PORTAL,_CANOPY,_LIGHT))):
        sub=base.children[name]
        for label in names:
            ob=sub.objects.get(label)
            if (not ob or ob.type!='MESH' or len(ob.users_collection)!=1
                    or ob.children or ob.modifiers or ob.data.shape_keys):
                raise RuntimeError("源件层级已变，请先核对 "+label)
    def check(label,anchor,epsilon=.025):
        ob=scene.objects[label]
        box=[ob.matrix_world@Vector(v) for v in ob.bound_box]
        if any(abs(min(p[k] for p in box)-a)>epsilon
               for k,a in enumerate(anchor)):
            raise RuntimeError("原始平面位置已变，请重核 "+label)
    check(_PORTAL,(-194.493,59.067,.067))
    check(_FLOWER,(-187.324,44.021,.095))
    check(_PLANTS,(-197.60,44.30,.073))
    check(_SHRUB,(-186.22,42.28,-.05))
    check("拱形半透明顶 · 拉索与三角桁架",(-189.062,63.190,.020))
    return base


def _offset_copy(source,sub):
    name=source.name
    out=source.copy()
    out.data=source.data.copy()
    out.name=out.data.name=_PREFIX+"对照·"+name
    out[_TAG]=_VERSION
    out["源件"]=name
    sub.objects.unlink(source)
    sub.objects.link(out)
    world=source.matrix_world.copy()
    inverse=world.inverted()
    points=[world@v.co for v in source.data.vertices]
    if name==_PLANTS:
        left=min(p.z for p in points if 54.<p.y<60.)
        right=min(p.z for p in points if p.y>=60.)
    moved=0
    for v,p in zip(out.data.vertices,points):
        x,y,z=p
        if name==_FLOWER:
            # Preserve the western cap and leave the far eastern edge fixed.
            a,b=-184.10,-162.712
            p.x+=3.266*min(1.,max(0.,(b-x)/(b-a)))
        elif name==_PLANTS:
            if y>=60.:
                p.z+=_DECK-right
            elif y>54.:
                p.x+=1.789
                p.y-=.158
                p.z+=_DECK-left
            elif x<-184.1:
                p.x+=3.266
        elif name==_POT and y<46.:
            p.x+=5.288
            p.y-=1.045
        elif name==_BENCH and x<-182.90:
            p.x+=.536
        elif name==_LIGHT and z<9.:
            # Fit just the first steel window opening above the new canopy.
            # Higher units retain their source geometry and proportions.
            side=.5*((x-_PIVOT[0])+(y-_PIVOT[1]))
            p.x-=.168*side
            p.y-=.168*side
            p.z=6.57+(z-6.023)*(.595 if z<6.023 else .82)
        else:
            continue
        if max(abs(x-p.x),abs(y-p.y),abs(z-p.z))<1.e-6:
            continue
        moved+=1
        v.co=inverse@p
    if not moved:
        raise RuntimeError("未找到拟合区段 "+name)
    out.data.update()
    out["修订点数"]=moved
    return out


def _branch(original):
    if bpy.data.collections.get(_REVISED):
        raise RuntimeError("已有对照支路，请在原对照场景中切换")
    branch=original.copy()
    branch.name=_REVISED
    branch[_TAG]=_VERSION
    branch.use_fake_user=True
    for k in (_COURT,_ENTRANCE):
        old=original.children[k]
        sub=old.copy()
        sub.name=_PREFIX+"对照·"+old.name
        sub[_TAG]=_VERSION
        branch.children.link(sub)
        branch.children.unlink(old)
        for name in _OMIT:
            ob=old.objects.get(name)
            if ob:
                sub.objects.unlink(ob)
        for name in _COPIES:
            ob=old.objects.get(name)
            if ob:
                _offset_copy(ob,sub)
    return branch


def _summary(col):
    part=list(col.objects)
    return dict(objects=[],vertices=0,faces=0,
                optional=dict(collection=col.name,objects=[o.name for o in part],
                              vertices=sum(len(o.data.vertices) for o in part),
                              faces=sum(len(o.data.polygons) for o in part),
                              linked=any(col.name in sc.collection.children
                                         for sc in bpy.data.scenes)),
                stair=dict(risers=21,lower=10,upper=11,rise=_RISE,run=_RUN,
                           extra_landing=_MID,deck=_DECK,base=_LOW,
                           toe_y=_TOE,crest_y=_HEAD,
                           x_span=[_W,_E],entry_xy=list(_PIVOT)))


def apply():
    """Prepare an unlinked kit. No scene is modified."""
    col=bpy.data.collections.get(_SET)
    if col is not None:
        if col.get(_TAG)!=_VERSION or len(col.objects)!=6:
            raise RuntimeError("备选构件同名或已更改，请先核对")
        return dict(_summary(col),already_applied=True)
    col=bpy.data.collections.new(_SET)
    col.use_fake_user=True
    col[_TAG]=_VERSION
    mat=_finish()
    _step_geometry(col,mat)
    _landing(col,mat)
    _portal(col,mat)
    return dict(_summary(col),already_applied=False)


def _scene(value):
    return bpy.data.scenes[value] if isinstance(value,str) else value


def set_enabled(review_scene, enabled=True):
    """Toggle the private review copy. Reject all original scenes."""
    sc=_scene(review_scene)
    if sc is None or sc.get(_TAG)!=_VERSION or not sc.get("核对来源"):
        raise ValueError("只能在本模块创建的对照场景中切换")
    col=bpy.data.collections[_SET]
    ref=bpy.data.collections[_BASE]
    alt=bpy.data.collections[_REVISED]
    if col.get(_TAG)!=_VERSION or alt.get(_TAG)!=_VERSION:
        raise RuntimeError("比对支路已经更改")
    links=sc.collection.children
    added=[c for c in (ref,alt,col) if c.name in links]
    if added not in ([ref],[alt,col]):
        raise RuntimeError("对照场景的支路链接已变，请先核对")
    if bool(enabled)!=(alt in added):
        if enabled:
            links.link(alt)
            links.link(col)
            links.unlink(ref)
        else:
            links.link(ref)
            links.unlink(alt)
            links.unlink(col)
    sc["显示南阶备选"]=bool(enabled)
    copies=[o for o in alt.all_objects if o.get(_TAG)==_VERSION]
    return dict(scene=sc.name,source=sc["核对来源"],enabled=bool(enabled),
                camera=sc.camera.name if sc.camera else None,branch=alt.name,
                omitted=list(_OMIT),copies={o["源件"]:o.name for o in copies},
                **_summary(col))


def activate(source_scene=None,name=_REVIEW):
    """Use the current source or a scene/name. Never change the active scene."""
    source=_scene(source_scene) if source_scene is not None else bpy.context.scene
    existing=bpy.data.scenes.get(name)
    if existing is not None:
        if (existing.get(_TAG)!=_VERSION or
                (source!=existing and existing.get("核对来源")!=source.name)):
            raise ValueError("对照场景名已有其他用途 "+name)
        return set_enabled(existing,True)
    if source.get(_TAG)==_VERSION:
        raise ValueError("对照源须选原始场景")
    branch=_check_source(source)
    apply()
    _branch(branch)
    review=source.copy()
    review.name=name
    review[_TAG]=_VERSION
    review["核对来源"]=source.name
    _camera(review)
    return set_enabled(review,True)
