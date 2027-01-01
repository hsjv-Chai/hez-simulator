# SPDX-License-Identifier: GPL-3.0-or-later
"""A planted light well. Individual nodal culms, folded leaf blades and a forked gravel walk."""
import random
from math import sin, cos, pi, tau, hypot
from mathutils import Vector
from kit import Shape
from survey_parts import beam,cuboid,section
from international_parts import mat, Face, gutter, E, RAIL
from international_curve import point, R, CX, CY, WIDTH, LAST, BOTTOM

GROUP='竹院·竹丛与林下'
STONE_PATH=((-182.084,76.438),(-179.533,76.438),(-177.752,76.141),(-176.409,76.19),
            (-175.512,75.368),(-174.91,73.896),(-174.216,72.149),(-174.114,69.293))
TO_STAIR=((-176.747,76.184),(-176.541,76.939),point(LAST,WIDTH*.48,0.)[:2])
SEATS=((-178.544,75.49,.04),(-174.668,74.591,-1.227))


def distance(x,y,path):
    near=999.
    for (a,b),(c,d) in zip(path,path[1:]):
        dx=c-a
        dy=d-b
        t=max(0.,min(1.,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy)))
        near=min(near,hypot(x-a-t*dx,y-b-t*dy))
    return near


def blade(g,p,v,w,c,bend=.12,twist=0.):
    """Narrow pointed leaf, folded at the midrib. A small elevated heel, then a drooping tip."""
    dx,dy,dz=v
    scale=w/(2*max(.0001,hypot(dx,dy)))
    a=Vector((-dy*scale,dx*scale,twist*w))
    b=Vector((0,0,bend))
    v=Vector(v)
    q=p+.33*v+b*.429
    mid=p+.56*v+b*.439
    r=p+.77*v+b*.268
    tip=p+v-b*.427
    g.solid([tuple(p),tuple(q-a),tuple(mid),tuple(q+a),tuple(r-a*.685),tuple(r+a*.685),tuple(tip)],
            [(0,1,2),(0,2,3),(1,4,2),(3,2,5),(2,4,6),(2,6,5)],c,range(6))


def stem(g,rng,x,y,h,w,clr,node,lean):
    # Tapered internodes with narrow swelling and an independent pale sheath ring.
    theta=rng.random()*tau
    sway=rng.uniform(.066,.174)
    def pos(z):
        t=z/h
        b=sway*sin(t*pi)
        return Vector((x+t*lean[0]+b*cos(theta),y+t*lean[1]+b*sin(theta),z))
    z=.097
    tops=[]
    while z<h-.08:
        t=z/h
        dz=min(h-z,rng.uniform(.295,.442)*(.745+.355*sin(pi*t)))
        a=pos(z)
        b=pos(z+dz)
        direction=(b-a).normalized()
        low=w*(1-.83*t*t)
        high=w*(1-.83*((z+dz)/h)**2)
        sides=10 if z<6. else 7
        g.rod(a,b,low,clr,sides,high)
        g.rod(b-.016*direction,b-.005*direction,high*1.113,clr,sides,high*1.061)
        g.rod(b-.005*direction,b+.0023*direction,high*1.086,node,sides,high*1.05)
        if t>.344:
            tops.append(b)
        z+=dz
    return tops


def frond(g,rng,p,angle,size,leaf,stem_color):
    """A side branch fans into fine stems, each supporting staggered, lanceolate leaves."""
    d=Vector((cos(angle),sin(angle),0.))
    k=p+d*(.44*size)+Vector((0,0,size*.269))
    tip=k+d*(.525*size)+Vector((0,0,size*rng.uniform(.0,.265)))
    g.rod(p,k,.0092,stem_color,5,.0059)
    g.rod(k,tip,.006,stem_color,5,.0025)
    for i in range(5):
        along=(i+.45)/4.7
        start=k.lerp(tip,along) if i else p.lerp(k,.75)
        a=angle+(-1 if i%2 else 1)*rng.uniform(.41,1.283)
        reach=rng.uniform(.21,.46)*(.41+.67*size)
        v=Vector((reach*cos(a),reach*sin(a),rng.uniform(-.163,.21)))
        g.rod(start,start+v,.00365,stem_color,5,.00121)
        for j in range(10):
            tilt=a+(-1 if j%2 else 1)*rng.uniform(.124,1.14)
            length=rng.uniform(.156,.324)
            q=start+v*((j+1)/10.)
            blade(g,q,(length*cos(tilt),length*sin(tilt),rng.uniform(-.163,.033)),
                  length*rng.uniform(.102,.174),rng.choice(leaf),rng.uniform(.07,.18),rng.uniform(-.6,.6))


def grove(st,m):
    rng=random.Random(685593)
    culms=[mat('竹秆'+str(i),color,.419,detail=7.,variation=.23,stretch=(6.,6.,.58))
           for i,color in enumerate(((.133,.203,.051),(.094,.159,.051),(.118,.194,.066),
                                      (.19,.231,.058),(.128,.166,.073),(.085,.132,.033)))]
    joint=mat('竹节细环',(.341,.373,.193),.68)
    leaves=[mat('竹叶'+str(i),c,.552) for i,c in enumerate(
            ((.041,.102,.017),(.073,.173,.032),(.052,.135,.024),(.152,.216,.056),(.047,.101,.032)))]
    stems=Shape()
    leaf=Shape()
    places=[]
    # A separate stream keeps every established cane, bend and lower branch in place.
    crowns=random.Random(5381)
    # Keep actual head clearance on gravel and do not run a stem through glass or stone.
    for i in range(6500):
        if len(places)>=103:
            break
        x=rng.uniform(RAIL+.453,E-.518)
        y=rng.uniform(69.77,85.127)
        if y>76.4 and hypot(x-CX,y-CY)<R+WIDTH+.447:
            continue
        if y>76.04 and x>-175.18:
            continue
        if distance(x,y,STONE_PATH)<.803 or distance(x,y,TO_STAIR)<.796:
            continue
        if any(hypot(x-u,y-v)<1.088 for u,v,_ in SEATS):
            continue
        if any(hypot(x-u,y-v)<.436 for u,v in places):
            continue
        places.append((x,y))
        h=rng.uniform(8.74,13.041)
        w=rng.uniform(.026,.063)
        lean=(rng.uniform(-.618,.641),rng.uniform(-.672,.71))
        shade=rng.choice(culms)
        tips=stem(stems,rng,x,y,h,w,shade,joint,lean)
        angle=rng.random()*tau
        for ix,t in enumerate(tips):
            if t.z<5.34 and rng.random()>.24:
                continue
            angle+=rng.uniform(1.901,2.751)
            scale=rng.uniform(.646,1.668)*min(1.,(h-t.z)*.586+.612)
            if t.z<6.99:
                # Maintain the open line of sight along the upper path.
                if t.x+scale*cos(angle)<-182.12:
                    scale*=.493
                if t.x+scale*cos(angle)>-178.05 and t.y>77.:
                    continue
            # Keep the original canes. New interiors make branch tips behind the
            # curved glass visible, so trim the overgrowth against the fitted shell.
            terminus=(t.x+scale*cos(angle),t.y+scale*sin(angle))
            if (terminus[0]>E-.47 or (terminus[1]>75.67 and
                    hypot(terminus[0]-CX,terminus[1]-CY)<R+.55)):
                scale*=.31
            frond(leaf,rng,t,angle,scale,leaves,shade)
            if y<73.5 and t.z>7.33 and crowns.random()<.72:
                phi=crowns.uniform(-2.776,-.417)
                span=min(crowns.uniform(1.298,2.419),(h-t.z)*.714+.745)
                if -181.968<t.x+cos(phi)*span<-171.21:
                    frond(leaf,crowns,t,phi,span,leaves,shade)
        if len(places)%19==0:
            st.add(GROUP,'竹梢与细叶 %02d'%(len(places)//19),leaf)
            leaf=Shape()
    if leaf.faces:
        st.add(GROUP,'竹梢与细叶 末丛',leaf)
    note='按上下层视频估算株高、分布和叶量。让出弧梯、两张石椅和林下小径。'
    ob=st.add(GROUP,'逐节青竹与箨环',stems,note=note)
    ob['竹秆数']=len(places)


def path(st,m):
    s,b,t=Shape(),Shape(),Shape()
    rng=random.Random(100113)
    grit=mat('竹院碎石',(.254,.173,.104),.921,detail=187.,variation=.604)
    litter=[mat('枯叶'+str(i),c,.91)for i,c in enumerate(
            ((.331,.186,.088),(.462,.322,.15),(.242,.157,.083),(.203,.113,.049),(.122,.091,.033)))]
    sedge=[mat('麦冬'+str(i),c,.717) for i,c in enumerate(((.038,.132,.034),(.063,.14,.05),(.028,.081,.03)))]
    cuboid(s,RAIL-.007,67.927,-.031,E,85.956,BOTTOM-.022,m.earth)
    for route,wid in ((STONE_PATH,1.136),(TO_STAIR,1.102)):
        # Mitre the turns. Overlapping horizontal rectangles cause black wedges in Cycles.
        points=[Vector(p) for p in route]
        norms=[(b-a).normalized() for a,b in zip(points,points[1:])]
        normals=[Vector((-v.y,v.x)) for v in norms]
        mitres=[]
        for i in range(len(points)):
            before=normals[max(i-1,0)]
            after=normals[min(i,len(normals)-1)]
            tangent=(before+after).normalized()
            mitres.append(tangent*(.5*wid/tangent.dot(before)))
        sides=[[p+v*d for p,v in zip(points,mitres)] for d in (-1.,1.)]
        outline=[tuple(p) for p in sides[0]+sides[1][::-1]]
        section(s,outline,BOTTOM-.053,BOTTOM if route is STONE_PATH else BOTTOM-.002,grit)
        for edge in sides:
            for a,end in zip(edge,edge[1:]):
                n=max(2,round((end-a).length/.384))
                for j in range(n):
                    mid=a.lerp(end,(j+.5)/n)
                    if (route is STONE_PATH and distance(*mid,TO_STAIR)<.641 or
                        route is TO_STAIR and distance(*mid,STONE_PATH)<.615):
                        continue
                    p=a.lerp(end,(j+.006)/n)
                    q=a.lerp(end,(j+.994)/n)
                    beam(s,(*p,BOTTOM+.005),(*q,BOTTOM+.005),.064,.096,m.rise)
    for x,y,a in SEATS:
        def pt(u,d,z):
            return (x+u*cos(a)-d*sin(a),y+u*sin(a)+d*cos(a),BOTTOM+z)
        beam(b,pt(-.837,0,.341),pt(.837,0,.341),.394,.066,m.paving[2])
        for u in (-.699,.699):
            beam(b,pt(u,-.018,-.056),pt(u,-.018,.342),.291,.093,m.silver)
            beam(b,pt(u,-.179,.268),pt(u,-.246,.766),.055,.058,m.silver)
        for j in range(6):
            d=-.192-j*.013
            z=.477+j*.074
            beam(b,pt(-.821,d,z),pt(.821,d,z),.076,.079,m.paving[2])
    for i in range(211):
        x=rng.uniform(RAIL+.17,-172.)
        y=rng.uniform(69.581,85.297)
        if y>76.01 and hypot(x-CX,y-CY)<R+WIDTH+.315:
            continue
        if distance(x,y,STONE_PATH)<.789 or distance(x,y,TO_STAIR)<.704:
            continue
        for j in range(37):
            a=rng.random()*tau
            l=rng.uniform(.096,.284)
            blade(t,Vector((x,y,.135)),(l*cos(a),l*sin(a),rng.uniform(.038,.266)),
                  rng.uniform(.014,.032),rng.choice(sedge),.134,rng.uniform(-.48,.58))
    for i in range(8144):
        x=rng.uniform(RAIL+.066,E-.127)
        y=rng.uniform(69.574,85.672)
        if y>76.14 and hypot(x-CX,y-CY)<R+WIDTH+.081:
            continue
        on_path=distance(x,y,STONE_PATH)<.548 or distance(x,y,TO_STAIR)<.54
        angle=rng.random()*tau
        l=rng.uniform(.064,.197)
        z=BOTTOM+(.007 if on_path else -.019)+rng.uniform(0,.012)
        blade(t,Vector((x,y,z)),(l*cos(angle),l*sin(angle),.008),.019,rng.choice(litter),.018,.049)
    gutter(s,m,Face('S',point(.807,0,0)[1]),-174.376,-170.895,.101,BOTTOM+.006,.143)
    st.add(GROUP,'林下岔道与贴墙水沟',s)
    st.add(GROUP,'院内两张石靠背椅',b,note='石质靠背椅见于竹林底部两个方向，椅距按画面估计。')
    st.add(GROUP,'落竹叶和麦冬',t)


def install(st,m):
    path(st,m)
    grove(st,m)
