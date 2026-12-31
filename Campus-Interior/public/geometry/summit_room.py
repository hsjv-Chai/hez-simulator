# SPDX-License-Identifier: GPL-3.0-or-later
"""Upper lantern. Three-part writing bands wrap around all four corner piers."""
from math import cos, sin, tau, pi
from random import Random
from mathutils import Vector
from kit import Shape
from survey_parts import beam, cuboid, ball, transform, place
from summit_parts import (TOP, S, N, E, W, UPRIGHT, fastener, globe, pipe, smooth)

def paving(st,p,ink):
    floor,edge,tiles,marks=[Shape() for _ in range(4)]
    for x,y,X,Y in ((-2.749,-2.79,2.749,S),(-2.749,S,W,N),
                    (E,S,2.749,N),(-2.749,N,2.749,2.79)):
        cuboid(floor,x,y,TOP-.174,X,Y,TOP-.024,p['lime'])
        cuboid(floor,x,y,TOP-.024,X,Y,TOP-.014,p['joint'])
    for x,y,X,Y in ((W-.044,S-.041,E+.044,S+.021),(W-.044,N-.018,E+.044,N+.045),
                    (W-.04,S,W+.017,N),(E-.011,S,E+.042,N)):
        cuboid(edge,x,y,TOP-.194,X,Y,TOP-.012,p['lime'])
        cuboid(edge,x,y,TOP-.012,X,Y,TOP+.0063,p['iron'])
    # The south glass cheek now runs to the floor-level trim.
    ink.patch((W+.019,N-.022,TOP-.185),(1,0,0),UPRIGHT,E-W-.038,.167,'tile',562)
    # Clip the original module at all edges rather than adding a full strip
    # across the centre of the opening.
    rng=Random(9417)
    for i in range(-5,5):
        for j in range(-5,5):
            x,y=i*.596-.038,j*.599-.014
            X,Y=x+.596,y+.599
            rects=((x,y,X,min(Y,S)),(x,max(y,N),X,Y),
                   (x,max(y,S),min(X,W),min(Y,N)),(max(E,x),max(y,S),X,min(Y,N)))
            for a,b,c,d in rects:
                a,b=max(a,-2.641),max(b,-2.732)
                c,d=min(c,2.641),min(d,2.732)
                if c-a<.007 or d-b<.007:
                    continue
                cuboid(tiles,a+.0017,b+.0017,TOP-.014,c-.0017,d-.0017,TOP,
                       p[rng.choice(('tile','tile','light','worn','tile','light'))])
                if min(c-a,d-b)>.22:
                    ink.patch((a+.003,b+.003,TOP+.00081),(1,0,0),(0,1,0),c-a-.006,d-b-.006,'floor',i*59+j)
    # Scuffs near the margins, shallow chips and the square recess at the last tread.
    for i in range(206):
        x,y=rng.uniform(W-.25,E+.09),rng.uniform(S-.136,S-.029)
        if i>85:
            x,y=rng.uniform(W-.149,W-.055),rng.uniform(S-.045,N+.045)
        if i>150:
            y=rng.uniform(-1.94,1.64)
            x=rng.choice((-1.,1.))*rng.uniform(2.304,2.463)
        ball(marks,x,y,TOP+.00014,rng.uniform(.003,.025),rng.uniform(.003,.016),
             .00051,p[rng.choice(('joint','bed','base','worn'))],6,3)
    marks.box(2.30,1.953,TOP+.006,.061,.059,.012,p['edge'])
    marks.box(2.30,1.953,TOP+.013,.047,.046,.0031,p['black'])
    for name,g in (('回形楼板',floor),('洞口压条',edge),('方砖与裁角',tiles),('磨耗与方槽',marks)):
        st.add('顶层地面',name,g)

def _panel(g,p,ink,origin,u,w,h,mat,seed,coverage=1.,faint=False):
    a,r,z=Vector(origin),Vector(u),Vector(UPRIGHT)
    n=r.cross(z)
    mid=a+r*w*.5
    beam(g,mid-z*.003-n*.012,mid+z*(h+.003)-n*.012,w,.024,p[mat],across=r)
    for corner in (.034,w-.034):
        for height in (.036,h-.036):
            fastener(g,a+z*height+r*corner,n,p,.0094)
    beam(g,a+n*.0007,a+r*w+n*.0007,.002,.005,p['glint'],across=n)
    ink.patch(a+n*.0014+r*.008+z*.006,r,z,w-.016,h*coverage-.012,'window' if faint else 'panel',seed)

def windows(st,p,ink):
    for i in range(4):
        frame=place(0,0,0,pi*.5*i)
        glass,metal,wall,lamps,bands=[Shape()for _ in range(5)]
        dep=2.736 if i%2==0 else 2.644
        half=1.948 if not i%2 else 1.951
        width=2.633 if not i%2 else 2.722
        # The tall clear panes meet at the centre. The three inset writing
        # panels have their own joints, independent of the glazing behind them.
        # Transom levels fitted to both reverse views of the high windows.
        heights=(20.61,21.562,22.588,23.785,24.8,25.659,26.518,27.377,28.199)
        for j,(lo,hi) in enumerate(zip(heights,heights[1:])):
            wide=j>3
            w=width if wide else 2.081
            count=4 if wide else 2
            for k in range(count):
                x=w*(2*(k+.5)/count-1)
                glass.box(x,-dep,(hi+lo)/2,2*w/count-.005,.012,hi-lo,p['frost' if wide else 'glass'])
                if k:
                    metal.box(x-w/count,-dep+.007,(hi+lo)/2,.008,.017,hi-lo,p['edge'])
            if j:
                metal.box(0,-dep+.045,lo,w*2,.14,.104,p['alum'])
                metal.box(0,-dep+.122,lo-.053,w*2,.026,.018,p['seal'])
                metal.box(0,-dep+.12,lo+.055,w*2,.024,.009,p['edge'])
                if wide:
                    # Folded external cap and narrow top and bottom drip
                    # edges. Share the inside frame instead of a deep shelf.
                    metal.box(0,-dep-.029,lo,w*2,.013,.108,p['alum'])
                    for side in (-1,1):
                        metal.box(0,-dep-.03,lo+side*.051,w*2,.025,.012,p['edge'])
                    for k in range(4):
                        metal.box((k-1.5)*w*.5,-dep-.038,lo,.009,.008,.102,p['seal'])
                for x in (-w+.254,.006,w-.255):
                    metal.box(x,-dep+.116,lo,.009,.009,.105,p['edge'])
        # Shallow raised aluminium sill and two shims, exposed below the lower fascia.
        metal.box(0,-dep+.097,TOP+.051,4.05,.243,.102,p['alum'])
        metal.box(0,-dep+.205,TOP+.104,4.03,.022,.012,p['edge'])
        metal.box(0,-dep+.096,TOP+.111,4.02,.071,.016,p['seal'])
        panel_depth=dep-.143
        u=frame.to_3x3()@Vector((-1,0,0))
        for j in range(3):
            start=half-2*j*half/3
            _panel(bands,p,ink,frame@Vector((start-.004,-panel_depth,21.519)),
                   u,2*half/3-.008,1.109,('band','wave','band','jade')[(i+j)%4],i*60+j)
            for z,h in ((20.731,.778),(22.68,1.038)):
                ink.patch(frame@Vector((start-.008,-dep+.010,z)),u,UPRIGHT,
                          2*half/3-.016,h,'window',i*18+j+round(z*10),
                          opacity=.45 if z>22 else .782)
        if i==3:
            # Several much heavier strokes survive across this particular
            # pane. Only the location, size and ink colour are retained.
            for y,h,w,d,idx in ((-.127,20.971,1.051,.485,0),(-.91,22.681,.539,.341,1),
                                (-1.591,21.109,.668,.124,3)):
                ink.patch((-dep+.0118,y,h),(0,1,0),UPRIGHT,w,d,'accent',idx)
            for y,h,w,d,idx in ((-1.33,21.951,.67,.211,3),(-.424,21.995,.46,.133,9),
                                (.078,21.934,.478,.214,2),(.926,21.952,.421,.231,5)):
                ink.patch((-panel_depth+.003,y,h),(0,1,0),UPRIGHT,w,d,'accent',idx)
            ink.patch((-2.349,1.944,22.531),(0,0,-1),(1,0,0),.912,.327,'accent',11)
            ink.patch((-2.351,1.943,21.475),(0,0,-1),(1,0,0),.259,.309,'accent',5)
        if i==2:
            ink.patch((1.261,panel_depth-.0028,22.104),(-1,0,0),UPRIGHT,.73,.227,'accent',7)
        for j,s in enumerate((-1,1)):
            # Corner sides run all the way from tile level to the white ring.
            wall.box(s*2.312,-dep+.268,22.482,.648,.725,3.779,p['jade'])
            size=dep-1.948-.038
            right=frame.to_3x3()@Vector((0,-s,0))
            for k,(z,h) in enumerate(((TOP+.021,.89),(21.519,1.107),(22.634,1.528))):
                a=frame@Vector((s*half,-1.946-(size if s<0 else 0),z))
                _panel(bands,p,ink,a,right,size,h,('jade','band','river')[(i+k+j)%3],i*26+k+j*5,coverage=.364 if k==2 else 1.)
        wall.box(0,-2.207,24.099,4.422,.464,.406,p['lime'])
        wall.box(-2.118,-2.118,26.026,.352,.352,4.246,p['lime'])
        if i==2:
            globe(lamps,(1.062,-1.976,24.10),(0,1,0),p,empty=True)
        else:
            for x in ((-.978,1.061) if i!=1 else (-1.044,1.097)):
                globe(lamps,(x,-1.976,24.115),(0,1,0),p,.194,stem=(.141,.272,None,.334)[i])
        for label,obj in (('窗扇',glass),('银边与细缝',metal),('白梁与柱',wall),('灯位',lamps)):
            st.add('四面玻璃',str(i+1)+' · '+label,transform(obj,frame))
        st.add('青玻留言面',str(i+1)+' · 三片窗带与包柱',bands)
    g=Shape()
    # Mount the white riser in front of the post, clear of both beam
    # faces. A black sleeve enters the soffit and a collar clips to the post.
    x,y=1.879,1.914
    pipe(g,[(x,y,27.741),(x,y,24.409),
            *smooth((x,y,23.999),(x,y,23.941),(x,y+.081,23.941)),
            (x,y+.166,23.941)],.053,p['plastic'],24)
    for z in (24.474,26.431):
        g.rod((x,y,z-.022),(x,y,z+.022),.058,p['putty'],24)
        g.rod((x,y,z-.019),(x,y,z+.017),.059,p['topcoat'],24)
        g.rod((x+.022,y+.027,z),(1.952,1.988,z),.014,p['alum'],12)
        fastener(g,(x-.042,y-.039,z),(-.707,-.707,0),p,.005)
    g.rod((x,y,27.705),(x,y,27.739),.078,p['seal'],28)
    g.rod((x,y,27.68),(x,y,27.715),.056,p['putty'],24)
    st.add('四面玻璃','转角立管',g)

def ceiling(st,p):
    sky,grille=Shape(),Shape()
    h=27.889
    for s in (-1,1):
        sky.box(s*2.151,0,h,1.168,5.56,.317,p['soffit'])
        sky.box(0,s*2.156,h,3.138,1.178,.317,p['soffit'])
        grille.box(s*1.566,0,27.986,.061,3.141,.081,p['edge'])
        grille.box(0,s*1.566,27.986,3.141,.061,.081,p['edge'])
        grille.box(s*.522,0,28.012,.030,3.104,.043,p['post' if s==-1 else 'putty'])
        grille.box(0,s*.522,28.012,3.104,.052,.043,p['post'])
    # Lining and glazing stops hide the gap between the steel frame and soffit.
    for sign in (-1,1):
        sky.box(sign*1.519,0.,27.865,.116,3.134,.267,p['return'])
        sky.box(0.,sign*1.542,27.865,2.931,.048,.267,p['return'])
        grille.box(sign*1.454,0.,28.003,.039,3.102,.058,p['edge'])
        grille.box(0.,sign*1.513,28.003,2.931,.042,.058,p['edge'])
        grille.box(sign*.522,0,27.986,.021,3.035,.012,p['alum' if sign==1 else 'edge'])
        grille.box(0,sign*.522,27.986,2.951,.036,.012,p['alum'])
    for i in range(-1,2):
        for j in range(-1,2):
            grille.box(i*1.044,j*1.044,28.045,1.037,1.037,.016,p['sky'])
    st.add('九格顶窗','深窗套',sky)
    st.add('九格顶窗','暗框与九片顶玻',grille)
