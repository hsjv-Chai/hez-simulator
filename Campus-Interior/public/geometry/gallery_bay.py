# SPDX-License-Identifier: GPL-3.0-or-later
"""Retain the western tie-in. Re-space the last bays using both ends of the arcade.
The 01 deck and every numbered source vertex remain available for comparison.
"""
from math import atan2, cos, sin, pi, ceil
from mathutils import Matrix, Vector
import numpy as np
from kit import d, Shape, scene, material
from lake_details import _DECK, _PREFIX, _RED, _WHITE
from survey_parts import clone, cut_components, place, require, section, beam
from gallery_fittings import TAG
from gallery_surface import PREFIX, stone
import gallery_banner

POSTS = '圆柱 · 柱脚、环槽与檐梁'
IRON = 'J1·湖廊 · 柱间铁艺与三叶花饰'
SEAT = '半碗顶灯与长椅'
FLY = _PREFIX+'红幅续段与上盖下沿'
WORDS = _PREFIX+'后半段白字'
RIM = 39.63
# Only these three pairs can be compared in two independent views.
COLUMNS = ((-51.31,126.94,-48.41,129.31),(-47.79,121.96,-44.59,123.90),
           (-45.021,116.537,-41.575,117.997))


def advance(s):
    """Additional width on the lake side. Original centreline at the concert hall."""
    a = min(8.,max(0.,s-12.))
    return .0644*(a*a/16.+max(0.,s-20.))


def corner(arc,s,t=0.):
    return Vector(arc.pos(s,t+advance(s),0.)).xy


def stretch(arc,ob,deck=False):
    """Measure stations on the actual polyline (no circular campus assumption).
    Leave the old inner edge attached to the building. The floor stops short
    of the wider roof and turns towards the first three stair nosings.
    """
    verts = ob.data.vertices
    n = (10908 if deck else len(verts))
    ps = np.array([tuple(ob.matrix_world@v.co)[:2] for v in verts[:n]])
    points = np.array([tuple(a)[:2] for a in arc.points])
    norm = np.array([tuple(a)[:2] for a in arc.normals])
    sta = np.asarray(arc.station)
    j = np.argmin(np.sum((ps[:,None]-points[None,:])**2,axis=2),axis=1)
    t = norm[j]
    dist = ((ps-points[j])*t).sum(axis=1)
    angle = (ps-points[j])*t[:,::-1]
    s = sta[j]+(angle[:,1]-angle[:,0])/np.maximum(.81,1.-dist/35.)
    u = np.clip(s-12.,0.,8.)
    w = .0644*(u*u/16.+np.maximum(0.,s-20.))
    shift = w*np.clip((dist+3.32)/2.74,0.,1.)
    if deck:
        m = np.arange(n)<1192
        front = np.clip((dist+4.72)/4.54,0.,1.)
        end = np.clip((s-36.5)/4.98,0.,1.)
        shortened = s-(arc.length-RIM)*front*end
        w = np.where(m,.0644*(u*u/16.+np.maximum(0.,shortened-20.)),w)
        shift = w*np.clip((dist+3.32)/2.74,0.,1.)
        offset = np.where(m,(shortened-s)*(1.-dist/35.),0.)
        s = np.where(m,(s+shortened)*.5,s)
    else:
        offset = np.zeros(n)
    nx,ny = [np.interp(s,sta,q) for q in norm.T]
    # Taper into the end fascia without disturbing the sign tablets.
    nx[s>41.42],ny[s>41.42] = -arc.back.x,-arc.back.y
    dx,dy = nx*shift-ny*offset,ny*shift+nx*offset
    inv = ob.matrix_world.inverted().to_3x3()
    for i in np.flatnonzero(shift*shift+offset*offset>1.e-12):
        verts[int(i)].co += inv@Vector((dx[i],dy[i],0.))
    ob.data.update()


def between(a,b,c,d):
    """Map a rail or a seat in its local span, preserving depth and height."""
    v,u = b-a,d-c
    def plane(p,v):
        return place(*p,0.,atan2(v.y,v.x))
    return plane(c,u)@Matrix.Diagonal((u.length/v.length,1.,1.,1.))@plane(a,v).inverted()


def move(ob,first,stop,world):
    mat = ob.matrix_world.inverted()@world@ob.matrix_world
    for v in ob.data.vertices[first:stop]:
        v.co = mat@v.co


def shift(sc,name,delta):
    ob = sc.objects[TAG+name]
    require(list(ob.users_scene)==[sc],name)
    ob.matrix_world = delta@ob.matrix_world


def petal_profile(rail):
    """Keep dark backs and a lake-facing enamel insert. The upper bar
    appears separated from the trefoil tips in the reverse view."""
    vs = rail.data.vertices
    mat = rail.matrix_world
    inv = mat.inverted()
    for panel in range(7):
        for j in range(9):
            start = panel*3224+56+j*352
            p = sum((mat@v.co for v in vs[start:start+8]),Vector())/8.
            require(.884<p.z<.901,'Metal shoe')
            for v in vs[start+16:start+328]:
                q = mat@v.co
                require(1.645<q.z<1.913,'Leaf changed')
                q.xy = p.xy+(q.xy-p.xy)*.692
                q.z = 1.652+(q.z-1.653)*.704
                v.co = inv@q
    rail.data.materials[2] = stone('栏花灰绿漆',(.392,.431,.398),1.,.079,.00021,.29,.49)
    rail.data.materials[0] = stone('上杆褪色漆',(.052,.046,.042),.77,.146,.00045,.44,.42)
    rail.data.materials[1] = stone('竖杆褐铁',(.037,.034,.033),.79,.155,.00052,.38,.52)
    rail.data.update()
    rail['形制'] = '七跨各九朵，白灰青面向临湖路，深褐底朝廊内。花尖与上横杆间留空。'


def columns(arc,changes):
    post = changes[POSTS]
    rail = changes[IRON]
    chairs = changes[SEAT]
    brace = scene('31').objects[TAG+'四跨座下弧形钢托']
    vs = post.data.vertices
    require(len(vs)==6880 and len(rail.data.vertices)==29016,'Bay sources changed')
    require(len(chairs.data.vertices)==10698 and len(brace.data.vertices)%7==0,'Seat sources')
    n = len(brace.data.vertices)//7
    def axis(k):
        return (sum((post.matrix_world@v.co for v in vs[k:k+48]),Vector())/48.).xy
    old = [(axis(k),axis(k+336)) for k in range(0,6880,688)]
    require((old[-1][0]-Vector((-42.477,114.346))).length<.003,'Check column stations')
    sites = old[:3]
    for s in (13.81,19.44):
        sites.append((corner(arc,s,-.568),corner(arc,s,-4.208)))
    sites += [(Vector((x,y)),Vector((u,v))) for x,y,u,v in COLUMNS]
    for i,(a,b) in enumerate(sites):
        j = i*688
        oa,ob = old[i]
        move(post,j,j+336,place(*(a-oa),0))
        move(post,j+336,j+672,place(*(b-ob),0))
        move(post,j+672,j+688,between(oa,ob,a,b))
        if i:
            c,e = sites[i-1]
            oc,oe = old[i-1]
            xform = between(oc,oa,c,a)
            move(rail,(i-1)*3224,i*3224,xform)
            if 2<=i<=5:
                k = 190+(i-2)*1474
                seat_map = between(oe,ob,e,b)
                move(chairs,k+190,k+1474,seat_map)
                move(brace,(i-2)*n,(i-1)*n,seat_map)
    # Last back bench is transverse to the gallery. That separate bench
    # replaces a longitudinal one and the exterior bay here really is open.
    # Keep four benches up to the last screen. Bowls run on a separate pitch,
    # recovered from both sides of the same row of lights.
    old_lights = [0]+[190+1474*i for i in range(4)]
    cut_components(chairs,[j for k in old_lights for j in range(k,k+190)]+
                   list(range(6086,10698)),10698)
    cut_components(brace,range(4*n,7*n),7*n)
    cut_components(post,range(5504,6880),6880)
    cut_components(rail,range(22568,29016),29016)
    petal_profile(rail)
    for i,m in enumerate(post.data.materials):
        if m.name=='灰混凝土':
            post.data.materials[i] = stone('柱身细水刷石',(.47,.465,.394),2.19,.141,.00092,
                                           tile='concrete_wall_004',avg=.185)
        elif m.name=='接缝':
            post.data.materials[i] = stone('环槽积灰',(.236,.215,.18))
    return sites


def furniture(sc):
    # The long bench, cylinder and medal display are visible in the plaque
    # photograph. The foreground column has no rail, so this is the inner row.
    x,y,u,v = COLUMNS[-1]
    shift(sc,'竺可桢长廊柱牌',place(u,v,2.61,-.068)@
          Matrix.Diagonal((.817,1.,.754,1.))@place(-42.477,114.346,2.723,-.62).inverted())
    shift(sc,'东端木长椅与弧托',place(-41.955,123.725,0,.037)@
          place(42.039,-119.493,0))
    # The slot and label face the walkway, not the edge of the bench.
    shift(sc,'展墙左端红筒',place(-39.505,123.393,0.,1.113)@
          Matrix.Diagonal((1.057,1.155,1.,1.))@place(40.491,-119.47685,0.))
    for title in ('东端面砖与纪年带','奥林匹克金牌之路','两行错列的金边卡框'):
        shift(sc,title,place(-39.183,123.802,0.)@
              Matrix.Diagonal((1.,1.335,1.,1.))@place(40.201,-119.718,0.))
    sc.objects[TAG+'竺可桢长廊柱牌']['HZ2_依据'] = '东端外柱有栏、内柱无栏。柱脚、展墙、木椅与牌板合看为内柱。'


def install(st,arc):
    changes = {src:clone(src,PREFIX+label) for src,label in (
        (_DECK,'东口弧顶与台基'),(POSTS,'八对廊柱与横梁'),(IRON,'湖侧七跨三叶栏'),
        (SEAT,'临廊木连椅'),(_RED,'红幅前段'),(_WHITE,'前段白字'),
        (FLY,'红幅续段与檐线'),(WORDS,'续段白字'),(gallery_banner.CREST,'横幅校徽'))}
    for key in (_WHITE,WORDS,gallery_banner.CREST):
        gallery_banner.fit(arc,changes[key],key)
    for name in (_DECK,_RED,_WHITE,FLY,WORDS):
        stretch(arc,changes[name],name==_DECK)
    deck = changes[_DECK]
    cut_components(deck,range(9420,10164),11024)
    sites = columns(arc,changes)
    sc = scene('31')
    furniture(sc)
    import gallery_seat
    gallery_seat.bind(changes[SEAT],sc.objects[TAG+'四跨座下弧形钢托'],
                      sc.objects[TAG+'东端木长椅与弧托'],sites)
    for ob in changes.values():
        ob['HZ2_依据'] = '西端接缝不动，东端三跨以柱脚、展墙、弧路与反向视线复核。中段柱距为过渡估计。'
    return changes,sites
