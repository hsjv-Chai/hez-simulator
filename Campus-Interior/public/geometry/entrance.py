# SPDX-License-Identifier: GPL-3.0-or-later
"""Photo-checked exterior details in the calibrated 01/31 scene.
Import is inert. Call apply() after loading the survey and selecting scene 01.
All additions are editable meshes. No fonts, images or machine paths are used.
"""
import math
from mathutils import Matrix, Vector
import bpy


_PREFIX = "J2·"
_TAG = "hz2_joint130_entrance"
_VERSION = "entrance-1"


def _mat(name, rgb, rough=.77, metal=0.0, light=0.0):
    key = _PREFIX + name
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
    if light:
        bs.inputs['Emission Color'].default_value = (*rgb, 1.)
        bs.inputs['Emission Strength'].default_value = light
    return m


def _source(collection, name):
    hits = [o for o in collection.objects
            if o.type == 'MESH' and o.name.split('.')[0] == name]
    if len(hits) != 1:
        raise RuntimeError("找不到唯一原件 " + collection.name + " / " + name)
    return hits[0]


def _verts(o, slot=None):
    if slot is None:
        for v in o.data.vertices:
            yield o.matrix_world @ v.co
    else:
        indices = {i for i, a in enumerate(o.material_slots)
                   if a.material and a.material.name == slot}
        ids = {i for f in o.data.polygons if f.material_index in indices
               for i in f.vertices}
        for i in sorted(ids):
            yield o.matrix_world @ o.data.vertices[i].co


class _Mesh:
    """Closed components. Profiles lie in the x,z plane, facing local -y."""

    def __init__(self, radius=None):
        self.v, self.f, self.i, self.materials = [], [], [], []
        self.radius = radius

    def _add(self, points, faces, mat):
        base = len(self.v)
        if self.radius is None:
            self.v.extend(points)
        else:
            r = self.radius
            self.v.extend(((r+y)*math.sin(x/r), (r+y)*math.cos(x/r)-r, z)
                          for x, y, z in points)
        if mat not in self.materials:
            self.materials.append(mat)
        slot = self.materials.index(mat)
        for f in faces:
            self.f.append(tuple(base+j for j in f))
            self.i.append(slot)

    def profile(self, xz, y_front, y_back, mat):
        assert y_back > y_front
        p = list(xz)
        area2 = sum(x*z1-x1*z for (x,z), (x1,z1) in zip(p, p[1:]+p[:1]))
        assert abs(area2) > 1.e-11
        if area2 < 0.:
            p.reverse()
        n = len(p)
        vs = [(x,y,z) for y in (y_front,y_back) for x,z in p]
        faces = [tuple(range(n)), tuple(reversed(range(n,2*n)))]
        for i in range(n):
            j = (i+1) % n
            faces.append((i,i+n,j+n,j))
        self._add(vs,faces,mat)

    def band(self, xzz, yf, yb, mat, step=.122):
        """Solid strip with sampled upper and lower lines, optionally curved."""
        q = [xzz[0]]
        for a,b in zip(xzz,xzz[1:]):
            assert a[0] < b[0]
            n = max(1,math.ceil((b[0]-a[0])/step))
            q.extend(tuple(s+(t-s)*i/n for s,t in zip(a,b))
                     for i in range(1,n+1))
        v, f = [], []
        for x,z0,z1 in q:
            assert z1 > z0 and yb > yf
            v.extend(((x,yf,z0),(x,yb,z0),(x,yb,z1),(x,yf,z1)))
        end = len(v)-4
        f.extend(((3,2,1,0),(end,end+1,end+2,end+3)))
        for i in range(0,end,4):
            for k in range(4):
                a, b = i+k, i+(k+1)%4
                f.append((a,b,b+4,a+4))
        self._add(v,f,mat)

    def box(self, x0,x1,y0,y1,z0,z1,mat):
        assert x0 < x1 and y0 < y1 and z0 < z1
        if self.radius and x1-x0 > .14:
            self.band([(x0,z0,z1),(x1,z0,z1)],y0,y1,mat)
        else:
            self.profile([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,mat)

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

    def emit(self, label, col, origin, parent, summary, note):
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
        if parent:
            ob.parent = parent
            ob.matrix_parent_inverse = parent.matrix_world.inverted_safe()
        ob.matrix_basis = Matrix.Translation(Vector(origin))
        summary["objects"].append(key)
        summary["faces"] += len(me.polygons)
        summary["vertices"] += len(me.vertices)
        return ob


def _title(g, ink):
    # Draw only the five readable characters. Coordinates follow the strokes
    # on the tablet, top to bottom, with tapered ends. The body is left bare.
    # Each tuple is a brush path in a 100 by 100 glyph.
    letters = (
        (  # 校
          [(11,41,8),(30,36,9),(42,35,6)],
          [(32,8,7),(30,32,9),(28,77,8),(25,94,4)],
          [(29,40,7),(18,59,9),(3,78,3)],
          [(31,45,6),(43,55,8)],
          [(56,9,7),(66,19,10)],
          [(44,35,6),(64,30,8),(85,27,9)],
          [(55,38,6),(44,53,5)],
          [(71,38,6),(86,48,8)],
          [(75,47,9),(66,66,8),(53,77,7),(34,86,3)],
          [(47,51,5),(62,63,7),(80,79,10),(97,86,5)]),
        (  # 史
          [(24,31,6),(30,53,8)],
          [(25,32,6),(51,28,8),(77,28,9),(70,52,8)],
          [(29,51,7),(51,48,8),(71,49,6)],
          [(51,4,9),(51,33,8),(49,53,9),(42,69,8),(27,80,8),(5,85,3)],
          [(19,59,6),(34,63,9),(68,85,9),(94,92,6)]),
        (  # 纪
          [(31,9,9),(20,25,8),(7,41,5),(28,38,6)],
          [(34,31,8),(18,50,8),(9,60,6),(35,54,5)],
          [(4,80,9),(17,76,9),(37,65,4)],
          [(45,27,6),(63,22,8),(78,24,8),(71,46,8)],
          [(47,48,6),(71,45,8)],
          [(47,44,7),(44,71,8),(49,83,9),(62,87,8),(85,85,9),(90,78,8),(90,60,3)]),
        (  # 念
          [(46,3,10),(35,20,9),(18,39,8),(2,49,3)],
          [(44,11,6),(62,26,8),(80,42,10),(95,48,6)],
          [(38,28,5),(53,32,7)],
          [(31,44,6),(47,42,8),(61,42,7),(51,56,6)],
          [(18,62,4),(11,81,9)],
          [(30,61,6),(31,75,8),(39,84,8),(55,87,7),(74,87,8),(66,74,5)],
          [(42,58,6),(51,69,8)],[(65,58,4),(78,65,9)]),
        (  # 碑
          [(9,24,7),(36,22,8)],[(24,25,7),(17,42,8),(3,55,4)],
          [(19,42,7),(20,60,6)],[(19,42,5),(35,39,6),(32,56,7),(19,59,6)],
          [(61,4,8),(51,21,5)],[(42,19,7),(44,48,8)],
          [(42,20,6),(62,17,8),(80,19,8),(76,46,8)],
          [(43,35,5),(75,32,6)],[(44,48,6),(76,46,7)],
          [(61,19,7),(58,40,8),(49,55,7),(34,63,3)],
          [(29,67,6),(57,62,8),(88,62,8)],
          [(64,50,8),(64,74,8),(62,96,5)]),
    )
    for i, strokes in enumerate(letters):
        _letter(g,ink,strokes,3.455,2.242-.184*i,.1425,.1235,-.126)


def _letter(g, ink, strokes, xc, top, width, height, y):
    depth=0
    for line in strokes:
        for a,b in zip(line,line[1:]):
            x0,z0,r0=a
            x1,z1,r1=b
            dx,dz=x1-x0,z1-z0
            l=math.hypot(dx,dz)
            ux,uz=dx/l,dz/l
            def p(x,z,r,end,side):
                return (xc+width*.01*(x-50+r*(end*.222*ux-side*.5*uz)),
                        top-height*.01*(z+r*(end*.222*uz+side*.5*ux)))
            q=[p(x0,z0,r0,-1,-1),p(x1,z1,r1,1,-1),
               p(x1,z1,r1,1,1),p(x0,z0,r0,-1,1)]
            g.profile(q,y-depth*.000063,y+.007+depth*.000026,ink)
            depth+=1



def _skyline(g, dark, stone, edge, ridge):
    # Relative positions on the stone panel. This is a silhouette study,
    # not a transcription of small inscriptions or an invented window grid.
    def xx(x):
        return (x-611.)*.006625
    def zz(x,y):
        return 2.423-(y-119.-.014*x)*.00663
    def shape(path,front,back,material,low=.541):
        g.band([(xx(x),low,zz(x,y)) for x,y in path],-front,-back,material)
    def line(path,front,back,material,h=.014):
        g.band([(xx(x),zz(x,y)-h,zz(x,y)) for x,y in path],-front,-back,material)

    # Behind the low wall, the irregular profiles of a canopy and two hills.
    shape([(61,288),(126,288),(155,288),(234,290),(290,295),
           (320,295),(327,304),(344,303),(363,294),(407,290),
           (462,313),(472,291),(481,288),(494,308),(506,307),
           (524,315),(551,308),(567,297),(581,291),(603,300),
           (618,312),(632,306),(656,289),(665,284),(671,289),
           (687,295),(705,310),(726,310),(747,303),(844,303),
           (884,294),(909,301),(924,324),(965,326),(1028,335),
           (1047,351),(1061,323),(1070,320),(1078,307),(1086,321),
           (1098,312),(1105,322),(1115,321),(1124,335),(1131,332),
           (1140,345),(1145,373)],.147,.116,dark)
    shape([(321,265),(332,257),(339,262),(343,253),(353,249),
           (375,252),(381,248),(394,254),(404,251),(410,256),
           (417,258),(424,266),(425,272),(426,282),(430,290),
           (438,285),(450,294),(462,302)],.158,.140,stone)
    shape([(66,290),(70,287),(120,290),(224,292),(319,297),
           (347,302),(359,337)],.163,.138,stone)
    line([(61,286),(156,288),(231,289),(343,297)],.168,.144,edge,.022)
    # Pagoda rising above the left retaining wall.
    shape([(122,275),(129,273),(138,264),(146,247),
           (153,260),(165,273),(174,277)],.176,.138,stone)
    for y in (274,282,291,300):
        line([(121,y),(146,y+2),(174,y)],.186,.170,edge,.012)
    shape([(211,332),(235,329),(244,321),(264,320),(281,309),
           (296,320),(321,331),(337,324),(348,319),(375,334)],
          .183,.152,ridge)
    line([(258,318),(284,304),(320,327)],.188,.161,stone,.018)

    # Arched viaduct and larger span. The reveal is a genuine change of depth.
    def arches(left,right,top,base,count,rise,post):
        width=(right-left)/count
        for i in range(count):
            a = left+i*width
            b = a+width
            p = [(xx(a),zz(a,base),zz(a,top))]
            for j in range(19):
                phi = math.pi*j/18.
                x = a+post+(width-2.*post)*(.5-.5*math.cos(phi))
                p.append((xx(x),zz(x,base-rise*math.sin(phi)),zz(x,top)))
            p.append((xx(b),zz(b,base),zz(b,top)))
            g.band(p,-.189,-.142,stone)
        line([(left-3,top-4),(right+3,top-4)],.195,.144,edge,.024)
    arches(478,712,326,362,5,28,3.3)
    arches(934,1056,332,375,1,32,10.)
    line([(1057,357),(1145,374)],.184,.140,stone,.037)
    # The broad eaves to the right of centre.
    shape([(745,307),(766,295),(792,294),(921,296),(934,302),
           (943,309),(946,366)],.183,.151,ridge)
    line([(731,301),(748,299),(769,282),(796,282),(916,286),
          (944,298),(952,300)],.198,.140,stone,.051)
    line([(731,301),(748,299),(769,282),(796,282),(916,286),
          (944,298),(952,300)],.201,.188,edge,.012)
    line([(740,309),(953,312)],.198,.165,edge,.013)
    line([(742,329),(946,332)],.195,.162,stone,.027)
    line([(752,351),(942,355)],.196,.171,stone,.012)
    # Relief at the foot of the plaque.
    shape([(61,357),(85,351),(97,342),(119,347),(131,345),
           (144,335),(173,347),(193,347),(218,342),(246,351),
           (272,346),(301,352),(326,341),(358,340),(381,353),
           (414,352),(435,365),(478,366),(507,358),(519,367),
           (558,357),(583,371),(625,369),(653,362),(662,368),
           (690,366),(701,337),(721,324),(736,328),(759,351),
           (784,350),(798,358),(850,368),(873,360),(894,372),
           (923,365),(944,356),(973,361),(991,377),(1024,373),
           (1057,360),(1113,378),(1141,380)],.204,.139,stone,.537)
    for path in [[(77,368),(114,350),(142,360),(163,344),(211,355),
                  (240,354),(292,371),(320,351),(363,350),(414,369)],
                 [(669,377),(707,365),(715,346),(749,352),(772,369),
                  (815,373),(836,381),(890,373),(902,383),(941,365),(971,368)]]:
        line(path,.212,.191,edge,.018)


def _monument(result):
    col = bpy.data.collections['滴水壁']
    base = _source(col,'弧形石壁与跌水槽')
    pts = list(_verts(base,'滴水壁·湿石'))
    center = .5*(min(p.x for p in pts)+max(p.x for p in pts))
    nose = min(p.y for p in pts if abs(p.x-center)<.005)
    q = min((v for v in pts if 3.6<v.x-center<4.2),key=lambda v:v.y)
    drop = nose-q.y
    radius = ((q.x-center)**2+drop**2)/(2.*drop)
    if not (21.9 < radius < 22.6 and abs(max(p.z for p in pts)-3.112)<.05):
        raise RuntimeError('滴水壁几何已变，需复核曲率')
    origin = (center,nose,0.)
    beige = _mat("碑面·浅石",(.424,.366,.284),.745)
    side = _mat("条石·立缝",(.149,.128,.110),.91)
    cap = [_mat("条石·压顶"+str(i+1),rgb,.8) for i,rgb in enumerate([
        (.277,.233,.186),(.300,.256,.215),(.246,.217,.194)])]
    wet = _mat("条石·水迹",(.157,.133,.108),.46)
    ink = _mat("碑题·阴刻墨色",(.034,.031,.028),.76)
    dark = _mat("浮雕·深处",(.041,.055,.059),.61)
    stone = _mat("浮雕·青石",(.072,.084,.088),.64)
    edge = _mat("浮雕·石棱",(.105,.119,.120),.57)
    ridge = _mat("浮雕·暗面",(.056,.067,.071),.63)
    g = _Mesh(radius)
    g.box(-3.802,3.802,-.107,.12,.354,2.497,side)
    g.box(-3.754,3.754,-.122,-.089,.528,2.425,beige)
    g.box(-3.910,3.910,-.139,.062,.291,.504,cap[2])
    g.box(-3.932,3.932,-.185,.061,.481,.535,cap[0])
    for sign in (-1,1):
        x=sign*3.848
        g.box(x-.079,x+.079,-.132,.094,.542,2.513,cap[0])
    g.box(-4.032,4.032,-.202,.128,2.402,3.176,side)
    joints = [-4.026,-3.194,-2.073,-.942,.191,1.319,2.417,3.371,4.026]
    for i,(a,b) in enumerate(zip(joints,joints[1:])):
        g.box(a+.006,b-.006,-.224,.133,2.423,3.215,cap[(0,2,0,1,0,1,2,1)[i]])
    for x,s in [(-3.21,.105),(-2.099,.055),(-1.203,.029),
                (-.914,.071),(.174,.034),(.942,.032),
                (1.99,.047),(2.57,.077),(3.578,.036)]:
        g.profile([(x-s,3.204),(x+s,3.204),(x+.36*s,2.738),
                   (x-.2*s,2.521),(x-.58*s,2.864)],-.226,-.213,wet)
    g.emit("滴水壁·校史纪念碑与压顶",col,origin,base.parent,result,
           "沿原石壁圆弧附加中央碑面及块石压顶。比例按外观估算，保留原池体。")
    g = _Mesh(radius)
    _skyline(g,dark,stone,edge,ridge)
    g.emit("滴水壁·塔树桥楼浅浮雕",col,origin,base.parent,result,
           "依据正面所见恢复塔、树、桥、山和楼的轮廓，浮雕厚度为估值。")
    g = _Mesh(radius)
    _title(g,ink)
    g.emit("滴水壁·校史纪念碑竖题",col,origin,base.parent,result,
           "仅绘制可辨认的五字竖题，保留正文空白。")
    result['monument'] = dict(anchor=[round(x,5) for x in origin],
        radius=round(radius,4), width=7.508, title="校史纪念碑",
        body_text=False, original=base.name)


def _entry_parts(col):
    """Identify only the original flat roof, roof bars and stair blocks."""
    porch=_source(col,'露台 · 飘窗与遮阳板')
    front=_source(col,'门扇与拉手')
    m=porch.data
    names=['推窗·水蓝','铝合金','踏步·花岗岩','细石压条']
    slots=[s.name for s in porch.material_slots]
    drop={i for i,f in enumerate(m.polygons) if slots[f.material_index] in names}
    counts=[sum(1 for i in drop if slots[m.polygons[i].material_index]==k)
            for k in names]
    orig=list(_verts(front))
    xc=(min(p.x for p in orig)+max(p.x for p in orig))*.5
    yd=min(p.y for p in orig)
    sill=max(p.z for p in _verts(front,'石灰岩·浅米'))
    if (counts!=[6,60,18,18] or len(m.polygons)!=1728
            or m.has_custom_normals or m.shape_keys or m.color_attributes
            or not (.149<sill<.166)):
        raise RuntimeError("原入口网格已更新，需复核 " + col.name)
    ids={v for i in drop for v in m.polygons[i].vertices}
    for i in ids:
        v=porch.matrix_world @ m.vertices[i].co
        if not (abs(v.x-xc)<4.01 and -2.84<v.y-yd<.59 and .02<v.z<3.83):
            raise RuntimeError("待替换构件超出旧入口范围 " + col.name)
    return dict(col=col,porch=porch,front=front,drop=drop,sill=sill,
                origin=(xc,yd,0.),side='西栋' if xc<0. else '东栋')


def _facade_copy(site):
    """Preserve the other faces, material links, split shading and metric UVs.
    Keep the original datablock so the edit is locally reversible.
    """
    ob=site['porch']
    m=ob.data
    kept=[f for f in m.polygons if f.index not in site['drop']]
    ids=sorted({i for f in kept for i in f.vertices})
    remap={i:j for j,i in enumerate(ids)}
    new=bpy.data.meshes.new(_PREFIX+site['side']+'·原立面保留部分')
    new.from_pydata([m.vertices[i].co.copy() for i in ids],[],
                    [tuple(remap[i] for i in f.vertices) for f in kept])
    for mat in m.materials:
        new.materials.append(mat)
    new.polygons.foreach_set('material_index',[f.material_index for f in kept])
    new.polygons.foreach_set('use_smooth',[f.use_smooth for f in kept])
    for src in m.uv_layers:
        target=new.uv_layers.new(name=src.name,do_init=False)
        values=[v for f in kept for i in f.loop_indices for v in src.uv[i].vector]
        target.uv.foreach_set('vector',values)
        target.active_render=src.active_render
    new.update()
    if new.validate(verbose=False) or len(new.polygons)!=1626:
        raise RuntimeError("原立面复制失败 " + site['side'])
    new[_TAG]=_VERSION
    m.use_fake_user=True
    ob["J2_original_mesh"]=m.name
    ob.data=new
    door=site['front']
    door["J2_original_basis"]=[v for row in door.matrix_basis for v in row]
    delta=.854-site['sill']
    # Do not edit the shared door mesh. Align each threshold to the landing.
    door.matrix_world = Matrix.Translation((0.,0.,delta)) @ door.matrix_world
    return dict(original=m.name,kept=len(kept),replaced=len(site['drop']),
                door=door.name,threshold_shift=round(delta,5))


def _awning(g, west, materials):
    ivory,shade,seam,frame,bracket=materials
    width=7.22
    x0=-width/2.
    x1=width/2.
    front=-2.08 if west else -1.79
    back=.435
    low=3.812 if west else 3.665
    high=4.495
    def z(y):
        return low+(high-low)*(y-front)/(back-front)
    # Six sewn panels and narrow under-ribs. The width follows the projected
    # lip. Height and rear return blend into the existing balcony opening.
    for i in range(6):
        a=x0+i*width/6
        b=a+width/6
        g.span(a+.002,b-.002,[(front,low-.045),(back,high-.045),
                              (back,high),(front,low)],ivory if i%2 else shade)
    for i in range(7):
        x=x0+i*width/6
        g.span(x-.014,x+.014,[(front-.004,low-.053),(back,high-.053),
                              (back,high+.008),(front-.004,low+.008)],seam)
        g.rod((x,front+.022,low-.075),(x,back-.084,high-.099),.032,frame)
    g.rod((x0,front,low-.033),(x1,front,low-.033),.036,frame,12)
    # The soft scalloped valance is continuous across the entire width.
    flap=[]
    for i in range(301):
        u=i/300.
        flap.append((x0+width*u,low-.112-.057*math.sin(math.pi*30*u)**2,low-.009))
    g.band(flap,front-.026,front+.006,ivory)
    for sign in (-1,1):
        x=sign*width/2
        g.span(x-.023,x+.023,[(front,low),(back,high),
                              (back,low-.047),(front,low-.099)],ivory)
        q=[]
        for i in range(121):
            t=i/120.
            q.append((front+(back-front)*t,low-.110-.035*math.sin(12*math.pi*t)**2))
        g.span(x-.019,x+.019,q+[(back,low-.038),(front,low-.061)],shade)
        # End bracing and the triangular under-frame visible from the side.
        x=sign*3.429
        g.rod((x,front+.116,z(front+.116)-.094),(x,.157,3.537),.030,bracket)
        g.rod((x,.152,3.530),(x,.152,z(.152)-.043),.030,bracket)
    g.box(x0+.013,x1-.013,.282,.536,4.314,4.478,frame)
    return dict(width=width,front=front,rear=back,low=low,high=high)


def _rails(g,a,b,top,metal):
    v=Vector(b)-Vector(a)
    n=max(1,round(v.length/.124))
    g.rod(tuple(Vector(a)+Vector((0,0,top))),
          tuple(Vector(b)+Vector((0,0,top))),.033,metal)
    g.rod(tuple(Vector(a)+Vector((0,0,top-.155))),
          tuple(Vector(b)+Vector((0,0,top-.155))),.018,metal)
    for i in range(n+1):
        x,y,z=Vector(a)+v*(i/n)
        w=.032 if i in (0,n) or i%10==0 else .010
        g.box(x-w,x+w,y-w,y+w,z-.023,z+top-.006,metal)


def _entry_steps(g,west,palette):
    sand,cap,stone,trim,paint,metal=palette
    # A shallow apron and five full risers. The first landing is shared
    # with a lateral ramp only at the west building.
    y0=-1.777
    rise=.147
    start=.119
    tread=.288
    left=-2.083 if west else -2.821
    right=3.313
    g.box(-3.493 if west else -3.113,3.421,y0-.331,.345,-.127,start,stone)
    stair=[(y0,start-.061)]
    for i in range(5):
        y=y0+i*tread
        h=start+rise*(i+1)
        end=.377 if i==4 else y+tread
        stair.extend([(y,h-.029),(end,h-.029)])
        # Clear the pre-existing door sill to avoid two coplanar top faces.
        g.box(left-.006,right+.006,y-.029,-.034 if i==4 else end-.002,h-.036,h,cap)
        if i==4:
            g.box(left,right,-.034,.367,h-.038,h-.009,cap)
        g.rod((left-.004,y-.032,h-.018),(right+.004,y-.032,h-.018),
              .0175,trim,12)
        for j in range(1,7):
            x=left+(right-left)*(j+.47*(i%2))/7
            g.box(x-.002,x+.002,y-.001,y+.002,h-.143,h-.031,paint)
    stair.append((.377,start-.061))
    g.span(left,right,stair,stone,fan=True)
    # A stone surround closes the old generic balcony opening behind the door.
    g.box(-3.435,3.435,.236,1.425,.041,4.476,paint)
    for side in (-1,1):
        x=3.037*side
        for j in range(11):
            base=.101+.388*j
            g.box(x-.397,x+.397,.202,.258,base,base+.382,sand)
        g.box(x-.413,x+.413,.183,.264,4.362,4.465,cap)
        g.box(3.293*side-.115,3.293*side+.115,-.123,.224,.036,4.387,sand)
    g.box(-3.416,3.416,.114,.269,4.301,4.446,sand)
    if not west:
        # A low side return is visible beside the flight in the east view.
        g.box(-3.074,-2.827,-1.458,.328,.116,.798,sand)
        g.box(-3.091,-2.824,-1.469,.336,.788,.856,cap)
        return
    # The west ramp and its guard turn into the broad left landing.
    g.box(-3.552,left,-1.785,.345,.025,.842,sand)
    g.box(-3.566,left,-1.799,.358,.818,.854,cap)
    x0,x1=-4.781,-3.546
    ya,yb=-7.657,-1.788
    g.span(x0,x1,[(ya,-.112),(yb,-.112),(yb,.854),(ya,.088)],stone)
    g.box(x0,x1,-1.789,.345,-.091,.854,stone)
    g.span(x0-.026,x0+.098,[(ya,-.052),(yb,-.052),(yb,1.01),(ya,.251)],sand)
    g.box(x0-.026,x0+.098,yb,.32,-.071,1.01,sand)
    _rails(g,(x0+.036,ya+.03,.249),(x0+.036,yb,1.008),.724,metal)
    _rails(g,(x0+.036,yb+.038,1.008),(x0+.036,.246,1.008),.724,metal)
    _rails(g,(x1-.026,ya+.052,.099),(x1-.026,yb,.856),.783,metal)
    _rails(g,(x1+.039,yb+.028,.857),(left-.038,yb+.028,.857),.783,metal)


def _number_plate(g,ink):
    # A small hand-lettered plaque on the non-linked alternative only.
    # 第一学生公寓. The temporary message shown on the LED is omitted.
    strokes = (
        ([(19,4),(6,23)],[(16,12),(43,11)],[(29,12),(35,25)],
         [(61,3),(49,23)],[(58,12),(92,10)],[(72,12),(79,24)],
         [(16,32),(83,32),(81,48)],[(20,48),(81,48)],[(21,47),(14,65),(90,65),
         (87,83),(79,87),(72,82)],[(51,31),(51,97)],[(49,65),(30,80),(5,90)]),
        ([(4,51),(95,50)],),
        ([(16,6),(25,23)],[(44,4),(49,22)],[(80,4),(67,26)],
         [(10,25),(9,45)],[(10,28),(88,28),(86,44)],[(25,43),(70,43),(50,58)],
         [(50,57),(50,89),(43,93),(34,90)],[(4,65),(96,65)]),
        ([(22,12),(15,32),(6,47)],[(18,30),(86,30)],[(50,4),(50,89)],
         [(17,57),(83,57)],[(5,90),(95,90)]),
        ([(34,10),(21,33),(5,50)],[(62,10),(73,31),(96,49)],
         [(48,37),(34,64),(18,85),(80,79)],[(65,61),(85,94)]),
        ([(44,2),(53,12)],[(9,15),(8,33)],[(9,17),(92,17),(91,32)],
         [(25,28),(25,54)],[(25,29),(75,29),(75,54)],[(25,41),(75,41)],
         [(25,53),(75,53)],[(50,29),(50,81)],[(12,62),(12,96)],
         [(12,64),(88,64),(87,91),(77,93)],[(24,83),(69,80)],
         [(64,72),(72,87)]),
    )
    for j,letter in enumerate(strokes):
        lines=[[(x,y,6.5 if j!=1 else 8.5) for x,y in line] for line in letter]
        _letter(g,ink,lines,-.149+.103*j,2.411,.092,.099,-.124)


def _alternative(sites, colors):
    """Movable study in an unlinked collection. No dormitory is relabelled."""
    name=_PREFIX+'待核·第一学生公寓门窗'
    if bpy.data.collections.get(name):
        raise RuntimeError('备选门窗集合已存在')
    alt=bpy.data.collections.new(name)
    alt.use_fake_user=True
    alt[_TAG]=_VERSION
    alt["说明"]="按门牌正视照片复原。未确定东西楼号，未链接到场景。"
    g=_Mesh()
    beige,cap,stone,trim,joint,iron=colors
    frame=_mat("门窗·象牙白",(.692,.667,.607),.38,.14)
    glass=_mat("门窗·深灰绿玻璃",(.039,.067,.073),.19,.33)
    glass2=_mat("门窗·青灰玻璃",(.085,.139,.146),.22,.29)
    logo=_mat("门窗·绿色腰带",(.014,.089,.067),.54)
    brown=_mat("门牌·深铜",(.065,.035,.023),.46,.36)
    gold=_mat("门牌·字",(.714,.543,.274),.33,.42)
    led=_mat("屏幕·边缘灯",(.69,.042,.009),.3,.08,1.4)
    # Clear the original handle plane if instanced after choosing a building.
    g.box(-3.188,3.188,-.044,.076,.841,4.322,joint)
    holes=[(-2.732,-.360,.852,3.346),(.605,2.407,1.674,3.227)]
    # Running-bond ashlar, cropped against the jambs and lintels.
    for i in range(13):
        z0=.854+i*.277
        z1=min(4.298,z0+.271)
        for j in range(13):
            x0=-3.176-.34*(i%2)+.676*j
            x1=min(3.176,x0+.670)
            x0=max(-3.176,x0)
            if x1<=x0+.001:
                continue
            tiles=[(x0,x1,z0,z1)]
            for l,r,b,t in holes:
                parts=[]
                for a,c,d,e in tiles:
                    if c<=l or a>=r or d>=t or e<=b:
                        parts.append((a,c,d,e))
                        continue
                    parts.extend([(a,min(c,l),d,e),(max(a,r),c,d,e),
                                  (max(a,l),min(c,r),d,min(b,e)),
                                  (max(a,l),min(c,r),max(d,t),e)])
                tiles=[p for p in parts if p[1]-p[0]>.002 and p[3]-p[2]>.002]
            for a,c,d,e in tiles:
                g.box(a,c,-.064,-.042,d,e,beige if (i+j)%4 else stone)
    l,r,z0,z1=holes[0]
    for i in range(4):
        a=l+i*(r-l)*.25
        b=a+(r-l)*.25
        g.box(a+.003,b-.003,-.079,-.041,z0,z1,glass if i in (1,2) else glass2)
    for x in (l,l+.504,(l+r)*.5,r-.504,r):
        g.box(x-.009,x+.009,-.092,-.066,z0,z1,trim)
    g.box(l,r,-.093,-.074,z0,z0+.096,trim)
    g.box(l,r,-.094,-.071,2.016,2.151,logo)
    for x in ((l+r)*.5-.087,(l+r)*.5+.087):
        g.rod((x,-.179,1.646),(x,-.179,2.541),.015,trim,12)
        for z in (1.722,2.469):
            g.rod((x,-.182,z),(x,-.075,z),.014,trim,10)
    # Unlettered display with a lit border. Message changes by day.
    g.box(l-.016,r+.016,-.129,-.049,z1,z1+.442,iron)
    for z in (z1+.035,z1+.399):
        for i in range(28):
            x=l+.031+i*.083
            g.box(x,x+.052,-.135,-.128,z,z+.011,led)
    l,r,z0,z1=holes[1]
    for i in range(4):
        x=l+i*(r-l)*.25
        g.box(x+.012,x+(r-l)*.25-.012,-.062,-.041,z0,z1,
              glass if i%2 else glass2)
    for x in (l,.5*(l+r),r):
        g.box(x-.026,x+.026,-.109,-.052,z0,z1,frame)
    for x in (l+.25*(r-l),l+.75*(r-l)):
        g.box(x-.021,x+.021,-.113,-.052,z0,z0+1.059,frame)
    for z in (z0,z0+1.059,z1):
        g.box(l-.027,r+.027,-.116,-.053,z-.024,z+.024,frame)
    g.box(-.241,.458,-.122,-.057,2.193,2.477,brown)
    _number_plate(g,gold)
    info=dict(objects=[],vertices=0,faces=0)
    ob=g.emit("备选·门左窗右与一公寓牌",alt,(0.,0.,0.),None,info,
              "第一学生公寓门牌只用于备选。门左、窗右。LED仅示边框。")
    ob["归属"]="楼号与东西方位待核"
    info.update(collection=alt.name,linked=False,
                anchors={site['side']:[round(v,5)for v in site['origin']]for site in sites})
    return info


def _dorms(result,sites):
    colors=(_mat("入口·浅砂岩",(.505,.443,.357),.77),
            _mat("入口·花岗石面",(.530,.471,.390),.55),
            _mat("入口·立板",(.427,.381,.313),.7),
            _mat("入口·压条",(.573,.532,.467),.38,.27),
            _mat("入口·石缝",(.165,.148,.125),.81),
            _mat("坡道·深色铁栏",(.037,.042,.045),.43,.49))
    cloth=(_mat("雨篷·暖灰布",(.606,.565,.478),.82),
           _mat("雨篷·分幅",(.569,.533,.461),.85),
           _mat("雨篷·滚边",(.676,.629,.556),.75),
           _mat("雨篷·浅色横梁",(.623,.609,.552),.47,.23),
           _mat("雨篷·托架",(.198,.179,.147),.46,.42))
    result['dormitories']={}
    for site in sites:
        side=site['side']
        west=side=='西栋'
        record=_facade_copy(site)
        g=_Mesh()
        record['awning']=_awning(g,west,cloth)
        col=site['col']
        source=site['porch']
        origin=site['origin']
        canopy=g.emit("公寓"+side+"·斜篷与波边",col,origin,source.parent,result,
             "篷口宽按多帧投影取近似值，保留原楼轴线。波边数量与材质按近照估算。")
        g=_Mesh()
        _entry_steps(g,west,colors)
        entry=g.emit("公寓"+side+("·石阶与坡道" if west else "·石阶与侧台"),
             col,origin,source.parent,result,
             "台阶与原门槛对齐。楼号不作交换，五级踏步和坡道下端为推定。")
        # The original balcony is also used outside a few interior windows.
        # Include the same new exterior pieces there to prevent missing roofs.
        for c in source.users_collection:
            if c.name!=col.name and c.name.startswith('窗外 '):
                c.objects.link(canopy)
                c.objects.link(entry)
        record.update(collection=col.name,landing=.854,risers=5,ramp=west,
                      anchor=[round(v,5) for v in origin])
        result['dormitories'][side]=record
    result['optional']=_alternative(sites,colors)


def apply():
    """Add photo-checked exterior details. Caller owns saving the scene."""
    done = sorted(o.name for o in bpy.context.scene.objects if o.get(_TAG)==_VERSION)
    if done:
        if len(done)!=7:
            raise RuntimeError("局部入口已存在，需在未改动的原模型上执行")
        return {"already_applied":True,"objects":done}
    result=dict(objects=[],vertices=0,faces=0)
    sites=[_entry_parts(bpy.data.collections[n])
           for n in ('第一学生公寓','第二学生公寓')]
    if {s['side'] for s in sites}!={'东栋','西栋'}:
        raise RuntimeError("公寓入口方位不明确")
    _monument(result)
    _dorms(result,sites)
    return result
