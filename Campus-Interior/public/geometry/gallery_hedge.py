# SPDX-License-Identifier: GPL-3.0-or-later
"""Pruned broadleaf shrubs local to the lakeside walk in 31.

The outdoor hedge has curved blades and a packed cuticle map. Close leaves
rotate on their shoots to avoid other blades within the same shrub. Forks,
leaves and sparse young tips are deterministic estimates.
"""
from math import cos, sin, tau, pi
from random import Random

import numpy as np
from mathutils import Vector, Matrix

from arbor_materials import RELIEF, UV
from kit import Shape, d, material
from survey_parts import require


TAG = 'J11·湖廊·'
_LEAF = TAG + '绿篱叶'
_WOOD = TAG + '绿篱小枝'
_Z = Vector((0., 0., 1.))
_TONES = ((.041,.072,.044), (.047,.092,.052), (.043,.097,.057),
          (.046,.115,.056), (.061,.126,.068), (.061,.132,.071),
          (.068,.145,.063), (.162,.047,.025), (.257,.082,.042))
_PLUM = ((.099,.151,.105), (.118,.155,.101), (.109,.135,.095),
         (.142,.163,.096), (.16,.146,.108), (.18,.129,.095),
         (.212,.119,.087), (.248,.134,.088), (.275,.173,.112))
_FINE = ((.016,.049,.015), (.029,.071,.033), (.035,.094,.041),
         (.055,.126,.057), (.083,.176,.077), (.112,.205,.089),
         (.171,.271,.091), (.287,.398,.127), (.338,.484,.174))
_GOLD = ((.058,.087,.027),(.111,.159,.024),(.146,.194,.035),(.218,.248,.048),
         (.352,.36,.082),(.387,.407,.109),(.562,.581,.179),(.663,.622,.212),(.719,.673,.263))
_PALETTES = {'金边':(_GOLD,.503),'修剪':(_TONES,.474), '紫叶':(_PLUM,.591), '细叶':(_FINE,.415)}
# Forks, height and lateral reach within the crown, average shoot inclination.
_BELTS = ((13,.153,.625,-.48), (16,.277,.785,-.35),
          (18,.427,.854,-.17), (18,.552,.861,.01),
          (17,.706,.793,.23), (13,.824,.642,.42),
          (10,.875,.407,.67), (5,.893,.164,.88))
# More, finer forks around the two rounded bushes. Vertical spacing follows
# the scale of the shorter blades so there are no bare horizontal bands.
_ROUND = ((8,.126,.373,-.46), (13,.17,.57,-.34), (16,.254,.715,-.24),
          (19,.337,.788,-.16), (20,.421,.843,-.09), (20,.503,.853,.04),
          (20,.581,.823,.143), (19,.66,.77,.266), (17,.739,.68,.373),
          (14,.81,.535,.475), (11,.864,.385,.694), (6,.911,.206,.775))


# Two separate midribs share the outer rim, closing a cupped, thin leaf.
def _model(rim):
    n = len(rim)
    faces = tuple((n,i,(i+1)%n) for i in range(n)) + tuple((n+1,(i+1)%n,i) for i in range(n))
    points = rim + ((.489,0.),(.489,0.))
    return points,faces,tuple((.5+.5*w,t) for t,w in points)


_SMALL = _model(((0.,0.), (.423,-.961), (1.,0.), (.451,.925)))
_BASIC = _model(((0.,0.), (.214,-.795), (.660,-.956), (1.,0.),
                 (.674,.927), (.239,.820)))
_TIP = _model(((0.,0.), (.164,-.692), (.463,-.978), (.776,-.727),
               (1.,0.), (.744,.747), (.471,.982), (.192,.691)))


# Margins pass through additional points between the sections carrying a
# midrib. A shared rim closes both sides, with no opaque or transparent card.
def _strip(distances,knots):
    stations = []
    top = []
    under = {}
    def add(t,w=0,depth=0):
        stations.append((t,w,depth))
        return len(stations)-1
    def triangle(i,j,k,flip):
        if i!=k and j!=k and i!=j:
            top.append((k,j,i) if flip else (i,j,k))
    centre = add(0.)
    margins = [[centre],[centre]]
    for index,t in enumerate((*distances,1.)):
        if t<1.:
            for line,w in zip(margins,(-1,1)):
                line.append(add(t,w))
            if index not in knots:
                continue
            end = add(t,0,1)
            under[end] = add(t,0,-1)
        else:
            end = add(1.)
            for line in margins:
                line.append(end)
        for side,line in enumerate(margins):
            middle = line[1]
            triangle(line[0],middle,centre,side)
            triangle(middle,end,centre,side)
            if len(line)>2:
                triangle(middle,line[2],end,side)
            margins[side] = line[-1:]
        centre = end
    bottom = [tuple(under.get(k,k) for k in reversed(face)) for face in top]
    return stations,tuple(top+bottom)


_SHORT = _strip((.135,.291,.508,.742,.888),(1,3))
_OVAL = _strip((.122,.247,.422,.591,.748,.89),(1,3,4))
_NEW = _strip((.109,.211,.342,.537,.703,.836,.931),(1,3,5))


def _radial(a):
    return Vector((cos(a),sin(a),0.))


class _Hedge:
    def __init__(self, seed, kind, leaves, wood, *, close=False):
        self.kind = kind
        self.rng = Random(seed)
        self.leaves, self.wood = leaves, wood
        self.g = Shape()
        self.uv = []
        self.pending = []
        self.close = close
        self.count = self.red = 0

    def stem(self, start, end, r, tip, sides=3):
        start_face = len(self.g.faces)
        self.g.rod(start,end,r,self.wood,sides,tip)
        self.attachment = range(start_face,len(self.g.faces))
        self.uv.extend([(0.,0.)]*(2*sides))

    def broadleaf(self,p,u,side,normal,length,half,bend,roll,twist,cup,colour,model):
        stations,faces = _SHORT if model is _SMALL else (_OVAL if model is _BASIC else _NEW)
        points,uv = [],[]
        phase = twist*14.+roll*6.73
        curve = (.58+5.15*bend)*.417
        for t,w,depth in stations:
            tilt = roll+twist*t+.04*sin(5.*t+phase)
            v = cos(tilt)*side+sin(tilt)*normal
            n = u.cross(v)
            drift = .17*sin(phase)*sin(3.74*t)
            arc = length*curve*t*(.79-t)
            centre = p+length*t*u+half*drift*v+arc*normal
            width = sin(pi*t)**(.637+.08*cos(phase))*(.875+.237*t)
            reach = half*width*w*(1.+w*.063*sin(8.5*t+phase))
            rise = abs(reach)*(.79*cup+.069*sin(11.2*t+phase+w))
            rise += depth*.000173*(1.-.43*t)*width
            points.append(centre+reach*v+rise*n)
            uv.append((.5+.456*w*width,t))
        self.pending.append((points,faces,uv,colour,self.attachment))

    def space_leaves(self):
        """Place the outer buds first. Rotate blades at the petiole if pierced."""
        from mathutils.bvhtree import BVHTree
        keep = []
        pending,self.pending = self.pending,[]
        stems = BVHTree.FromPolygons(self.g.verts,self.g.faces)
        for step,(yaw,pitch,shrink) in enumerate(((0.,0.,1.),(.79,.37,1.),
                          (-.86,-.23,.986),(.37,-.391,.967),(-.38,.42,.952),
                          (1.292,-.244,.92),(-1.31,.147,.904),(1.72,.20,.862))):
            if not pending:
                break
            vertices,faces,owner,blades,distal = [],[],[],[],set()
            for j,(points,polys,uv,colour,_) in enumerate(pending):
                if step:
                    p = points[0]
                    side = _Z.cross(points[-1]-p).normalized()
                    v = Matrix.Rotation(yaw,3,'Z') @ Matrix.Rotation(pitch,3,side)
                    points = [p+shrink*(v@(q-p)) for q in points]
                start = len(vertices)
                vertices.extend(points)
                distal.update(len(faces)+i for i,triangle in enumerate(polys) if 0 not in triangle)
                faces.extend((a+start,b+start,c+start) for a,b,c in polys)
                owner.extend([j]*len(polys))
                blades.append(points)
            tree = BVHTree.FromPolygons(vertices,faces,all_triangles=True)
            blocked = {owner[i] for fixed in keep for i,k in tree.overlap(fixed)}
            # Allow the stem to enter only its own petiole.
            for i,k in tree.overlap(stems):
                j = owner[i]
                if k not in pending[j][4] or i in distal:
                    blocked.add(j)
            adjacent = [set() for _ in pending]
            for i,k in tree.overlap(tree):
                a,b = owner[i],owner[k]
                if a!=b and a not in blocked and b not in blocked:
                    adjacent[a].add(b)
                    adjacent[b].add(a)
            # Prefer new red tips, then choose a sparse independent set.
            order = sorted(range(len(pending)),key=lambda i:(pending[i][3]<7,len(adjacent[i])))
            for j in order:
                if j not in blocked:
                    blocked.update(adjacent[j])
            for j,(_,polys,uv,colour,_) in enumerate(pending):
                if j in blocked:
                    continue
                self.g.solid(blades[j],polys,self.leaves[colour],range(len(polys)))
                self.uv.extend(uv)
                self.count += 1
                self.red += colour>=7
            accepted = [f for f,j in zip(faces,owner) if j not in blocked]
            if accepted:
                keep.append(BVHTree.FromPolygons(vertices,accepted,all_triangles=True))
            pending = [b for j,b in enumerate(pending) if j in blocked]

    def blade(self, p, angle, pitch, colour, model=_BASIC):
        points,faces,uv = model
        rand = self.rng.uniform
        if self.kind=='紫叶':
            length = rand(.046,.071)
            half = length*rand(.256,.334)
            bend = rand(.021,.12)
        elif self.kind=='细叶':
            length = rand(.097,.165)
            half = length*rand(.052,.073)
            bend = rand(.48,.82)
        else:
            length = rand(.073,.117)
            half = length*rand(.208,.256)
            bend = rand(.027,.131)
        roll, twist = rand(-.54,.54), rand(-.47,.47)
        cupping = rand(.096,.216)
        u = cos(pitch)*_radial(angle)+sin(pitch)*_Z
        side = _radial(angle+pi/2)
        normal = u.cross(side)
        if self.close:
            self.broadleaf(p,u,side,normal,length,half,bend,roll,twist,cupping,colour,model)
            return
        pts = []
        for i,(t,w) in enumerate(points):
            tilt = roll+(t-.5)*twist
            v = cos(tilt)*side+sin(tilt)*normal
            n = u.cross(v)
            rise = half*abs(w)*cupping+length*bend*t*(.62-t)
            if i>=len(points)-2:
                rise += .00037 if i==len(points)-2 else -.00037
            pts.append(p+t*length*u+half*w*v+rise*n)
        self.g.solid(pts,faces,self.leaves[colour],range(len(faces)))
        self.uv.extend(uv)
        self.count += 1
        self.red += self.kind=='修剪' and colour>=7

    def spray(self, start, end, angle, pitch):
        rand = self.rng.uniform
        self.stem(start,end,.00255,.00089)
        phase = rand(0,tau)
        tint = self.rng.randint(0,2)
        if self.kind=='细叶':
            # Arching narrow blades radiate in a tuft, with pale new centres.
            n = self.rng.randint(10,13)
            for j in range(n):
                t = (j+rand(.05,.95))/n
                a = angle+phase+j*2.39996
                colour = min(8,int(6*t)+tint+self.rng.randrange(3))
                self.blade(start.lerp(end,.835+.165*t),a,.03+t*.93+rand(-.24,.21),colour)
            return
        n = self.rng.randint(12,16) if self.kind=='紫叶' else self.rng.randint(10,11)
        lean = pitch*.38+rand(-.46,.079)
        flush = pitch>.05 and self.rng.random()<.054
        for j in range(n):
            t = (j+rand(.05,.98))/n
            t = .51+.49*t if self.close else .665+.335*t
            a = angle+sin(2.39996*j+phase)*rand(.96,1.98)
            colour = self.rng.choice((0,1,1,2,2,2,3,3,4))+tint
            if self.kind=='紫叶':
                colour = min(8,colour+int(pitch>.01 and t>.71))
            elif flush and j>=n-2:
                colour = 7+self.rng.randrange(2)
            if self.kind=='紫叶':
                model = _SMALL if j<n-2 else _BASIC
            else:
                model = _SMALL if j<4 else (_BASIC if j<n-1 else _TIP)
            self.blade(start.lerp(end,t),a,lean+rand(-.77,.51),colour,model)

    def grow(self, rx, ry, rz):
        rand = self.rng.uniform
        stems = []
        for i in range(7):
            a = tau*i/7+rand(-.25,.25)
            q = _radial(a)*rand(.083,.179)+_Z*rand(.195,.299)
            self.stem(_radial(a)*.019,q,.016,.009,6)
            stems.append(q)
        # Offset neighbouring whorls. Keep the trim height while allowing
        # independent tufts to break the outline, especially near the top.
        phase = rand(0,tau)
        belts = _ROUND if self.kind=='紫叶' else _BELTS
        for row,(count,h,r,pitch) in enumerate(belts):
            if self.kind=='紫叶':
                # Retain small, close-set leaves on the wider round shrubs.
                count = round(count*min(1.3,max(1.,(rx+ry+rz)/1.78)))
            for j in range(count):
                a = tau*(j+row*.548+rand(-.14,.14))/count+phase
                v = Vector((rx*cos(a),ry*sin(a),0.))
                out = v.normalized()
                tangent = Vector((-rx*sin(a),ry*cos(a),0.))
                width = min(.268,tau*tangent.length*r/count*1.14)
                tangent.normalize()
                root = min(stems,key=lambda p:(p-.16*out-.21*_Z).length_squared)
                reach = r*(1+.038*sin(3*a+phase)+.023*cos(5*a-1.6)+rand(-.033,.038))
                if self.kind=='修剪':
                    reach *= 1.064-.152*h
                elif self.kind=='紫叶':
                    reach *= .922+.089*sin(pi*h)
                z = .1+2*rz*h+.019*sin(7*a)+rand(-.039,.041)
                if self.close:
                    z += .033*sin(4.*a+row*.84)*sin(pi*h)
                centre = v*reach+_Z*z
                fork = root.lerp(centre,rand(.47,.64))+tangent*rand(-.041,.043)-_Z*.035
                self.stem(root,fork,.0063,.0038,4)
                n = self.rng.choice((4,4,4,5,5)) if self.kind=='修剪' else 4
                for k in range(n):
                    across = width*((k+.5+rand(-.26,.26))/n-.5)
                    end = centre+tangent*across+out*rand(-.048,.029)+_Z*rand(-.075,.075)
                    if self.close:
                        # Alternate outward and inward shoots through the middle
                        # of each clipped flank to soften horizontal rows.
                        swing = sin((k+.5)*2.7+3.*a+1.14*row)
                        end += .061*sin(pi*h)*swing*_Z
                    if self.kind=='修剪' and self.rng.random()<.043:
                        end += _Z*rand(.022,.069)+out*.023
                    self.spray(fork,end,a+rand(-.46,.46),pitch)

    def fit(self, x, y, z, rx, ry, rz):
        # Enforce the specified extents in the local frame before yaw. Keep
        # root collars at terrain level and the first leaves above the grass.
        coords = np.asarray(self.g.verts,dtype=float)
        coords[:,:2] *= np.array([rx,ry])/np.abs(coords[:,:2]).max(axis=0)
        crown = np.asarray(self.uv)[:,0]>0
        low,high = coords[crown,2].min(),coords[:,2].max()
        heights = coords[:,2]
        above = heights>.02
        skirt = .199 if self.kind=='紫叶' else .10
        heights[above] = skirt+(heights[above]-low)*((.1+2*rz-skirt)/(high-low))
        self.g.verts = (coords+(x,y,z)).tolist()

    def add(self, st, label, site):
        x,y,z,rx,ry,rz,yaw = site
        require(np.isfinite(site).all() and min(rx,ry,rz)>.18,'Invalid clipped hedge dimensions')
        self.grow(rx,ry,rz)
        if self.pending:
            self.space_leaves()
        self.fit(x,y,z,rx,ry,rz)
        ob = st.add('绿篱',label,self.g,origin=(x,y,z),angle=yaw)
        me = ob.data
        # Separate the waxy face from its underside. Averaging across the
        # thin outer rim would cancel the two normals at the edge.
        me.set_sharp_from_angle(angle=1.17)
        ids = np.empty(len(me.loops),dtype='i')
        me.loops.foreach_get('vertex_index',ids)
        layer = me.uv_layers.new(name=UV,do_init=False)
        layer.active_render = True
        layer.data.foreach_set('uv',np.asarray(self.uv,dtype='f')[ids].ravel())
        me.update()
        ob['HZ2_叶片数'] = self.count
        ob['HZ2_红梢叶数'] = self.red
        return dict(name=ob.name,leaves=self.count,tips=self.red,triangles=len(me.loop_triangles))


def install(st,arc,sites,purple_sites=(),narrow_sites=(),gold_sites=()):
    """Each site is (root x,y,z, canopy rx,ry,rz, yaw in radians)."""
    require(st.key==TAG and st.full and st.s is None,'Hedges belong to the lake walk in 31')
    if not (sites or purple_sites or narrow_sites or gold_sites):
        return []
    require(not any(m.name.startswith((_LEAF,_WOOD)) for m in d.materials),'Hedge name collision')
    wood = material(_WOOD,(.087,.041,.019),.68)
    reports = []
    for kind,plants in (('修剪',sites),('紫叶',purple_sites),('细叶',narrow_sites),('金边',gold_sites)):
        if not plants:
            continue
        tones,rough = _PALETTES[kind]
        leaves = [material(_LEAF+kind+str(i),rgb,rough+.021*(i%3)) for i,rgb in enumerate(tones)]
        for i,site in enumerate(plants):
            label = kind+'绿篱%02d'%(i+1)
            if i==0 or (kind=='修剪' and i==1):
                seed = {'修剪':41,'紫叶':46,'细叶':48,'金边':517}[kind]+198*i
                data = _Hedge(seed,kind,leaves,wood,close=kind=='修剪').add(st,label,site)
                prototype = d.objects[data['name']]
                _,_,_,width,depth,height,_ = site
                reports.append(data)
            else:
                # A different planting position and yaw, sharing a single crown.
                x,y,z,rx,ry,rz,yaw = site
                require(np.isfinite(site).all() and min(rx,ry,rz)>.18 and TAG+label not in d.objects,label)
                ob = prototype.copy()
                ob.name = TAG+label
                scales = Matrix.Diagonal((rx/width,ry/depth,(rz+.05)/(height+.05),1.))
                ob.matrix_world = st.basis @ Matrix.Translation((x,y,z)) @ Matrix.Rotation(yaw,4,'Z') @ scales
                st.group('绿篱').objects.link(ob)
                st.objects.append(ob.name)
                reports.append(dict(name=ob.name,shared=prototype.name,triangles=0))
    return reports


def _cuticle():
    """Generate a packed lamina map. Channels hold tint, relief and roughness."""
    width,height = 256,512
    y,x = np.mgrid[:height,:width]
    x,t = (x+.5)/(.5*width)-1., (y+.5)/height
    # The central rib tapers toward the tip. Smaller veins branch out,
    # curving toward the tip and fading before they reach the margin.
    u = np.abs(x)
    w = .913*np.sin(np.pi*t)**.66*(.858+.246*t)
    radial = u/(w+.01)
    rib = np.exp(-np.square(x/(.024-.018*t)))
    side = np.sign(x)
    a = t*9.07+.163*side-.243*np.sin(7.*t)
    v = a-1.77*u-.66*u*u-.084*np.sin(6.*u+a)
    end = np.clip(1.7-1.51*radial,0.,1.)
    strength = end*(.68+.31*np.cos(14.3*t))
    lateral = np.exp(-np.square((v-np.rint(v))/(.023+.022*end)))*strength
    forks = 17.5*t+9.5*u+.83*np.cos(v*4.)+.43*np.sin(22.*u)
    net = np.exp(-180.*np.square(forks-np.rint(forks)))*end
    grain = np.random.default_rng(1273)
    def noise(cols,rows):
        base = grain.standard_normal((rows+1,cols+1))
        x0,y0 = (x+1.)*(cols*.499), t*rows
        i,j = x0.astype(int),y0.astype(int)
        p,q = x0-i,y0-j
        p,q = p*p*(3.-2.*p),q*q*(3.-2.*q)
        return ((1.-q)*(base[j,i]*(1.-p)+base[j,i+1]*p)
                  +q*(base[j+1,i]*(1.-p)+base[j+1,i+1]*p))
    field = .59*noise(8,17)+.28*noise(18,36)+.13*noise(38,75)
    pores = .61*noise(71,143)+.39*noise(107,212)
    fine = .43*net+.95*pores
    margin = np.clip((radial-.868)*5.41,0.,1.)
    shade = .448+.14*t+.018*side+.096*field+.046*fine+.043*margin
    shade += (.571-.22*t)*rib+.273*lateral
    bump = .422+.133*field+.089*fine+.472*rib+.248*lateral+.129*margin
    rough = .306+.041*field+.057*pores+.041*margin+.088*rib
    name = TAG+'常绿叶脉与蜡质'
    require(name not in d.images,'Hedge texture collision')
    img = d.images.new(name,width=width,height=height,alpha=False,float_buffer=False)
    img.colorspace_settings.name = 'Non-Color'
    rgba = np.stack((shade,bump,rough,np.ones_like(shade)),axis=-1)
    img.pixels.foreach_set(np.clip(rgba,0.,1.).astype('f').ravel())
    img.update()
    img.pack()
    return img


def bind():
    """Use arbor's relief for small and narrow leaves. Pack the cuticle once."""
    atlas = d.images[RELIEF]
    require(atlas.packed_file and tuple(atlas.size)==(128,256),'Missing packed leaf relief')
    wax = _cuticle() if d.materials.get(_LEAF+'修剪0') else None
    for kind,(tones,_) in _PALETTES.items():
        for i,rgb in enumerate(tones):
            m = d.materials.get(_LEAF+kind+str(i))
            if m:
                _bind_leaf(m,rgb,wax if kind=='修剪' else atlas)
    return dict(relief=atlas.name,uv=UV)


def _bind_leaf(m, rgb, atlas):
    nt = m.node_tree
    nodes = nt.nodes
    link = nt.links.new
    surface = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    require(not surface.inputs[0].is_linked,'Hedge already bound')
    surface.inputs['IOR'].default_value = 1.37
    surface.inputs['Specular IOR Level'].default_value = .184 if '细叶' in m.name else .093
    broad = '修剪' in m.name
    if broad:
        surface.inputs['IOR'].default_value = 1.445
        surface.inputs['Specular IOR Level'].default_value = .212
    uv = nodes.new('ShaderNodeUVMap')
    uv.uv_map = UV
    uv.location = (-1670,400)
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = atlas
    tex.extension = 'EXTEND'
    tex.location = (-1460,400)
    link(uv.outputs['UV'],tex.inputs['Vector'])
    tint = nodes.new('ShaderNodeMixRGB')
    tint.blend_type = 'MULTIPLY'
    tint.inputs[0].default_value = .95
    narrow = '细叶' in m.name
    cast = (.764,.848,.809) if narrow else ((1.,1.,1.) if broad else (1.13,.966,.936))
    tint.inputs[1].default_value = tuple(c*1.83*k for c,k in zip(rgb,cast))+(1.,)
    tint.location = (-1110,400)
    shade = relief = tex.outputs['Color']
    if broad:
        layer = nodes.new('ShaderNodeSeparateColor')
        layer.location = (-1318,465)
        tex.location = (-1616,430)
        uv.location = (-1824,451)
        link(shade,layer.inputs[0])
        shade,relief = layer.outputs[0],layer.outputs[1]
        link(layer.outputs[2],surface.inputs['Roughness'])
    link(shade,tint.inputs[2])
    # Lower shoots show paler undersides. Smooth the transition into
    # the darker, waxy upper leaves in each shrub's own coordinates.
    coords = nodes.new('ShaderNodeTexCoord')
    coords.location = (-1660,-280)
    xyz = nodes.new('ShaderNodeSeparateXYZ')
    xyz.location = (-1430,-300)
    link(coords.outputs['Generated'],xyz.inputs[0])
    value = nodes.new('ShaderNodeMapRange')
    value.location = (-1170,-410)
    value.clamp = True
    link(xyz.outputs[2],value.inputs[0])
    value.inputs[1].default_value = .30
    value.inputs[2].default_value = .84 if broad else .892
    lighter,upper = (3.13,.356) if broad else ((.925,.81) if narrow else (2.384,.629))
    value.inputs[3].default_value = lighter
    value.inputs[4].default_value = upper
    variation = nodes.new('ShaderNodeVectorMath')
    variation.operation = 'SCALE'
    variation.location = (-870,460)
    link(tint.outputs[0],variation.inputs[0])
    link(value.outputs[0],variation.inputs['Scale'])
    link(variation.outputs[0],surface.inputs[0])
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .16
    bump.inputs['Distance'].default_value = .00059
    bump.location = (-1110,20)
    if broad:
        bump.inputs['Strength'].default_value = .51
        bump.inputs['Distance'].default_value = .000586
    link(relief,bump.inputs['Height'])
    link(bump.outputs['Normal'],surface.inputs['Normal'])
    # The closed rim has two skins. Let transmitted rays leave through the
    # reverse face without shading the leaf twice.
    through = nodes.new('ShaderNodeMixRGB')
    through.blend_type = 'MULTIPLY'
    through.inputs[0].default_value = 1.
    through.use_clamp = True
    through.inputs[2].default_value = (1.73,1.94,1.62,1.) if broad else (1.73,1.89,1.8,1.)
    link(variation.outputs[0],through.inputs[1])
    scatter = nodes.new('ShaderNodeBsdfTranslucent')
    link(through.outputs[0],scatter.inputs['Color'])
    share = nodes.new('ShaderNodeMixShader')
    share.inputs[0].default_value = .434 if broad else .408
    link(surface.outputs[0],share.inputs[1])
    link(scatter.outputs[0],share.inputs[2])
    side = nodes.new('ShaderNodeNewGeometry')
    clear = nodes.new('ShaderNodeBsdfTransparent')
    inside = nodes.new('ShaderNodeMixShader')
    link(side.outputs['Backfacing'],inside.inputs[0])
    link(share.outputs[0],inside.inputs[1])
    link(clear.outputs[0],inside.inputs[2])
    output = next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
    link(inside.outputs[0],output.inputs['Surface'])
    for node,x,y in ((surface,-530,535),(through,-765,-555),(scatter,-480,-595),
                     (share,-105,350),(side,-105,980),(inside,195,430),
                     (clear,-105,30),(output,485,430)):
        node.location = (x,y)
