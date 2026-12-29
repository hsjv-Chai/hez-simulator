# SPDX-License-Identifier: GPL-3.0-or-later
"""Repeatable construction details for the classroom galleries. The wall faces south."""
from math import ceil, floor, pi, sin, cos, tau
from random import Random
from kit import Shape
from survey_parts import cuboid as span, beam, require

WAIST=1.222
SKIRT=.106
PITCH=.660
BATTEN=.084

def softbox(g,x,y,z,w,d,h,r,mat):
    # Radius only on the four vertical arrises; top and bottom remain flat.
    pts=[]
    for u,v,k in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)):
        for j in range(3):
            a=pi/2*(k+j/2)
            pts.append((x+u*(w/2-r)+r*cos(a),y+v*(d/2-r)+r*sin(a)))
    g.shell([(a,b,z-h/2)for a,b in pts],[(a,b,z+h/2)for a,b in pts],mat)

def beam_y(g,x,y0,y1,z,w,h,cut,mat):
    # End view from +Y. A small bevel leaves a bright line on the lower edges.
    a=w*.5
    profile=[(-a,z+h),(a,z+h),(a,z+cut),(a-cut,z),(-a+cut,z),(-a,z+cut)]
    g.shell([(u+x,y0,v)for u,v in profile],[(u+x,y1,v)for u,v in profile],mat)

def deck(g,m,a,b,y0,y1,axis,z,phase,width):
    # Two rows with a single unbroken joint. Small real joints reveal the cast bed.
    lo,hi=axis-width,axis+width
    assert y0<lo<hi<y1
    span(g,a,y0,z-.021,b,y1,z-.0021,m['line'])
    edges=[a]+[phase+PITCH*k for k in range(ceil((a+.019-phase)/PITCH),
            floor((b-.019-phase)/PITCH)+1)]+[b]
    for l,r in zip(edges,edges[1:]):
        for u,v in ((lo,axis),(axis,hi)):
            span(g,l+.0010,u+.00102,z-.008,r-.0010,v-.00102,z,m['tile'])
    for u,v in ((y0,lo),(hi,y1)):
        for i in range(0,len(edges)-1,3):
            span(g,edges[i]+.0007,u,z-.009,edges[min(i+3,len(edges)-1)]-.0007,v,z,m['black'])
    return len(edges)-1

def soffit(g,m,a,b,y0,y1,z,piers):
    # z is the underside. Shorten battens only where they meet the column returns.
    span(g,a,y0,z+.050,b,y1,z+.077,m['shadow'])
    for u in [y0+.011,y1-.011]:
        g.box((a+b)*.5,u,z+.030,b-a,.022,.056,m['sill'])
    n=round((b-a)/BATTEN)
    rng=Random(131)
    for j in range(n):
        x=a+(j+.5)*(b-a)/n
        start=max([y0+.017]+[v-.003 for l,r,v in piers if l-.017<x<r+.017])
        beam_y(g,x,start,y1-.014,z,.034,.052,.00165,m['batten'+str(rng.randrange(4))])
    return n

def lights(g,m,a,b,y0,y1,z,phase,piers):
    # Thin transverse reflector with two sockets, a single frosted tube and return clips.
    count=0
    step=3.16
    for k in range(ceil((a+.57-phase)/step),floor((b-.36-phase)/step)+1):
        x=phase+k*step
        start=max([y0]+[v+.012 for l,r,v in piers if l-.037<x<r+.037])
        y=.5*(start+y1)
        w=min(1.214,y1-start-.073)
        h=z-.040
        g.box(x,y,z-.005,.065,w,.028,m['al'])
        g.box(x,y,z-.021,.054,w-.066,.006,m['steel'])
        for v in (y-w/2+.023,y+w/2-.023):
            g.box(x,v,h+.010,.071,.049,.064,m['end'])
            g.box(x,v,h+.026,.056,.020,.067,m['al'])
            g.rod((x,v,h-.023),(x,v,h-.020),.004,m['steel'],10)
        g.rod((x,y-w/2+.035,h-.001),(x,y+w/2-.035,h-.001),.015,m['light'],16)
        for v in (y-.36*w,y+.36*w):
            g.box(x,v,z-.016,.073,.012,.023,m['al'])
        count+=1
    return count

def bricks(g,m,x0,y0,x1,y1,z,height=WAIST,cap=True,base=True,seed=0,mitre=(False,False),raise_toe=0.):
    # Directed segment: the finished face looks to the right of the segment.
    length=((x1-x0)**2+(y1-y0)**2)**.5
    if length<.01:return
    dx,dy=(x1-x0)/length,(y1-y0)/length
    def block(a,b,t,k,p,q,mat):
        if b-a<.002:return
        # Recess the bedding and mitre each tile at a corner. Otherwise the cross
        # section of the bedding on one face can obscure the other row of tiles.
        left=mitre[0] and a<.0024
        right=mitre[1] and b>length-.0024
        points=((a-k*left,k),(b+k*right,k),(b+t*right,t),(a-t*left,t))
        require(points[1][0]>points[0][0] and points[2][0]>points[3][0],'Short return')
        g.shell(*[[(x0+x*dx+d*dy,y0+x*dy-d*dx,H) for x,d in points]for H in (p,q)],mat)
    low=SKIRT if base else 0.
    high=height-(.021 if cap else 0.)
    if base:block(0,length,-.034,.014,z-.004,z+low+raise_toe,m['sill'])
    if cap:block(0,length,-.027,.012,z+high,z+height,m['sill'])
    block(0,length,-.031,-.004,z+low-.001,z+high,m['bed'])
    courses=max(1,round((high-low)/.073))
    p=(high-low)/courses
    rng=Random(int(seed*133+length*971))
    # Centre the bond so the corner never has a sliver less than a quarter brick.
    offset=.5*(.111-length%.111) if any(mitre) else 0.
    for j in range(courses):
        u=-.111*(j%2)-offset
        q=z+low+p*j
        while u<length:
            a,b=max(0.,u)+.0023,min(length,u+.222)-.0023
            block(a,b,-.010,rng.uniform(-.0005,.00055),q+.0018+(raise_toe if j==0 else 0.),q+p-.0018,
                  m['brick'+str(rng.randrange(6))])
            u+=.222

def reveal(g,m,a,b,y,z,ceiling,depth=.13):
    # Visible edge on a closed wall between openings, including its black datum.
    if b-a<=.008:return
    span(g,a,y+.013,z+.010,b,y+depth,ceiling,m['lime'])
    span(g,a,y+.005,z+WAIST-.005,b,y+.025,ceiling,m['lime'])
    bricks(g,m,a,y,b,y,z,seed=int(a*100))

def pier(g,m,a,b,front,back,z,top,css=True):
    # Warm tile below the narrow coping wraps onto both sides of the reveal.
    # The brick street face is deliberately left visible.
    if css:
        span(g,a+.023,front+.018,z-.005,b-.023,back-.018,top,m['brick3'])
    for x0,y0,x1,y1 in [(b,back,a,back),(a,back,a,front),(b,front,b,back)]:
        bricks(g,m,x0,y0,x1,y1,z,seed=int(a*10),mitre=(y0==back,y1==back))
    span(g,a+.002,front+.002,z+WAIST,b-.002,back-.002,top,m['lime'])
    span(g,a-.010,front-.005,z+WAIST-.021,b+.010,back+.008,z+WAIST-.001,m['sill'])

def sill(g,m,a,b,y,z,h=.858):
    # Soldier tiles laid crosswise under the aluminium runners.
    bricks(g,m,a,y,b,y,z,height=h-.021,cap=False,seed=int(b*19))
    span(g,a,y-.011,z+h-.022,b,y+.241,z+h-.006,m['bed'])
    count=max(1,round((b-a)/.062))
    for i in range(count):
        l=a+i*(b-a)/count
        span(g,l+.0014,y-.014,z+h-.023,l+(b-a)/count-.0014,y+.217,z+h,m['brick'+str((i*7+3)%6)])
    span(g,a,y+.092,z+h,b,y+.223,z+h+.009,m['edge'])

def casement(g,m,a,b,y,z,h,panes,variant=0,base=.858):
    """Two-depth sliding lights, a low bank of obscure glass, and rails."""
    sill(g,m,a,b,y,z,base)
    low,mid,top=z+base,z+1.321,z+h
    span(g,a,y+.008,top,b,y+.28,top+.083,m['lime'])
    for x in (a+.024,b-.024):
        g.box(x,y+.135,(low+top)*.5,.048,.229,top-low,m['lime'])
    a+=.047;b-=.047
    w=b-a
    for x in (a+.025,b-.025):
        g.box(x,y+.15,(low+top)/2,.05,.143,top-low,m['al'])
    for t,d in ((low+.032,.058),(mid,.084),(top-.032,.064)):
        g.box((a+b)/2,y+.148,t,w,.158,d,m['al'])
    for t in (.091,.128,.167):
        g.box((a+b)/2,y+t,mid+.046,w,.012,.015,m['steel'])
    for t in (.097,.162):
        g.box((a+b)/2,y+t,top-.063,w,.02,.018,m['edge'])
    g.box((a+b)/2,y+.225,low+(top-low)*.5,w,.027,top-low-.041,m['shadow'])
    for j in range(panes*6):
        v=(j+.5)/(panes*6)
        if .22+.029*(variant%4)<v<.75-.02*(variant%3):continue
        g.box(a+v*w,y+.197+.006*(j%2),(mid+top)*.5,w/(panes*6)+.002,.015,top-mid-.027,m['felt'])
    step=(w-.096)/panes
    for j in range(panes):
        x=a+.048+(j+.5)*step
        g.box(x,y+.122,(low+mid)*.5,step-.020,.019,mid-low-.071,m['jade'])
        if j:
            g.box(x-step/2,y+.122,(low+mid)*.5,.045,.092,mid-low-.052,m['al'])
        f=y+.093+.047*(j%2)
        u=(top+mid)*.5
        g.box(x,f+.013,u,step-.046,.013,top-mid-.125,m['glass'])
        for k in (-1,1):
            t=x+k*(step/2-.018)
            g.box(t,f,u,.036,.042,top-mid-.085,m['al'])
            g.box(t-k*.019,f+.002,u,.007,.017,top-mid-.13,m['edge'])
        for t in (mid+.062,top-.078):
            g.box(x,f,t,step-.067,.046,.041,m['al'])
        if j%2==0:
            g.box(x+step/2-.017,f-.024,mid+.226,.022,.018,.125,m['steel'])
            g.box(x+step/2-.018,f-.033,mid+.236,.012,.004,.078,m['edge'])

def casing(g,m,a,b,y,z,h,depth=.202):
    for x in (a+.002,b-.002):
        g.box(x,y+.073,z+h/2,.066,depth,h,m['wood'])
        g.box(x,y-.020,z+h*.5,.078,.023,h+.006,m['wood'])
    for top in (2.246,h-.021):
        g.box((a+b)/2,y+.068,z+top,b-a,.149,.063,m['wood'])
    g.box((a+b)/2,y-.019,z+h-.015,b-a+.094,.023,.076,m['wood'])

def classroom_door(g,m,a,b,y,z,h,pair):
    casing(g,m,a,b,y,z,h)
    w=b-a
    span(g,a,y+.019,z,b,y+.275,z+.022,m['sill'])
    span(g,a+.033,y+.091,z+2.26,b-.033,y+.107,z+h-.038,m['pane'])
    g.box((a+b)/2,y+.080,z+1.098+h*.5,.046,.064,h-2.28,m['wood'])
    for x in (a+.073,b-.073):
        for t in (.209,1.601,2.095):
            g.rod((x,y+.028,z+t),(x,y+.028,z+t+.079),.009,m['steel'],10)
    count=2 if pair else 1
    for j in range(count):
        x=a+.04+(w-.08)*(j+.5)/count
        d=(w-.08)/count
        for t,height in ((.817,1.581),(2.069,.313)):
            g.box(x,y+.076,z+t,d-.005,.058,height,m['door'])
        for k in (-1,1):
            g.box(x+k*(d/2-.084),y+.076,z+1.762,.162,.058,.322,m['door'])
        g.box(x,y+.083,z+1.759,d-.19,.015,.326,m['pane'])
        for v in (1.613,1.905):g.box(x,y+.045,z+v,d-.304,.028,.026,m['wood'])
        for k in (-1,1):
            g.box(x+k*(d/2-.165),y+.045,z+1.759,.031,.029,.317,m['wood'])
        side=1 if j==0 else -1
        kx=x+side*(d/2-.100)
        g.box(kx,y+.044,z+.98,.049,.018,.187,m['steel'])
        g.rod((kx,y+.052,z+1.041),(kx,y-.024,z+1.041),.014,m['steel'])
        g.rod((kx,y-.02,z+1.041),(kx-side*.132,y-.02,z+1.041),.012,m['steel'])
        g.rod((kx,y+.02,z+.933),(kx,y+.046,z+.933),.013,m['edge'])


def petal(g,m,x,y,z,dx,dz,w,h):
    # Cast trefoil: three slightly cupped, ribbed leaves, not round medallions.
    length=(dx*dx+dz*dz)**.5
    dx/=length;dz/=length
    side=[(.089,.023),(.389,.103),(.674,.215),(.871,.339),(.964,.470),
          (.965,.594),(.874,.715),(.661,.824),(.366,.909),(.126,.968)]
    outline=[(-u,v)for u,v in side]+[(0.,1.)]+list(reversed(side))
    def ring(q,s):
        return [(x+(dx*(.5+(v-.5)*s)*h-dz*u*w*s),
                 y+q,z+(dz*(.5+(v-.5)*s)*h+dx*u*w*s)) for u,v in reversed(outline)]
    # One casting. Share the rim with the sloping face instead of internal caps.
    n=len(outline)
    vs=ring(-.007,1)+ring(.005,1)+ring(.011,.767)
    faces=[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for k in (0,n) for i in range(n)]
    faces.extend((tuple(reversed(range(n))),tuple(range(2*n,3*n))))
    g.solid(vs,faces,m['leaf'],smooth=range(2*n))
    beam(g,(x+.05*dx*h,y+.011,z+.05*dz*h),
         (x+.86*dx*h,y+.011,z+.86*dz*h),.005,.004,m['vein'],(0,1,0))

def fencing(g,m,a,b,y,z,*,wall=.104,top=1.143,baskets=False,split=None):
    # Clear breaks in ground floor rails at the actual stair openings.
    n=split or max(1,round((b-a)/.393))
    pitch=(b-a)/n
    mid=top-.266
    x=(a+b)*.5;w=b-a
    g.box(x,y,z+wall/2,w,.143,wall,m['sill'])
    g.box(x,y,z+wall-.014,w+.004,.161,.038,m['sill'])
    g.box(x,y,z+mid-.015,w,.059,.044,m['iron'])
    g.box(x,y,z+top-.025,w,.084,.050,m['rail'])
    g.box(x,y,z+top-.051,w,.064,.012,m['iron'])
    for k in range(n+1):
        u=a+pitch*k
        g.box(u,y,z+(wall+top)*.5,.028,.031,top-wall-.006,m['iron'])
        g.box(u,y,z+top-.031,.009,.093,.066,m['iron'])
        if k==n:break
        count=4 if pitch>.39 else 3
        for j in range(1,count):
            g.box(u+j*pitch/count,y,z+(mid+wall)*.5,.018,.023,mid-wall-.014,m['iron'])
        # The heart-shaped lobes touch the mid rail and the top leaf meets the cap.
        pt=(u+pitch*.5,y+.004,z+mid+.049)
        petal(g,m,*pt,0,1,.052,.172)
        for side in (-1,1):
            petal(g,m,*pt,side,-.092,.052,min(.136,.34*pitch))
        g.rod((pt[0],y-.011,z+mid+.047),(pt[0],y+.021,z+mid+.047),.013,m['vein'],10)
        g.box(pt[0],y,z+mid+.028,.022,.025,.054,m['iron'])
    for sign in (-1,1):
        p=x+sign*(w*.5-.008)
        g.box(p,y,z+top-.039,.019,.126,.117,m['rail'])
        for t in (-1,1):
            g.rod((p,y+.047,z+top-.04+t*.034),(p-sign*.018,y+.047,z+top-.04+t*.034),.007,m['steel'],8)
    if baskets:
        # Keep the outside wire baskets registered to the new rail. One shelf at each third.
        from southwalk import _Builder,_basket
        tmp=_Builder()
        for j in range(3):
            u=a+.034+(w-.068)*j/3
            v=a+.034+(w-.068)*(j+1)/3
            _basket(tmp,u+.017,v-.017,top,m['iron'],m['steel'],False)
        gap=len(g.verts)
        g.verts.extend((u,y+v,z+h) for u,v,h in tmp.v)
        for face,mat in zip(tmp.f,tmp.i):
            mtl=tmp.materials[mat]
            if mtl not in g.mats:g.mats.append(mtl)
            g.indices.append(g.mats.index(mtl));g.smooth.append(False)
            g.faces.append(tuple(j+gap for j in face))
    return n

def blade(g,m,x,y,z):
    # Projecting vertical enamel plate with a pale trim and a small botanical device.
    # No fictitious room or class assignments.
    origin=z+1.942
    span(g,x-.022,y-.018,origin-.255,x+.022,y+.023,origin+.255,m['steel'])
    for h in (origin-.15,origin+.15):
        g.box(x,y-.033,h,.017,.103,.023,m['steel'])
    center=y-.129
    g.box(x,center,origin,.019,.217,.448,m['label'])
    for s in (-1,1):
        u=x+s*.010
        g.box(u,center,origin,.0025,.204,.435,m['green'])
        g.box(u+s*.0016,center,origin-.145,.0013,.155,.0038,m['label'])
        for k in range(18):
            a,b=k*tau/18,(k+1)*tau/18
            p=lambda q:(u+s*.002,center+.030*cos(q),origin+.157+.030*sin(q))
            g.rod(p(a),p(b),.00155,m['label'],5)
        for angle in (0,2.12,-2.12):
            f=lambda v:(u+s*.002,center+sin(angle)*v,origin+.157+cos(angle)*v)
            g.rod(f(.001),f(.018),.0067,m['label'],7,.0024)
    # Clear-front notice pocket, backing, two mounting caps. Its paper insert is removable.
    g.box(x,y-.006,z+1.468,.124,.021,.421,m['steel'])
    g.box(x,y-.018,z+1.468,.11,.005,.405,m['pane'])
    for h in (1.275,1.66):
        g.rod((x,y-.024,z+h),(x,y-.016,z+h),.0052,m['al'],8)

def service(g,m,x,y,ceiling,body=True):
    # A short conduit and bracket. Relative placement along the bay is approximate.
    z=ceiling-.421 if body else ceiling-.196
    g.box(x,y-.014,z,.09,.032,.139,m['al'])
    g.box(x,y-.156,z-.017,.056,.281,.031,m['al'])
    g.box(x,y-.275,z+.010,.051,.048,.067,m['al'])
    g.rod((x,y-.046,z-.029),(x,y-.046,ceiling+.015),.009,m['edge'])
    pts=[(x,y-.041,z-.028),(x,y-.060,z-.058),(x,y-.112,z-.076),
         (x,y-.184,z-.077),(x,y-.256,z-.042),(x,y-.276,z+.032)]
    for a,b in zip(pts,pts[1:]):g.rod(a,b,.0068,m['edge'],8)
    if body:
        softbox(g,x,y-.274,z+.084,.133,.085,.072,.011,m['iron'])
        g.rod((x-.058,y-.274,z+.085),(x-.083,y-.274,z+.085),.029,m['edge'],14)
        g.rod((x-.083,y-.274,z+.085),(x-.085,y-.274,z+.085),.017,m['pane'],14)

def pipe(g,m,x,y,z,h):
    g.rod((x,y,z+.015),(x,y,h+.012),.039,m['pipe'],16)
    for t in (.126,1.175,2.771):
        if z+t+.05>h:continue
        g.rod((x,y,z+t-.014),(x,y,z+t+.014),.046,m['steel'],16)
        g.box(x,y-.048,z+t,.038,.052,.022,m['steel'])
