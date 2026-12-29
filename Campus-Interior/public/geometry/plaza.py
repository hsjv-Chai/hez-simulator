# SPDX-License-Identifier: GPL-3.0-or-later
"""Local exterior refinements at the bell court. Run apply() in scene 01.

The two lawn patches, their top surface and the existing cast are the
registration references. Poses are studies of sculptures. No portrait,
lettering, image data or external data dependencies are embedded.
"""
import math

import bpy
from mathutils import Matrix, Vector

SIN, COS, TAU = math.sin, math.cos, math.tau
PFX = "J1·"
CAST = "立像与礼帽 · 姿态概形"
GRASS = "花坛 · 地被"
COL = "赤子广场 · 校友雕塑（推定）"
DARK = "铜像 · 衣纹阴刻"
BRONZE = "铜像 · 深色包浆"
MID = "铜像 · 青灰氧化"
EDGE = "铜像 · 高光边"
GRIT = "刻石·米灰"
STONE = "天然毛石"
CAP = "石灰岩·浅米"
SAND = "砂岩·米色"
BRASS = PFX + "浅金拉丝"
OXIDE = PFX + "黄铜切面"


def _material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    if name not in (BRASS, OXIDE):
        raise KeyError("Missing material " + name)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    col = (.53, .384, .193, 1) if name == BRASS else (.283, .194, .082, 1)
    mat.diffuse_color = col
    shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = col
    shader.inputs['Metallic'].default_value = .73
    shader.inputs['Roughness'].default_value = .37
    return mat


def _basis(x, y, z, degrees):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(degrees), 4, 'Z')


def _link(obj, col, parent, world):
    if obj.name not in col.objects:
        col.objects.link(obj)
    obj.parent = parent
    if parent is not None:
        obj.matrix_parent_inverse = parent.matrix_world.inverted_safe()
    obj.matrix_world = world
    return obj


def _project_uv(mesh,world):
    # Match the donor's metre-based texture coordinates on each face.
    layer=mesh.uv_layers.new(name="公制投影",do_init=False)
    z=Vector((0,0,1))
    rotation=world.to_3x3().inverted().transposed()
    verts=[world @ p.co for p in mesh.vertices]
    values=[]
    for face in mesh.polygons:
        n=(rotation @ face.normal).normalized()
        u=z.cross(n).normalized() if abs(n.z)<.99999 else Vector((1,0,0))
        v=n.cross(u).normalized()
        for j in face.vertices:
            values.extend((u.dot(verts[j]),v.dot(verts[j])))
    layer.data.foreach_set("uv",values)
    mesh.update()


class _Mesh:
    """Accumulate closed solids, with explicit material slots and normals."""

    def __init__(self):
        self.verts, self.faces, self.slots, self.smooth, self.indices = [], [], [], [], []
        self.frame = Matrix.Identity(4)

    def _face(self, f, material, smooth):
        if material not in self.slots:
            self.slots.append(material)
        self.indices.append(self.slots.index(material))
        self.faces.append(tuple(f))
        self.smooth.append(smooth)

    def skin(self, rows, material, smooth=True):
        n = len(rows[0])
        start = len(self.verts)
        for row in rows:
            self.verts.extend(tuple(self.frame @ Vector(v)) for v in row)
        self._face(reversed(range(start, start + n)), material, False)
        for k in range(len(rows) - 1):
            p = start + n*k
            for i in range(n):
                j = (i + 1) % n
                self._face((p+i, p+j, p+j+n, p+i+n), material, smooth)
        top = start + n*(len(rows) - 1)
        self._face(range(top, top+n), material, False)

    def box(self, center, size, mat):
        x, y, z = center
        a, b, c = (v*.5 for v in size)
        self.skin([[(x-a,y-b,h), (x+a,y-b,h), (x+a,y+b,h), (x-a,y+b,h)]
                   for h in (z-c, z+c)], mat, False)

    def stone(self, center, size, mat, bevel=.017, irregularity=.05, phase=0.):
        x, y, z = center
        a, b, c = (v*.5 for v in size)
        shape = [(-.86,-1), (.78,-1), (1,-.77), (1,.72),
                 (.8,1), (-.81,1), (-1,.82), (-1,-.75)]
        rx, ry = 1-bevel/a, 1-bevel/b
        levels = [(-c,rx,ry), (-c+bevel,1,1), (c-bevel,1,1), (c,rx,ry)]
        rings = []
        for k, (h, sx, sy) in enumerate(levels):
            drift = irregularity * (1 if k > 1 else -.65)
            rings.append([(x + a*sx*(u + drift*SIN(i*4+phase)),
                           y + b*sy*(v + drift*COS(i*7+phase)), z+h)
                          for i,(u,v) in enumerate(shape)])
        self.skin(rings, mat, False)

    def profile(self, levels, mat, seg=20, folds=0.):
        rows = []
        for j,(x,y,z,a,b) in enumerate(levels):
            ring = []
            for i in range(seg):
                t = i*TAU/seg
                k = 1 + folds*(SIN(5*t+j*.24) + .6*COS(7*t-j*.2))
                ring.append((x+a*k*COS(t), y+b*k*SIN(t), z))
            rows.append(ring)
        self.skin(rows,mat)

    def tube(self, rows, mat, seg=10, rib=0.):
        pts = [Vector(r[:3]) for r in rows]
        side = Vector((1,0,0))
        rings = []
        for j,row in enumerate(rows):
            d = (pts[min(len(pts)-1,j+1)] - pts[max(0,j-1)]).normalized()
            if abs(side.dot(d)) > .97:
                side = Vector((0,0,1)) if abs(d.z) < .8 else Vector((0,1,0))
            side = (side - d*side.dot(d)).normalized()
            up = d.cross(side).normalized()
            a,b = row[3],row[-1]
            ring=[]
            for i in range(seg):
                t = TAU*i/seg
                k = 1. + rib*SIN(t*5+j*.72)
                ring.append(pts[j] + (side*(a*COS(t)) + up*(b*SIN(t)))*k)
            rings.append(ring)
        self.skin(rings,mat)

    def slab(self, points, z0, z1, mat):
        self.skin([[(x,y,z) for x,y in points] for z in (z0,z1)],mat,False)

    def line(self, points, radius, mat, seg=8):
        self.tube([(*p,radius) for p in points],mat,seg)

    def write(self, name, col, parent, world):
        name = PFX + name
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        for slot in self.slots:
            mesh.materials.append(_material(slot))
        mesh.polygons.foreach_set("material_index", self.indices)
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        mesh.update()
        if mesh.validate(verbose=False, clean_customdata=False):
            raise RuntimeError("Invalid geometry in " + name)
        if any(t in self.slots for t in (GRIT,STONE,SAND)):
            _project_uv(mesh,world)
        ob = bpy.data.objects.new(name, mesh)
        return _link(ob, col, parent, world)


def _seal_cast(mesh, world):
    # In this source casting the two thin lapels are single faces and the
    # engraved tubes have open ends. Keep the outward contours unaltered.
    pts = [tuple(v.co) for v in mesh.vertices]
    faces, mats, shading, edges = [], [], [], {}
    for face in mesh.polygons:
        loop = list(face.vertices)
        # Both lapel surfaces face toward the front of the jacket.
        if min(loop) in (1462, 1547) and face.normal.y > 0.:
            loop.reverse()
        faces.append(loop)
        mats.append(face.material_index)
        shading.append(face.use_smooth)
        for i, j in zip(loop, loop[1:]+loop[:1]):
            if (j, i) in edges:
                del edges[j, i]
            else:
                edges[i, j] = face.material_index
    nxt = {a:b for a,b in edges}
    if len(nxt) != 1778 or len(nxt) != len(edges):
        raise RuntimeError("The source casting's border loops have changed")
    while nxt:
        first = next(iter(nxt))
        mat = edges[first, nxt[first]]
        ring = []
        p = first
        while p in nxt:
            ring.append(p)
            p = nxt.pop(p)
        if p != first:
            raise RuntimeError("Unpaired edge in the casting")
        if min(ring) in (1462,1547):
            back = list(range(len(pts),len(pts)+len(ring)))
            pts.extend((pts[k][0],pts[k][1]+.0035,pts[k][2]) for k in ring)
            for j in range(len(ring)):
                h = (j+1)%len(ring)
                faces.append((ring[h],ring[j],back[j],back[h]))
                mats.append(mat)
                shading.append(False)
            ring = back
        faces.append(ring[::-1])
        mats.append(mat)
        shading.append(False)
    mesh.clear_geometry()
    mesh.from_pydata(pts, [], faces)
    mesh.polygons.foreach_set("material_index",mats)
    mesh.polygons.foreach_set("use_smooth",shading)
    mesh.update()
    if mesh.validate(verbose=False,clean_customdata=False):
        raise RuntimeError("Invalid casting return")
    _project_uv(mesh, world)


def _coat(study, col):
    """Keep the existing casting and its original pose as a reversible source.

    The detached hat brim, crown and forearm drapery already exist in this
    version. Their connected islands carry the same coordinate frame as the
    cast. A bounded reshape keeps the fingers in contact with the hat.
    """
    mesh = study.data
    if len(mesh.vertices) != 5104 or len(mesh.polygons) != 4068:
        return None
    world = study.matrix_world.copy()
    inverse = world.inverted_safe()
    # Reject a mesh with reordered or replaced islands, even at the same count.
    anchors = [(2465,(33.187,144.616,1.497)), (3407,(33.171,144.564,1.564)),
               (3619,(33.117,144.686,1.271))]
    if any((world @ mesh.vertices[i].co - Vector(p)).length > .005 for i,p in anchors):
        return None
    replica = study.copy()
    replica.data = mesh.copy()
    replica.name = replica.data.name = PFX + "持帽立像 · 搭臂外套与礼帽"
    _link(replica, col, study.parent, world)
    v = replica.data.vertices
    # A slightly flared brim around an indented crown, keeping its metallic rim.
    for i in range(2465,3619):
        p = world @ v[i].co
        x, y, z = p.x-33.187, p.y-144.616, p.z-1.676
        u = x*.973 - y*.231
        w = x*.231 + y*.973
        if i < 3407:
            p.x += .047*u
            p.y -= .012*u + .011*(u/.18)**2
            p.z += .038*min(z, .0)
        else:
            p.y += .031*math.exp(-((u/.071)**2 + (z/.035)**2))*max(0.,-w/.07)
        v[i].co = inverse @ p
    # The material drops into an asymmetric, folded point below the bent arm.
    for i in range(3619,3919):
        p = world @ v[i].co
        t = max(0., min(1., (1.834-p.z)/.59))
        p.z -= t*t*(.031+.084*math.exp(-((p.x-32.913)/.069)**2))
        p.x -= .037*t*t
        p.y += t*(.014*SIN((p.x-32.91)*57) - .018)
        v[i].co = inverse @ p
    replica.data.update()
    _seal_cast(replica.data,world)
    study.hide_render = study.hide_viewport = True
    replica["原件"] = study.name
    replica["校核范围"] = "保留原位置、面部和碑石，仅收放帽檐、帽冠凹处和搭臂衣摆。"
    return replica


def _reader_stone():
    m = _Mesh()
    # Shallow footstone, rough seated rock and stepped back. The top stone
    # projects over the recessed neck, as seen from the west.
    m.stone((.01, -.309, .019), (.884, 1.174, .056), STONE, .008, .095, .52)
    m.stone((-.025, .018, .175), (.748, .516, .321), DARK, .052, .12, .15)
    m.stone((-.024, -.026, .356), (.824, .56, .255), BRONZE, .06, .13, .9)
    m.stone((-.205, .397, .159), (1.16, .493, .342), STONE, .038, .054)
    m.stone((-.196, .41, .485), (1.222, .46, .375), GRIT, .034, .052, .31)
    m.stone((-.147, .416, .754), (1.093, .418, .238), STONE, .025, .086, 1.9)
    m.stone((-.025, .436, 1.053), (.765, .386, .421), GRIT, .034, .048, .71)
    m.stone((-.156, .438, 1.326), (1.055, .512, .179), STONE, .027, .047, .11)
    m.stone((-.132, .425, 1.536), (.987, .455, .292), GRIT, .033, .064, 2.7)
    # Oblique cut of the upper stone. No carved names or invented inscriptions.
    m.stone((.318,.322,1.145), (.274,.34,.694), STONE, .054, .121)
    return m


def _reader():
    m = _Mesh()
    # Jacket body with a forward lean, high collar and low-relief placket.
    m.profile([(0,.015,.447,.117,.08), (0,.006,.481,.188,.152),
               (0,-.016,.542,.214,.161), (0,-.023,.604,.222,.169),
               (0,-.024,.665,.196,.14), (.002,-.015,.761,.185,.141),
               (.006,-.019,.863,.203,.147), (.009,-.028,.954,.232,.154),
               (.012,-.031,1.039,.247,.149), (.014,-.027,1.098,.231,.139),
               (.018,-.027,1.139,.156,.114),(.019,-.042,1.157,.087,.075)],
              BRONZE, 28, .021)
    m.profile([(.016,-.054,1.111,.095,.084),(.024,-.066,1.165,.078,.079),
               (.028,-.076,1.24,.067,.067)], BRONZE)
    m.profile([(.019,-.062,1.115,.108,.105),(.022,-.07,1.126,.111,.101),
               (.024,-.069,1.179,.096,.09),(.024,-.069,1.182,.092,.082)], MID)
    m.line([(.015,-.169,1.17),(.013,-.174,1.119),(.007,-.188,1.033),
            (.004,-.177,.928),(.001,-.166,.848),(-.006,-.156,.757)], .007, DARK)
    for z,y in [(1.119,-.172),(1.03,-.186),(.939,-.177),(.853,-.166)]:
        m.profile([(.015,y,z-.01,.005,.005),(.015,y-.003,z,.011,.009),
                   (.015,y,z+.01,.006,.005)],EDGE,10)
    # Deliberately plain face, without guessed eyes, lettering or spectacles.
    m.profile([(.038,-.137,1.179,.031,.037),(.035,-.125,1.199,.063,.066),
               (.032,-.116,1.246,.089,.098),(.031,-.105,1.303,.104,.115),
               (.03,-.097,1.365,.105,.116),(.027,-.091,1.402,.087,.092),
               (.025,-.092,1.423,.051,.058)],BRONZE,24)
    m.profile([(.019,-.05,1.273,.087,.083),(.02,-.059,1.325,.112,.093),
               (.024,-.087,1.371,.115,.128),(.022,-.086,1.408,.099,.114),
               (.019,-.085,1.43,.081,.091),(.016,-.085,1.445,.046,.058),
               (.013,-.084,1.449,.018,.025)],DARK,24,.035)
    # The right thigh passes over the planted opposite leg. Preserve the
    # daylight below the raised shoe in the side view from the bell.
    m.tube([(.114,-.025,.537,.112,.101),(.119,-.152,.551,.12,.109),
            (.108,-.283,.569,.116,.108),(.104,-.39,.565,.099,.102),
            (.104,-.446,.557,.093,.089),(.094,-.475,.473,.088,.092),
            (.072,-.499,.372,.089,.08),(.054,-.514,.25,.081,.073),
            (.049,-.52,.198,.085,.079),(.042,-.527,.153,.078,.072),
            (.04,-.537,.129,.074,.072)],BRONZE,18,.043)
    m.tube([(-.116,-.029,.545,.113,.109),(-.119,-.177,.593,.12,.117),
            (-.081,-.293,.659,.117,.122),(-.027,-.396,.698,.107,.12),
            (.013,-.44,.71,.105,.109),(.061,-.466,.681,.102,.099),
            (.122,-.51,.59,.083,.083),(.20,-.579,.476,.089,.082),
            (.261,-.617,.38,.085,.079),(.278,-.637,.337,.082,.078),
            (.301,-.652,.314,.084,.076)],MID,20,.038)
    # Fabric seams follow the turn of the crossed leg.
    m.line([(-.175,-.228,.663),(-.153,-.321,.717),(-.077,-.457,.744),
            (.005,-.538,.687),(.073,-.567,.608),(.143,-.62,.502),
            (.229,-.676,.395),(.257,-.694,.349)], .0055,DARK)
    m.line([(-.01,-.483,.407),(-.016,-.506,.291),(-.028,-.524,.205),
            (-.03,-.533,.165)],.005,DARK)
    m.profile([(.044,-.603,.045,.069,.151),(.044,-.604,.068,.078,.162),
               (.042,-.596,.094,.076,.158),(.035,-.561,.143,.071,.113),
               (.037,-.532,.167,.062,.083)],DARK,20)
    m.profile([(.044,-.61,.045,.073,.155),(.044,-.61,.057,.078,.161),
               (.044,-.61,.069,.077,.159)],MID,20)
    m.tube([(.274,-.634,.346,.067,.061),(.31,-.653,.299,.069,.074),
            (.333,-.693,.257,.067,.076),(.359,-.769,.247,.07,.059),
            (.376,-.854,.268,.067,.045),(.376,-.882,.277,.043,.034)], DARK,18)
    m.tube([(.324,-.634,.234,.067,.018),(.35,-.701,.204,.069,.016),
            (.381,-.798,.208,.071,.016),(.395,-.877,.24,.058,.013)],
           MID,16)
    # Bent sleeves and creases. Fingers remain in contact with the book
    # and knee instead of holding an unsupported prop.
    m.tube([(-.142,-.019,1.052,.075),(-.2,-.035,1.022,.092),
            (-.236,-.083,.907,.083),(-.243,-.122,.848,.08),
            (-.235,-.147,.803,.083),(-.22,-.185,.79,.081),
            (-.172,-.256,.803,.068),(-.111,-.323,.827,.064),
            (-.062,-.366,.839,.058),(-.031,-.382,.852,.053)], MID,18,.065)
    m.tube([(.166,-.018,1.066,.072),(.22,-.037,1.019,.088),
            (.249,-.074,.905,.086),(.269,-.112,.815,.078),
            (.275,-.137,.772,.079),(.268,-.167,.738,.077),
            (.236,-.23,.718,.071),(.2,-.282,.716,.063),
            (.154,-.337,.734,.057),(.123,-.368,.75,.055)],BRONZE,18,.061)
    for d in (-1,1):
        m.line([(d*.087,-.127,1.125),(d*.113,-.16,1.077),
                (d*.14,-.156,.984),(d*.153,-.131,.944)],.007,MID)
    m.tube([(-.058,-.366,.858,.048),(-.019,-.395,.862,.046),
            (.024,-.419,.858,.044),(.063,-.424,.849,.038)],BRONZE,14)
    m.tube([(.146,-.351,.75,.043),(.11,-.384,.76,.049),
            (.077,-.393,.768,.037),(.045,-.419,.781,.028)],MID,14)
    for i in range(4):
        z = .833 + i*.014
        m.line([(.037,-.448,z),(.059,-.462,z+.003),(.089,-.459,z-.004),
                (.1,-.442,z-.013)],.0081,MID)
        x=.052+i*.017
        m.line([(x,-.393,.778),(x-.011,-.433,.777),
                (x-.016,-.446,.754)],.0086,BRONZE)
    # Two folded leaves with a raised edge curling back at the top.
    m.skin([[(.029,-.435,.784),(.207,-.38,.764),(.203,-.346,.764),(.027,-.407,.784)],
            [(.035,-.411,.996),(.232,-.355,.986),(.224,-.319,.986),(.031,-.374,.996)]],
           DARK, False)
    m.line([(.032,-.41,.994),(.08,-.403,1.006),(.133,-.387,1.009),
            (.204,-.363,.994),(.229,-.353,.984)],.008,EDGE)
    m.line([(.036,-.373,.995),(.024,-.381,1.014),(.018,-.401,1.013),
            (.025,-.414,.998),(.045,-.414,.992)],.008,MID)
    m.line([(.222,-.322,.987),(.228,-.33,.994),(.229,-.353,.986),
            (.214,-.371,.778)],.007,MID)
    return m


def _strut(m, x0, z0, x1, z1, width, depth, mat, y=0.):
    """Rectangular metal strip in the local screen plane."""
    dx, dz = x1-x0, z1-z0
    length = math.hypot(dx,dz)
    if length < .001:
        return
    a, b = width*.5*dz/length, -width*.5*dx/length
    h = depth*.5
    m.skin([[(x-a,y-h,z-b),(x+a,y-h,z+b),(x+a,y+h,z+b),(x-a,y+h,z-b)]
            for x,z in [(x0,z0),(x1,z1)]], mat, False)


def _edges(loop, z):
    # Horizontal scanline intersections for preserving the figure aperture.
    cuts=[]
    for (x,a),(y,b) in zip(loop,loop[1:]+loop[:1]):
        if (a<=z<b) or (b<=z<a):
            cuts.append(x+(y-x)*(z-a)/(b-a))
    return sorted(cuts)


def _gaps(loop,z,limit):
    cuts=[-limit]+_edges(loop,z)+[limit]
    return list(zip(cuts[::2],cuts[1::2]))


def _outline(m, points, width, y=-.012):
    # A thin, continuous cut edge with mitered corners, rather than a solid
    # human silhouette. Profiles are planar and contain no face geometry.
    rings=[]
    for i,(x,z) in enumerate(points):
        a=Vector((x,z))-Vector(points[i-1])
        b=Vector(points[(i+1)%len(points)])-Vector((x,z))
        a.normalize()
        b.normalize()
        d=(a+b).normalized()
        r=width*.5/max(.56,a.dot(d))
        u,v=d.y*r,-d.x*r
        rings.append([(x-u,y-.016,z-v),(x+u,y-.016,z+v),
                      (x+u,y+.016,z+v),(x-u,y+.016,z-v)])
    off=len(m.verts)
    for row in rings:
        m.verts.extend(tuple(m.frame @ Vector(p)) for p in row)
    for i in range(len(rings)):
        p=off+i*4
        q=off+((i+1)%len(rings))*4
        for j in range(4):
            k=(j+1)%4
            m._face((p+j,p+k,q+k,q+j),BRASS,False)


# Traced outlines in 100 by 200 local units. They describe apertures in
# the artwork rather than usable poses for freestanding people.
_READ = [(28,140),(33,148),(29,152),(24,152),(20,147),(17,148),
         (19,156),(20,163),(24,167),(32,167),(36,165),(40,169),
         (47,169),(52,166),(54,157),(55,154),(52,152),(52,148),
         (48,146),(50,142),(55,140),(63,133),(68,130),(76,133),
         (85,131),(82,122),(79,117),(75,115),(77,110),(74,108),
         (72,94),(73,79),(68,77),(67,65),(63,50),(67,38),(68,32),
         (64,29),(58,31),(54,37),(50,51),(45,52),(46,59),(50,64),
         (46,73),(38,74),(33,76),(31,86),(27,91),(22,94),(22,119)]
_CARRY = [(32,147),(35,150),(32,155),(31,165),(34,169),(41,171),
          (47,169),(50,162),(48,154),(50,150),(57,148),(61,145),
          (65,137),(72,126),(75,117),(69,111),(64,109),(62,101),
          (66,91),(64,82),(60,77),(56,76),(57,49),(55,24),(57,19),
          (62,13),(60,9),(52,9),(48,11),(46,21),(44,42),(43,68),
          (38,53),(37,32),(35,13),(32,10),(21,10),(18,12),(20,16),
          (26,19),(25,44),(26,71),(26,91),(30,102),(22,101),(18,104),
          (16,109),(12,111),(13,116),(16,117),(15,124),(19,126),
          (18,132),(25,129),(26,136)]
_STEP = [(31,151),(29,161),(32,166),(39,169),(45,168),(50,162),
         (48,155),(44,150),(49,143),(64,130),(78,129),(80,125),(76,121),
         (60,122),(51,127),(57,104),(66,89),(78,77),(84,72),(83,68),
         (77,65),(68,68),(45,83),(38,82),(30,64),(31,40),(26,35),
         (13,35),(13,39),(20,43),(21,69),(26,87),(28,95),(20,103),
         (20,124),(25,140),(34,145)]
_LIFT = [(37,152),(35,160),(38,166),(45,168),(50,165),(52,156),
         (49,150),(55,145),(68,148),(74,161),(79,171),(82,180),
         (86,181),(87,171),(83,159),(79,143),(73,135),(57,130),(54,118),
         (61,96),(69,80),(72,65),(69,49),(76,40),(72,38),(66,40),
         (61,45),(59,68),(48,86),(42,86),(38,64),(30,51),(29,42),
         (22,44),(21,50),(23,57),(30,69),(32,93),(28,109),(31,123),
         (27,131),(20,142),(16,161),(12,165),(14,170),(20,167),
         (24,155),(28,145),(35,143),(39,147)]


def _screen(m, shape, width, height):
    loop=[((x/100-.5)*width,z/200*height) for x,z in shape]
    w=width*.5
    a=.06
    for s in (-1,1):
        m.box((s*(w-a*.5),0,height*.5),(a,.077,height),BRASS)
    for z in (a*.5,height-a*.5):
        m.box((0,0,z),(width-2*a,.077,a),BRASS)
    _outline(m,loop,.023)
    # Preserve open space and rows of pierced metal without inventing
    # text. Thin bridges terminate at the silhouette and at the frame.
    limit=w-a+.004
    rows=29
    pitch=(height-2*a)/rows
    for j in range(rows+1):
        z=a+j*pitch
        for lo,hi in _gaps(loop,z,limit):
            _strut(m,lo,z,hi,z,.0055,.014,OXIDE,.003)
        if j==rows:
            continue
        # Vary the openings over a short repeating course, keeping clear
        # of the entire figure contour, including shallow diagonal edges.
        spans=[(x,y) for h in (z,z+.25*pitch,z+.5*pitch,z+.75*pitch,z+pitch)
                       for x,y in zip(_edges(loop,h)[::2],_edges(loop,h)[1::2])]
        xs=[-limit]
        while xs[-1] < limit-.033:
            d=.058+.013*SIN(j*1.78+len(xs)*4.63)
            xs.append(min(limit,xs[-1]+d))
        for k,(x,x1) in enumerate(zip(xs,xs[1:])):
            d=x1-x
            if any(x1>lo-.008 and x<hi+.008 for lo,hi in spans):
                continue
            shift=.12*d*SIN(j+k*3.9)
            x0=x+.16*d
            _strut(m,x0,z,x0+shift,z+pitch,.008,.016,BRASS,.002)
            u=(j*5+k*7)%11
            if u in (0,1,3,5):
                _strut(m,x0+.006,z+.001,x1-.006,z+pitch-.001,.007,.012,BRASS,-.001)
            elif u in (2,4,6,8):
                _strut(m,x1-.009,z,x1-.011,z+pitch,.007,.016,OXIDE,.002)
                _strut(m,x0+shift*.52-.001,z+pitch*.52,x1-.009,z+pitch*.52,.007,.012,BRASS,-.001)
            else:
                _strut(m,x0+shift*.7-.001,z+pitch*.7,x1-.012,z+pitch*.7,.009,.012,BRASS,-.001)
                _strut(m,x1-.012,z+pitch*.23,x1-.012,z+pitch*.7,.006,.016,BRASS,.002)


def _light_sculpture():
    # Two folded pairs of open panels. The return angles vary independently
    # of the frontal profiles. The original caption gives six silhouettes.
    m=_Mesh()
    positions=[(-.712,-.528,17,_READ),(.712,-.528,-17,_CARRY),
               (-.823,.294,-39,_STEP),(.823,.294,39,_LIFT)]
    for x,y,turn,shape in positions:
        m.frame=_basis(x,y,0.,turn)
        _screen(m,shape,1.205,2.324)
    # Outer silhouettes extend beyond the frames. The first has a trailing
    # ponytail and a bent forearm. The second reaches through the frame edge.
    run=[(-.03,.0),(-.16,.014),(-.263,.112),(-.269,.146),(-.236,.153),
         (-.168,.129),(-.129,.136),(-.052,.502),(.033,.731),(.054,.921),
         (.023,1.05),(.026,1.176),(-.048,1.131),(-.094,1.162),
         (-.157,1.4),(-.171,1.478),(-.13,1.527),(-.085,1.529),
         (-.068,1.469),(-.094,1.426),(-.036,1.29),(.064,1.442),
         (.108,1.466),(.098,1.515),(.046,1.538),(.029,1.626),(.067,1.739),
         (.14,1.76),(.203,1.727),(.287,1.716),(.315,1.678),(.22,1.654),
         (.181,1.591),(.198,1.515),(.291,1.434),(.305,1.284),
         (.259,1.082),(.283,.918),(.397,.783),(.53,.722),(.516,.657),
         (.388,.672),(.251,.738),(.187,.775),(.119,.545),(.009,.171)]
    m.frame = _basis(-1.407,.016,.0,13)
    _outline(m,run,.022,-.02)
    reach=[(-.181,.033),(-.261,.056),(-.175,.13),(-.17,.57),(-.262,.855),
           (-.216,1.08),(-.247,1.294),(-.361,1.327),(-.384,1.38),
           (-.323,1.414),(-.239,1.408),(-.218,1.492),(-.257,1.546),
           (-.234,1.665),(-.157,1.694),(-.065,1.657),(-.058,1.58),
           (-.116,1.489),(-.089,1.427),(-.013,1.373),(.146,1.312),
           (.27,1.267),(.325,1.225),(.295,1.2),(.225,1.207),
           (.114,1.222),(.002,1.219),(-.046,1.039),(-.003,.896),
           (.01,.692),(-.021,.463),(.015,.14),(.118,.091),
           (.107,.054),(-.031,.065),(-.116,.493),(-.156,.218)]
    m.frame = _basis(1.412,.022,-.026,-14)
    _outline(m,reach,.021,-.022)
    return m


def _light_plinth():
    m=_Mesh()
    # Light stone slab with narrow joints, separate inclined caption stone.
    m.box((0,0,.068),(3.85,2.47,.15),GRIT)
    for i in range(5):
        for j in range(3):
            m.box(((i-2)*.77,(j-1)*.823,.16),(.766,.819,.042),CAP)
    m.frame=Matrix.Translation((-.19,-1.76,.011)) @ Matrix.Rotation(.242,4,'X')
    m.stone((0,0,.042),(.56,.427,.164),GRIT,.012,.049,2.4)
    m.box((0,0,.13),(.426,.308,.014),CAP)
    return m


def _cross(o,a,b):
    return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])


def _hull(points):
    pts=sorted(set((round(x,5),round(y,5)) for x,y in points))
    def chain(seq):
        stack=[]
        for p in seq:
            while len(stack)>1 and _cross(stack[-2],stack[-1],p)<=0.:
                stack.pop()
            stack.append(p)
        return stack[:-1]
    return chain(pts)+chain(reversed(pts))


def _lawns():
    obj=bpy.data.objects[GRASS]
    v=[obj.matrix_world @ p.co for p in obj.data.vertices]
    NE=[p for p in v if 28 < p.x < 38 and 141 < p.y < 150]
    SE=[p for p in v if 28 < p.x < 38 and 126 < p.y < 136]
    if not NE or not SE:
        raise RuntimeError("The two original lawn patches cannot be identified")
    z=max(p.z for p in NE)
    patches=[_hull([(p.x,p.y) for p in island if abs(p.z-z)<.001]) for island in [NE,SE]]
    if list(map(len,patches)) != [8,6]:
        raise RuntimeError("The lawn outlines changed. Re-register before running.")
    return patches,z


def _clearance(data,transform,hull):
    # A convex patch contains a mesh if it contains the projected vertices.
    pts=[transform @ Vector(p) for p in data.verts]
    edges=list(zip(hull,hull[1:]+hull[:1]))
    return min(min(_cross(a,b,v) for v in pts)/math.dist(a,b) for a,b in edges)


def _outside(box,rect):
    x0,x1,y0,y1=rect
    return (max(p.x for p in box)<x0 or min(p.x for p in box)>x1 or
            max(p.y for p in box)<y0 or min(p.y for p in box)>y1)


def _clear_planting(col, reader, art, groups):
    # Bounding boxes only shortlist vegetation. Suppression requires an
    # actual triangle contact with a new solid, within three millimetres.
    from mathutils.bvhtree import BVHTree
    obstacles = [BVHTree.FromPolygons([T @ Vector(p) for p in g.verts],
                                     g.faces, epsilon=.003)
                 for _,g,T,_ in groups]
    hidden=[]
    near=[(reader.inverted(),[(-.805,.54,-.922,.735)]),
          (art.inverted(),[(-1.967,1.967,-1.27,1.27),(-.53,.14,-2.02,-1.49)])]
    for group in (bpy.data.collections["赤子广场 · 花坛"],col):
        for o in group.objects:
            if o.type!='MESH' or not o.name.startswith(("灌木","花丛")):
                continue
            if o.hide_render or o.hide_viewport:
                continue
            for inv, rects in near:
                T=inv @ o.matrix_world
                box=[T @ Vector(p) for p in o.bound_box]
                if any(not _outside(box,r) for r in rects):
                    W=o.matrix_world
                    trial=BVHTree.FromPolygons([W @ v.co for v in o.data.vertices],
                                               [f.vertices[:] for f in o.data.polygons],
                                               epsilon=.003)
                    if not any(b.overlap(trial) for b in obstacles):
                        continue
                    o.hide_viewport=True
                    o.hide_render=True
                    o["J1·避让"]="广场雕塑及说明石"
                    hidden.append(o.name)
                    break
    return hidden


def apply():
    """Refine the three casts using the existing public outdoor collection."""
    import json
    col=bpy.data.collections[COL]
    key=PFX+"广场校核"
    if key in col:
        return json.loads(col[key])
    study=bpy.data.objects[CAST]
    parent=study.parent
    if study.name not in col.objects or parent is None:
        raise RuntimeError("Missing original donor sculpture collection")
    patches, z=_lawns()
    reader=_basis(34.85,143.24,z,14)
    art=_basis(33.84,130.42,z,180)
    groups=[
        ("读书像 · 叠石与坐墩",_reader_stone(),reader,0),
        ("读书像 · 交腿与卷页",_reader(),reader,0),
        ("追光人 · 石台与说明石",_light_plinth(),art,1),
        ("追光人 · 金属折页与剪影",_light_sculpture(),art @ Matrix.Translation((0,0,.18)),1),
    ]
    spacing={name:round(_clearance(geo,T,patches[i]),4) for name,geo,T,i in groups}
    if min(spacing.values())<.08:
        raise RuntimeError("A sculpture is too close to a curb: " + str(spacing))
    result=[]
    for name,data,T,i in groups:
        ob=data.write(name,col,parent,T)
        ob["依据"]="钟后同侧两像与对侧镂空作品，按现有草坪边界拟合。"
        ob["位置精度"]="分区和前后次序有据，距离与朝向为估计。"
        ob["草地边界净距"]=spacing[name]
        if i==1:
            ob["细节范围"]="按可见折面与六个人形概括。后排动作、板间夹角和镂空疏密为近似，说明牌留白。"
        result.append(ob)
    cast=_coat(study,col)
    if cast is not None:
        result.append(cast)
    hidden=_clear_planting(col,reader,art,groups)
    report={
        "collection":col.name,
        "objects":[ob.name for ob in result],
        "vertices":sum(len(ob.data.vertices) for ob in result),
        "faces":sum(len(ob.data.polygons) for ob in result),
        "lawn_top":round(z,5),
        "lawn_edge_clearance":spacing,
        "cast_refined":bool(cast),
        "reader_xyz":[round(n,4) for n in reader.translation],
        "art_xyz":[round(n,4) for n in art.translation],
        "retained_hidden_plant_count":len(hidden),
        "hidden_plant_names":sorted(hidden),
    }
    col[key]=json.dumps(report,ensure_ascii=False)
    return report
