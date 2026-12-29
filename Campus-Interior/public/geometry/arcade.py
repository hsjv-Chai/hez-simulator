# SPDX-License-Identifier: GPL-3.0-or-later
"""Lake-side gallery railing. Call apply() once the outdoor scene is active.

All horizontal controls are derived from the actual three-chord bays in the
source file. No glass, doors, columns, banner, or interior geometry is edited.
"""
import json
import math

import bpy
from mathutils import Vector


SOURCE = '面湖侧铁艺花栏'
PIERS = '圆柱 · 柱脚、环槽与檐梁'
GROUP = '竺可桢长廊'
PREFIX = 'J1·'
ID = PREFIX + '长廊花栏校核'
ENAMEL = PREFIX + '花栏 · 湖侧浅灰青漆'


def _mean(verts):
    return sum(verts, Vector((0,0,0)))/len(verts)


def _material():
    m=bpy.data.materials.get(ENAMEL)
    if m is None:
        m=bpy.data.materials.new(ENAMEL)
        m.use_nodes=True
        m.diffuse_color=(.423,.505,.46,1)
        shader=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value=m.diffuse_color
        shader.inputs['Roughness'].default_value=.49
        shader.inputs['Metallic'].default_value=.17
    return m


class _Path:
    def __init__(self, points):
        self.p=[v.to_2d() for v in points]
        self.segments=[b-a for a,b in zip(self.p,self.p[1:])]
        self.dist=[0.]
        for d in self.segments:
            self.dist.append(self.dist[-1]+d.length)
        self.length=self.dist[-1]

    def at(self, t):
        for j,d in enumerate(self.segments):
            if t <= self.dist[j+1]+.00001:
                tangent=d.normalized()
                p=self.p[j]+tangent*(t-self.dist[j])
                if j+1<len(self.segments) and abs(t-self.dist[j+1])<.00001:
                    tangent=(tangent+self.segments[j+1].normalized()).normalized()
                return p,tangent
        return self.p[-1], self.segments[-1].normalized()


class _Iron:
    def __init__(self, source):
        self.source=source
        self.inv=source.matrix_world.inverted_safe()
        self.v=[]
        self.f=[]
        self.m=[]

    def _face(self, face, mat):
        self.f.append(tuple(face))
        self.m.append(mat)

    def _solid(self, rings, mat, front=None):
        n=len(rings[0])
        p=len(self.v)
        for row in rings:
            self.v.extend([tuple(self.inv @ Vector(pt)) for pt in row])
        self._face(range(p+n-1,p-1,-1),mat)
        for j in range(len(rings)-1):
            a=p+j*n
            for k in range(n):
                q=(k+1)%n
                self._face((a+k,a+q,a+q+n,a+k+n),mat)
        a=p+(len(rings)-1)*n
        self._face(range(a,a+n),mat if front is None else front)

    def bar(self,path,start,stop,low,high,depth):
        samples=[start]+[t for t in path.dist[1:-1] if start<t<stop]+[stop]
        rows=[]
        for t in samples:
            p,h=path.at(t)
            nx,ny=-h.y,h.x
            rows.append([(p.x+nx*s*depth*.5,p.y+ny*s*depth*.5,z)
                         for s,z in [(-1,low),(1,low),(1,high),(-1,high)]])
        self._solid(rows,0)

    def post(self,p,h,bottom,top,w,d,mat=1):
        self._solid([[(p.x+h.x*u*w*.5-h.y*v*d*.5,
                       p.y+h.y*u*w*.5+h.x*v*d*.5,z)
                      for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                     for z in (bottom,top)],mat)

    def petal(self,p,h,low,height,shape,offset):
        # Front is on the lake side (right of the west to east path).
        if sum(a*d-b*c for (a,b),(c,d) in zip(shape,shape[1:]+shape[:1]))<0:
            shape=list(reversed(shape))
        cx=sum(x for x,_ in shape)/len(shape)
        cy=sum(y for _,y in shape)/len(shape)
        rows=[]
        for face,scale in [(-.007,.96),(-.004,1.),(.005,1.),(.008,.956)]:
            row=[]
            for x,z in shape:
                u=(cx+(x-cx)*scale)*height
                v=low+(cy+(z-cy)*scale)*height
                row.append((p.x+u*h.x+(face+offset)*h.y,
                            p.y+u*h.y-(face+offset)*h.x,v))
            rows.append(row)
        self._solid(rows,1,2)

    def leaf(self,p,h,lo,hi):
        # The middle leaf is upright. Two low leaves turn outwards, with a
        # smaller pair behind and a low centre bud. Each has a dark return.
        height=hi-lo
        crown=[(0,.23),(-.088,.332),(-.178,.46),(-.228,.57),
               (-.244,.716),(-.205,.837),(-.146,.917),(-.075,.971),
               (0,1.014),(.07,.979),(.145,.926),(.209,.834),
               (.243,.709),(.239,.608),(.192,.478),(.1,.331)]
        side=[(-.022,.245),(.052,.298),(.155,.348),(.266,.366),
              (.36,.362),(.437,.331),(.507,.248),(.56,.188),
              (.627,.17),(.564,.145),(.499,.073),(.423,.011),
              (.321,-.016),(.219,.011),(.146,.057),(.075,.122)]
        under=[(.026,.234),(.111,.413),(.205,.52),(.274,.528),
               (.334,.524),(.389,.562),(.386,.465),(.358,.389),
               (.314,.31),(.212,.267),(.104,.235)]
        for s in (-1,1):
            self.petal(p,h,lo,height,[(x*s,y)for x,y in under],-.0038)
            self.petal(p,h,lo,height,[(x*s,y)for x,y in side],.0008*s)
        self.petal(p,h,lo,height,
                   [(-.087,.082),(-.056,.205),(0,.279),(.076,.188),
                    (.095,.091),(.073,.042),(0,.011),(-.054,.033)],-.002)
        self.petal(p,h,lo,height,crown,.0034)

    def panel(self,path,bands,flowers=9,open_end=False):
        foot,lo,mid,up,top,depth=bands
        setback=.265
        begin=.022 if open_end else setback
        stop=path.length-setback
        pitch=(stop-begin)/(2*flowers)
        if not .18<pitch<.25:
            raise ValueError("The arc span does not match the expected post rhythm")
        # Bars enter the existing round columns by 2 cm. Their two original
        # elevations are sampled directly from the source mesh.
        for a,b in ((lo,mid),(up,top)):
            self.bar(path,0 if open_end else .175,path.length-.175,a,b,depth)
        for i in range(2*flowers+1):
            p,h=path.at(begin+pitch*i)
            self.post(p,h,foot-.001,foot+.014,.057,.052)
            self.post(p,h,foot+.012,lo+.003,.032,.032)
            if i%2:
                self.leaf(p,h,mid,up)
            else:
                self.post(p,h,mid-.003,up+.003,.033,.033)
        return pitch

    def link(self, suffix):
        name=PREFIX+'湖廊 · '+suffix
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        for mat in [self.source.data.materials[0],self.source.data.materials[1],_material()]:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index',self.m)
        mesh.update()
        if mesh.validate(verbose=False,clean_customdata=False):
            raise RuntimeError("Validation changed "+name)
        obj=bpy.data.objects.new(name,mesh)
        for collection in self.source.users_collection:
            collection.objects.link(obj)
        obj.parent=self.source.parent
        obj.matrix_parent_inverse=self.source.matrix_parent_inverse.copy()
        obj.matrix_basis=self.source.matrix_basis.copy()
        return obj


def _anchors(source):
    columns=bpy.data.objects[PIERS]
    if len(source.data.vertices)!=10152 or len(columns.data.vertices)!=6880:
        raise RuntimeError("The original gallery sections have changed")
    v=[source.matrix_world @ p.co for p in source.data.vertices]
    pillars=[columns.matrix_world @ p.co for p in columns.data.vertices]
    # Three short chords per original bay. Center each chord over the axis
    # of its first post, avoiding the miter extensions on the bars.
    points=[_mean(v[i+16:i+24]) for i in range(0,len(v),376)]
    points.append(_mean(v[-8:]))
    centers=[_mean(pillars[j:j+48]) for j in range(0,len(pillars),688)]
    errors=[(p.to_2d()-q.to_2d()).length for p,q in zip(points[::3],centers)]
    if max(errors)>.005:
        raise RuntimeError("A gallery column is misaligned")
    bands=(min(p.z for p in v[16:24]), min(p.z for p in v[:8]),
           max(p.z for p in v[:8]),min(p.z for p in v[8:16]),
           max(p.z for p in v[8:16]),(v[0]-v[3]).length)
    if not (.21<bands[3]-bands[2]<.27 and .04<bands[-1]<.06):
        raise RuntimeError("Unexpected source cross-section")
    back=_mean(pillars[336:384])
    a=centers[0].to_2d()
    toward=back.to_2d()-a
    # The low return points inwards at the western column. Its front faces
    # the viewer coming from the hall, and it stops short of the walking line.
    free=toward.length-1.199-.218
    if free<2.0:
        raise RuntimeError("Insufficient width at the gallery exit")
    short=_Path([a+toward.normalized()*1.199,a])
    return [_Path(points[k:k+4]) for k in range(0,27,3)],short,bands,max(errors),free


def apply():
    """Change only one outdoor rail, preserving all of its original scene links."""
    group=bpy.data.collections[GROUP]
    if ID in group:
        return json.loads(group[ID])
    src=bpy.data.objects[SOURCE]
    if src.name not in group.objects or src.hide_render or src.hide_viewport:
        raise RuntimeError("Gallery rail missing or already hidden")
    bays,end,bands,error,free=_anchors(src)
    rail=_Iron(src)
    pitches=[rail.panel(section,bands) for section in bays]
    tip=_Iron(src)
    pitches.append(tip.panel(end,bands,2,True))
    body=rail.link('柱间铁艺与三叶花饰')
    closure=tip.link('西端两格短栏')
    body['形制']='保留原柱位与双横杆标高。每两格下栏杆上方设一朵三叶花饰，正面浅灰青，内侧深色。'
    body['依据范围']='可辨完整跨含九朵，其他同形跨沿用这个节奏。'
    closure['依据范围']='短栏两朵可辨。靠楼侧位置按圆柱与步道衔接推定。'
    src.hide_viewport=src.hide_render=True
    report={
        'objects':[body.name,closure.name],
        'collections':sorted(c.name for c in src.users_collection),
        'preserved_source':src.name,
        'curved_bays':len(bays),
        'main_motifs':9*len(bays),
        'end_motifs':2,
        'posts':19*len(bays)+5,
        'step_range':[round(min(pitches),5),round(max(pitches),5)],
        'max_center_error':round(error,6),
        'height_limits':[round(bands[0],5),round(bands[4],5)],
        'remaining_clear_width':round(free,4),
        'vertices':len(rail.v)+len(tip.v),
        'faces':len(rail.f)+len(tip.f)
    }
    group[ID]=json.dumps(report,ensure_ascii=False)
    return report
