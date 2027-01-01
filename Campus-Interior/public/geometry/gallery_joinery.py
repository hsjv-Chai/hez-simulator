# SPDX-License-Identifier: GPL-3.0-or-later
"""Directional timber and ground contact in the scene 31 pergola.

V07 16–24 s, 33–41 s and 47–53 s show the weathered underside, a dark
irregular foot and a narrow pale arris. Grain, individual streaks and
below-grade embedment are estimates. The first pair and the T use the
same finish; coordinates stay on the wood when the study is moved.
"""
from math import tau
from random import Random

import numpy as np

from kit import d
from gallery_fittings import TAG, finish
from gallery_surface import Finish
from survey_parts import require, tree

GRAIN = '木料截面与顺纹米坐标'
FOOT = '木料距草面'
SURFACE = TAG+'木廊顺纹与阴湿水痕'


class Timber(Finish):
    """One shader group for the bent run, diagonal bars and seat slats."""
    def __init__(self,t):
        self.t = t
        self.pos = self.node('NewGeometry').outputs['Position']

    def vector(self,op,a,b):
        v = self.node('VectorMath',a,b)
        v.operation = op
        return v.outputs[0]

    def layers(self):
        t = self.t
        for key,direction,kind in (('底色','INPUT','Color'),('漆面','OUTPUT','Color'),
                                   ('粗糙','OUTPUT','Float'),('凹凸','OUTPUT','Float')):
            t.interface.new_socket(name=key,in_out=direction,socket_type='NodeSocket'+kind)
        colour = t.nodes.new('NodeGroupInput').outputs[0]
        out = t.nodes.new('NodeGroupOutput')
        coord = self.node('Attribute')
        coord.attribute_name = GRAIN
        xyz = coord.outputs['Vector']
        height = self.node('Attribute')
        height.attribute_name = FOOT
        # Unequally spaced latewood rings cut parallel streaks in a side
        # face and arcs in the endgrain. The medulla lies off-centre.
        transverse = self.vector('MULTIPLY',xyz,(1.,1.,.0))
        radius = self.node('VectorMath',transverse)
        radius.operation = 'LENGTH'
        warp = self.noise(5.87,3.2,.638,self.vector('MULTIPLY',xyz,(1.,.76,.209)))
        flute = self.vector('MULTIPLY',xyz,(1.,1.,.059))
        broad = self.noise(21.,3.62,.56,flute)
        fibre = self.noise(157.,3.92,.58,flute)
        fine = self.noise(471.,2.26,.648,self.vector('MULTIPLY',xyz,(1.,1.,.135)))
        phase = self.add(self.mul(tau*137.,radius.outputs['Value']),
                         self.add(self.mul(25.1,warp),self.mul(5.42,broad)))
        ring = self.ramp(self.math('SINE',phase),.654,.987,.0,1.)
        split = self.mul(self.ramp(fibre,.272,.138,.0,1.),
                         self.ramp(broad,.531,.273,.0,1.))
        field = self.noise(6.82,5.,.62)
        worn = self.noise(41.8,3.616,.692)
        fleck = self.add(self.add(worn,self.mul(.712,field)),self.mul(fine,.58))
        tone = self.mul(self.ramp(broad,.292,.709,.79,1.119),
                        self.ramp(fibre,.289,.698,.657,1.244),
                        self.ramp(fine,.193,.801,.814,1.19),
                        self.ramp(ring,.06,.92,1.,.862))
        tint = self.mix(colour,tone)
        rubbed = self.ramp(fleck,1.41,1.659,.0,.383)
        tint = self.mix(tint,(.323,.225,.16,1.),rubbed,'MIX')
        # Small pale scrapes and soil wash. Keep the same streaks in the
        # wet lower section without drawing a horizontal cut across a post.
        line = self.add(height.outputs['Fac'],
                        self.add(self.mul(field,.194),self.mul(worn,.108)))
        tide = self.ramp(line,.162,.389,.959,.0)
        stain = self.mix((.052,.035,.027,1.),(.173,.133,.103,1.),
                         self.ramp(fleck,.741,1.373,.0,1.),'MIX')
        tint = self.mix(tint,self.mix(stain,tone),tide,'MIX')
        chips = self.ramp(self.add(fleck,self.mul(.236,tide)),1.619,1.878,.0,.631)
        tint = self.mix(tint,(.458,.366,.283,1.),chips,'MIX')
        tint = self.mix(tint,(.014,.007,.004,1.),self.mul(split,.76),'MIX')
        rough = self.add(self.ramp(fleck,.741,1.553,.514,.793),self.mul(tide,.091))
        relief = self.add(self.add(self.mul(fine,.744),fibre),
                          self.add(self.mul(ring,.154),self.mul(split,-1.79)))
        for pin,key in ((tint,'漆面'),(rough,'粗糙'),(relief,'凹凸')):
            t.links.new(pin,out.inputs[key])
        # Arrange the editable network once, including shared branches.
        depths = {}
        def rank(n,k):
            if depths.get(n,-1)>=k:
                return
            depths[n] = k
            for s in n.inputs:
                for link in s.links:
                    rank(link.from_node,k+1)
        rank(out,0)
        rows = {}
        for n,k in depths.items():
            y = rows.get(k,0)
            n.location = (541-266*k,314-y)
            rows[k] = y+{'TEX_NOISE':512,'MAP_RANGE':388,'VECT_MATH':324}.get(n.type,273)


def paints(key,tones):
    group = d.node_groups.get(SURFACE)
    if not group:
        group = d.node_groups.new(SURFACE,'ShaderNodeTree')
        Timber(group).layers()
    scale = (.762,.701,.802)
    if '磨白' in key or '风化' in key:
        scale = (.947,.961,.993)
    if '断面' in key or '端面' in key:
        scale = (.926,.936,.947)
    out = []
    for j,rgb in enumerate(tones):
        tint = tuple(x*y for x,y in zip(rgb,scale))
        m = finish(key+str(j+1),tint,.712)
        t = m.node_tree
        if not t.nodes.get(SURFACE):
            node = t.nodes.new('ShaderNodeGroup')
            node.node_tree = group
            node.name = SURFACE
            node.inputs['底色'].default_value = (*tint,1.)
            b = t.nodes.new('ShaderNodeBump')
            b.inputs['Distance'].default_value = .00068
            b.inputs['Strength'].default_value = .423
            p = next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
            p.inputs['Specular IOR Level'].default_value = .283
            t.links.new(node.outputs['漆面'],p.inputs['Base Color'])
            t.links.new(node.outputs['粗糙'],p.inputs['Roughness'])
            t.links.new(node.outputs['凹凸'],b.inputs['Height'])
            t.links.new(b.outputs[0],p.inputs['Normal'])
            node.location = -593,284
            b.location = -302,-113
        out.append(m)
    return out


def blanks(me):
    # Shape.solid appends one connected, contiguous shell. An edge spanning
    # a split index prevents a cut. Copper and stone keep their own finish.
    edges = np.empty((len(me.edges),2),'i')
    me.edges.foreach_get('vertices',edges.ravel())
    span = np.arange(len(me.vertices),dtype='i')
    np.maximum.at(span,edges.min(1),edges.max(1))
    stops = np.flatnonzero(np.maximum.accumulate(span)==np.arange(len(span)))+1
    wood = [m.node_tree is not None and m.node_tree.nodes.get(SURFACE) is not None
            for m in me.materials]
    active = np.zeros(len(span),'?')
    for f in me.polygons:
        if wood[f.material_index]:
            active[f.vertices[0]] = True
    start = 0
    for stop in stops:
        if active[start:stop].any():
            yield slice(start,int(stop))
        start = int(stop)


def unit(v):
    a = np.linalg.norm(v)
    require(a>.00001,'Timber axis')
    return v/a


def direction(v,kind):
    up = np.array((.0,.0,1.))
    if kind=='post':
        require(len(v)==16,'Timber post outline')
        a = unit(v[1]-v[0])
        return a,np.cross(up,a),up
    if kind in ('screen','seat'):
        c = unit(v[len(v)//2:].mean(0)-v[:len(v)//2].mean(0))
    elif len(v)==8:
        # A tie has a rectangular end ring. A profiled runner has a side
        # outline. Both have the longest edge at the first vertex.
        c = unit(max((v[i]-v[0] for i in (1,3,4)),key=np.linalg.norm))
    else:
        k = len(v)//(4 if kind in ('bevel','slat') else 2)
        c = unit((v[-2]-v[-1])+(v[k-2]-v[k-1]))
    a = unit(np.cross(up,c))
    return a,np.cross(c,a),c


def lines(v,kind,soil):
    if kind!='post':
        return np.full(len(v),2.)
    # Read the actual turf at every bevel. Where the bank climbs behind
    # the post, its pale collar rises with it instead of facing through it.
    base = []
    for x,y,z in v[:8]:
        p = soil.ray_cast((x,y,2.64),(0.,0.,-1.),2.89)[0]
        require(p is not None,'Timber foot terrain')
        base.append(p.z)
    return v[:,2]-np.tile(base,2)


def members():
    import gallery_pergola as pg
    import gallery_wood as w
    return ((pg.POSTS,'post',18),(w.POSTS,'post',58),
            (pg.SHADE,'bevel',44),(w.EAVES,'slat',115),
            (pg.RAILS,'runner',34),(w.BEAMS,'runner',132),
            (w.SCREENS,'screen',280),(w.SEATS,'seat',20))


def fit(objects,soil):
    rng = Random(77123)
    for key,kind,expected in members():
        ob = objects[TAG+key]
        me = ob.data
        coords = np.zeros((len(me.vertices),3),'f')
        above = np.full(len(me.vertices),2.,'f')
        v = np.empty_like(coords)
        me.vertices.foreach_get('co',v.ravel())
        pieces = list(blanks(me))
        for part in pieces:
            x = v[part].astype(float)
            if kind=='post':
                height = lines(x,kind,soil)
                # A continuous post down to the buried foot. Keep all four
                # bevels embedded at least a hand's breadth below grade.
                x[:8,2] = np.min(x[:8,2]-height[:8])-.137
                v[part] = x
                above[part] = lines(x,kind,soil)
            axes = np.array(direction(x,kind))
            heart = (rng.uniform(-.163,.161),rng.uniform(.082,.233),rng.uniform(-2.3,2.27))
            coords[part] = (x-x.mean(0))@axes.T+heart
        if kind=='post':
            me.vertices.foreach_set('co',v.ravel())
        for name,fmt,slot,data in ((GRAIN,'FLOAT_VECTOR','vector',coords),
                                   (FOOT,'FLOAT','value',above)):
            attr = me.attributes.new(name,fmt,'POINT')
            attr.data.foreach_set(slot,data.ravel())
        ob['顺纹木件数'] = len(pieces)
        me.update()


def verify(get,soil):
    import gallery_pergola as pg
    import gallery_wood as w
    beams = tree([get(pg.RAILS),get(w.BEAMS)],pg.basis())
    total = posts = 0
    for key,kind,expected in members():
        ob = get(key)
        me = ob.data
        parts = list(blanks(me))
        require(len(parts)==ob['顺纹木件数'] and len(parts)==expected,
                'Wood shell count '+key+' '+str(len(parts)))
        coords = np.empty((len(me.vertices),3),'f')
        v = np.empty_like(coords)
        height = np.empty(len(me.vertices),'f')
        me.vertices.foreach_get('co',v.ravel())
        me.attributes[GRAIN].data.foreach_get('vector',coords.ravel())
        me.attributes[FOOT].data.foreach_get('value',height)
        for part in parts:
            q = v[part].astype(float)
            c = coords[part]
            rotated = (q-q.mean(0))@np.array(direction(q,kind)).T
            require(np.max(np.abs(c-c.mean(0)-rotated))<.00012,
                    'Wood grain axis '+key)
            if kind=='post':
                level = lines(q,kind,soil)
                require(level[:8].max()<-.126 and level[8:].min()>1.93 and
                        np.max(np.abs(level-height[part]))<.001,'Timber collar '+key)
                x,y = q[:8,:2].mean(0)
                for du,dv in ((0.,0.),(-.036,.036),(.036,.036),(-.036,-.036),(.036,-.036)):
                    a = beams.ray_cast((x+du,y+dv,pg.BEAR-.034),(0.,0.,1.),.075)[0]
                    require(a is not None and abs(a.z-pg.BEAR)<.006,
                            'Unseated timber runner '+key)
                posts += 1
        total += len(parts)
    return dict(posts=posts,bearings=5*posts,wood_parts=total)
