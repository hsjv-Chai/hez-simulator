# SPDX-License-Identifier: GPL-3.0-or-later
"""Arcade crossing the red play area, its glass storeys, and the green-glass north entrance."""
from math import sin, pi, cos
from kit import Shape
from survey_parts import cuboid
from international_parts import Face, frame, doors, partition, mat, glazing, gallery_wall, rail, paving, gutter
from international_wings import rainpipe
from international_street import FAR, squares, bars
ZONE='北院·连桥'
BLOCK='北院·玻璃厅'
LX,RX=-159.028,-155.874
A,B=FAR,140.455
FLOOR=.216
PASSAGES=((112.056,115.661),(118.069,121.65),(124.123,127.849),(130.183,133.795))
GRID=(A,116.758,122.589,128.485,134.408,B)


def wrapped_pier(g,m,low,high,padding):
    """Free-standing pier with a short stone foot and a creased impact sleeve."""
    cuboid(g,LX,low,.13,LX+.54,high,2.73,m.cream)
    cuboid(g,LX-.024,low-.022,.15,LX+.564,high+.022,.394,m.rise)
    # Round the four vertical edges. Shallow gathers tighten towards the corner seam.
    cx,cy=LX+.27,(low+high)*.5
    half=(high-low)*.5-.004
    ring=[]
    for j in range(4):
        for i in range(4):
            a=(j+i/3)*pi*.5
            u,v=cos(a),sin(a)
            x=(.265 if j in (0,3) else -.265)+.037*u
            y=half*(1 if j<2 else -1)+.037*v
            ring.append((x,y,u,v))
        for i in range(1,10):
            t=1-i/5
            ring.append(((.265*t,-.302,-.265*t,.302)[j],
                         (half+.037,half*t,-half-.037,-half*t)[j],u,v))
    points,faces=[],[]
    n=len(ring)
    for j in range(57):
        h=j/56
        for i,(x,y,u,v) in enumerate(ring):
            pinch=(1-h)**4+h**4
            r=.005*sin(61*h+.59*i+cy)*pinch-.016*pinch**7
            points.append((cx+x+u*r,cy+y+v*r,.386+1.346*h))
            if j:
                a=(j-1)*n+i
                b=(j-1)*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(56*n,57*n))))
    g.solid(points,faces,padding,range(len(faces)-2))


def arcade(st,m):
    g,s,b,k=Shape(),Shape(),Shape(),Shape()
    # A through arcade in both directions. Only the two ends close against doors.
    padding=mat('架空层炭灰软包',(.089,.079,.095),.473,detail=64,variation=.12)
    paint=mat('地砖边界旧红漆',(.451,.021,.037),.61,detail=94,variation=.37)
    east=Face('E',RX)
    west=Face('W',LX)
    holes=[(a,b,.103,2.699) for a,b in PASSAGES]
    gallery_wall(g,east,m,A,134.866,.089,3.29,holes,base=3.117,depth=.215)
    for j,(a,u) in enumerate(zip((A,115.661,121.65,127.849,133.795),
                                   (112.056,118.069,124.123,130.183,134.869))):
        y=GRID[j]
        low,high=max(a,y-.289),min(u,y+.27)
        cuboid(g,RX-.41,a,.087,RX-.19,u,2.72,m.cream)
        cuboid(g,RX-.426,a,.13,RX-.402,u,.346,m.rise)
        if j not in (0,4):
            wrapped_pier(g,m,low,high,padding)
            cuboid(g,RX-.578,low,.13,RX-.375,high,2.724,m.cream)
            cuboid(g,RX-.598,low-.02,.13,RX-.391,high+.02,.346,m.rise)
            frame(k,east,m,(a+.052,u-.038,.486,1.584),1,d=.085,
                  metal=m.steel,glass=m.fog,rim=.062,depth=.119)
        else:
            cuboid(g,LX,low,.13,RX-.374,high,2.73,m.cream)
            f=Face('N' if not j else 'S',high if not j else low)
            doors(k,f,m,LX+.633,RX-.999,FLOOR,2.235,style='panel',d=.052)
            f.slab(g,LX+.632,RX-.998,.031,-.011,FLOOR+.053,2.23,m.iron)
            for x in (LX+.283,RX-.738):
                f.box(k,x,.024,1.337,.073,.05,2.246,m.iron)
            f.box(k,(LX+RX-.455)/2,.024,2.457,RX-LX-.947,.05,.074,m.iron)
            rainpipe(k,f,m,RX-.566,FLOOR,2.697)
    for a,u in PASSAGES:
        x,y=(LX+RX)*.5,(a+u)*.5
        k.rod((x,y,2.647),(x,y,2.69),.151,m.alloy,24)
        k.rod((x,y,2.635),(x,y,2.651),.137,m.band,24)
        for side in (LX-.328,RX-.082):
            for l,r in ((a+.042,a+.51),(a+.736,u-.117)):
                cuboid(s,side-.024,l,FLOOR-.003,side+.024,r,FLOOR+.0016,paint)
    rainpipe(k,east,m,111.158,FLOOR,3.147)
    paving(s,m,LX-.424,A,RX+.01,B,FLOOR,.571,start=(LX,A))
    gutter(s,m,west,A,B,.504,FLOOR,.138)
    # North return bay, glazed on the field side.
    rect=(134.746,140.284,1.022,2.711)
    west.infill(g,134.31,B,.061,3.193,[rect],m.cream)
    frame(k,west,m,rect,4,(),glass=m.glass)
    east.slab(g,134.35,B,-.003,-.283,.068,3.142,m.cream)
    cuboid(g,LX,134.379,.132,RX,134.626,2.916,m.cream)
    # Vertical screen on the rear and wrap-around metal base on the exposed jambs.
    for x in (LX+.079,RX-.093):
        b.box(x,134.737,1.416,.024,.041,2.401,m.iron)
    st.add(ZONE,'架空四通道与石墙转角',g)
    st.add(ZONE,'桥下分缝地砖',s)
    st.add(ZONE,'外侧玻璃展板与端门',k)
    st.add(ZONE,'玻璃厅侧边嵌条',b)


def bridge(st,m):
    g,k,s=Shape(),Shape(),Shape()
    west,east=Face('W',LX),Face('E',RX)
    inner=mat('连廊深灰框',(.053,.068,.076),.35,.344)
    glass=glazing('廊桥高窗',(.174,.222,.25),.755,.077)
    for z,h in ((2.685,3.264),(6.549,7.04),(10.285,11.369)):
        if z<3:
            cuboid(g,LX-.012,A,z,RX-.192,134.853,h,m.cream)
            cuboid(g,LX-.012,134.853,z,RX+.008,B,h,m.cream)
        else:
            cuboid(g,LX,A,z,RX,B,11.114 if z>10 else h,m.cream)
    for i,(left,right) in enumerate(zip(GRID,GRID[1:])):
        a,b=left+.279,right-.261
        for z,Z in ((3.254,6.554),(7.035,10.292)):
            for face in (west,east):
                if face==west:
                    frame(k,face,m,(a,b,z,Z),6,(z+1.091,Z-.905),d=-.098,metal=inner,
                          glass=glass,rim=.051)
                    face.box(g,left+.01,-.19,(z+Z)*.5,.54,.38,Z-z,m.cream)
                    face.box(k,(a+b)/2,-.292,z+1.043,b-a,.042,.062,m.alloy)
                    face.box(k,(a+b)/2,-.292,z+.112,b-a,.042,.046,m.alloy)
                    for j in range(1,41):
                        face.box(k,a+(b-a)*j/41,-.289,z+.589,.021,.024,.924,m.alloy)
                else:
                    outs=[]
                    for u in (left+1.266,left+3.884):
                        for offset in (0.,.795):
                            for level in (z+1.261,z+2.044):
                                rec=(u+offset,u+offset+.647,level,level+.636)
                                outs.append(rec)
                                frame(k,face,m,rec,1,d=-.135,metal=m.green,rim=.036)
                    face.infill(g,left,right,z,Z,outs,m.brick,.283)
            # The window rhythm is carried by two returns and an open span.
            east.box(g,left+.087,-.231,(z+Z)/2,.361,.368,Z-z,m.brick)
    west.slab(g,B-.271,B,.004,-.365,2.683,11.319,m.cream)
    west.box(g,(A+B)*.5,.038,6.925,B-A-.683,.084,.103,m.silver)
    # Low white parapet, horizontal guard and open, fixed red sun-breakers.
    cuboid(g,LX+.036,A+1.623,11.117,RX-.037,B-1.623,11.177,m.asphalt)
    for face in (east,west):
        start=A-2.912 if face is west else A
        face.slab(g,start,B,.007,-.223,11.109,12.155,m.cream)
        face.slab(g,start,B,.042,-.258,12.137,12.205,m.step)
        for i in range(3):
            h=12.325+.173*i
            face.rod(s,(start+.025,-.112,h),(B-.039,-.112,h),.017 if i<2 else .029,m.steel,12)
        n=25 if face is west else 23
        for i in range(n):
            face.box(s,start+.126+(B-start-.247)*i/(n-1),-.112,12.433,.034,.038,.471,m.steel)
    # Fixed steel pergola. The poles are on the inside of the parapet.
    for u in (LX+.314,RX-.314):
        for y in [A+.078+(B-A-.156)*i/10 for i in range(11)]:
            s.box(u,y,12.776,.089,.105,2.701,m.lacquer)
            s.box(u,y,11.496,.137,.164,.11,m.iron)
        s.box(u,(A+B)/2,13.995,.087,B-A,.119,m.rafter)
        s.box(u,(A+B)/2,13.754,.048,B-A,.06,m.lacquer)
    for i in range(75):
        y=A+.061+i*(B-A-.122)/74
        s.box((LX+RX)/2,y,14.081,RX-LX+.909,.064,.062,m.lacquer)
    for y in GRID[1:-1]:
        west.box(k,y,.091,6.748,.29,.176,.219,m.iron)
        west.box(k,y,.184,6.754,.241,.017,.165,m.band)
    st.add(ZONE,'白色连廊过梁和背立面',g)
    st.add(ZONE,'两层落地格窗及内栏杆',k)
    st.add(ZONE,'廊顶红色固定百叶与护栏',s)


def sail(g,m,x,y,X,Y,z,depth,tint,nx=20,ny=15):
    """Tensioned woven fabric, lifted corners and soft deflection between the fixed rails."""
    def at(i,j):
        u,v=i/nx,j/ny
        return (x+(X-x)*u+.246*(1-2*u)*sin(pi*v),
                y+(Y-y)*v+.143*(1-2*v)*sin(pi*u),
                z-depth*(.693*sin(pi*u)+.307*sin(pi*v))+.021*cos(pi*6*v))
    fabric(g,m,at,tint,nx,ny)


def fabric(g,m,at,tint,nx,ny):
    vs=[at(i,j) for i in range(nx+1) for j in range(ny+1)]
    faces=[]
    for i in range(nx):
        for j in range(ny):
            b=i*(ny+1)+j
            faces.append((b,b+ny+1,b+ny+2,b+1))
    g.solid(vs,faces,tint,range(len(faces)))
    for i in (0,nx):
        for j in range(ny):
            g.rod(at(i,j),at(i,j+1),.018,m.iron,6)
    for j in (0,ny):
        for i in range(nx):
            g.rod(at(i,j),at(i+1,j),.018,m.iron,6)


# The east hedge supports a shallow, asymmetric span. The two halves share a centre cable.
BLUE_X=-142.884
BLUE_Y=(122.91,128.104,133.913)


def blue_point(u,v):
    i=int(v>=.5)
    a=2*v-i
    y=BLUE_Y[i]*(1-a)+BLUE_Y[i+1]*a
    return ((RX+.212)*(1-u)+(BLUE_X-.38)*u+.192*(1-2*u)*sin(a*pi),
            y+.119*(1-u)+.287*(1-2*v)*sin(pi*u),
            5.584-1.536*u-1.048*sin(pi*u)-.219*sin(pi*a))


def blue_cloth():
    """Transmit daylight through the weave while keeping the underside blue."""
    from international_weather import tint
    mat_blue=mat('蓝色张拉遮阳布',(.006,.087,.272),.835,detail=74,variation=.23)
    tint(mat_blue,'ib_weather_fabric',2.19,(.373,.406,.487),(.34,2.43,.725),(.23,.621))
    t=mat_blue.node_tree
    if not t.nodes.get('ib_blue_weave'):
        bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
        sheer=t.nodes.new('ShaderNodeBsdfTranslucent')
        sheer.location=(110.,458.)
        for key in ('Base Color','Normal'):
            t.links.new(bs.inputs[key].links[0].from_socket,
                        sheer.inputs['Color' if key=='Base Color' else key])
        mix=t.nodes.new('ShaderNodeMixShader')
        mix.name='ib_blue_weave'
        mix.location=(320.,172.)
        mix.inputs[0].default_value=.217
        out.location=(565.,172.)
        t.links.new(bs.outputs[0],mix.inputs[1])
        t.links.new(sheer.outputs[0],mix.inputs[2])
        t.links.new(mix.outputs[0],out.inputs[0])
    return mat_blue


def blue(st,m):
    g,s=Shape(),Shape()
    nx,ny=40,36
    fabric(g,m,lambda i,j:blue_point(i/nx,j/ny),blue_cloth(),nx,ny)
    for j in (3,18,30):
        for i in range(nx):
            g.rod(blue_point(i/nx,j/ny),blue_point((i+1)/nx,j/ny),
                  .014 if j==18 else .008,m.iron,6)
    patina=mat('旧柱箍',(.302,.151,.072),.652,detail=44,variation=.886)
    for j,b in enumerate(BLUE_Y):
        # Three tall white tubes outside the fence, distinct from the five padded court uprights.
        s.rod((BLUE_X,b,.096),(BLUE_X,b,4.137),.106,m.cream,18)
        for h in (3.373,3.607,4.076):
            s.rod((BLUE_X,b,h),(BLUE_X,b,h+.051),.115,m.rise,18)
            if h<4.:
                s.box(BLUE_X-.107,b,h+.034,.029,.089,.099,patina)
                s.rod((BLUE_X-.136,b,h+.042),(BLUE_X-.111,b,h+.042),.017,m.steel,8)
        s.rod((BLUE_X,b,4.107),blue_point(1,j/2),.016,m.iron,8)
        x,y,z=blue_point(0,j/2)
        s.box(RX+.046,y,z,.112,.217,.256,m.alloy)
        s.rod((RX+.082,y,z-.038),(x,y,z),.028,m.iron,8)
    st.add(ZONE,'蓝色遮阳布与边索',g)
    st.add(ZONE,'蓝篷三根白柱与墙上固定座',s,
           note='东沿三柱与蓝布高低差取自两侧画面。布面弧度和固定件为近似。')


def glass_front(st,m):
    g,k,s=Shape(),Shape(),Shape()
    f=Face('S',B)
    L,R=-183.599,-154.032
    left,right=-174.484,-168.78
    mid=(left+right)/2
    holes=[]
    squares(k,f,m,holes,(-179.13,-176.166,-167.461,-164.543),1.69,first=4.317,H=1.736,pitch=3.888)
    for x in (-179.13,-176.166,-167.461):
        bars(k,f,m,x,1.71,holes)
    for z in (2.094,5.602,9.525,13.411):
        for x in (-161.474,-160.598):
            rec=x-.291,x+.291,z,z+.497
            holes.append(rec)
            partition(k,f,m,rec,1,opaque=True)
    holes.append((left,right,.099,14.418))
    holes.extend((LX+.204,RX-.194,z,Z) for z,Z in
                 ((3.218,6.567),(7.025,10.302),(11.146,14.279)))
    holes.append((RX-.194,R,11.165,14.721))
    gallery_wall(g,f,m,L,R,.03,14.677,holes,depth=.416)
    f.infill(g,L,R,.033,14.659,holes,m.cream,.013,-.413)
    f.slab(g,L-.036,LX+.272,.029,-.748,14.632,15.411,m.brick)
    f.slab(g,L-.076,LX+.289,.079,-.82,15.339,15.471,m.band)
    f.infill(g,left,right,.052,3.136,[(mid-.816,mid+.816,FLOOR,2.619)],m.cream)
    doors(k,f,m,mid-.816,mid+.816,FLOOR,2.619,style='panel',metal=m.teal)
    f.slab(g,left-.13,right+.14,3.322,-.125,.101,FLOOR,m.ground)
    f.box(g,mid,3.008,FLOOR+.002,4.709,.614,.017,m.paving[2])
    for x in (left+.263,right-.263):
        f.rod(k,(x,2.97,FLOOR),(x,2.97,3.097),.195,m.cream,24)
        f.rod(k,(x,2.97,FLOOR),(x,2.97,FLOOR+.09),.224,m.silver,24)
    for side,x in (('W',left+.008),('E',right-.008)):
        frame(k,Face(side,x),m,(B-2.841,B,FLOOR,3.041),3,(1.162,2.233),
              metal=m.iron,glass=m.glass,rim=.023,depth=.037)
    # The projecting floor edge sits behind both of the free-standing sports-court poles.
    reach=3.252
    f.rod(s,(left+.076,reach+.069,3.181),(right-.106,reach+.069,3.181),.059,m.band,20)
    for j in range(5):
        x=left+.123+1.334*j
        f.rod(s,(x,reach+.069,3.181),(x+.025,reach+.069,3.181),.067,m.alloy,18)
        f.rod(s,(x,reach-.01,3.188),(x,reach+.084,3.188),.021,m.alloy,8)
    # Continuous mint glass over three floor edges and the front returns.
    tint=glazing('薄荷绿反光玻璃',(.164,.482,.362),.492,.053)
    shaded=glazing('挑厅下层茶青玻璃',(.058,.179,.126),.674,.071)
    for i in range(3):
        z=3.074+i*3.906
        f.slab(g,left-.078,right+.078,reach,-.176,z-.047,z+.559,m.cream)
        f.slab(g,left+.094,right-.094,reach-.095,-.054,z+.535,z+.578,m.silver)
        for face,a,b in ((Face('S',B-2.839),left+.097,right-.097),
                         (Face('E',right-.107),B-2.839,B),(Face('W',left+.107),B-2.839,B)):
            frame(k,face,m,(a,b,z+.569,z+3.907),6 if face.ns else 3,(z+1.664,z+3.348),
                  d=-.049,metal=m.green,glass=tint if i else shaded,rim=.052)
            rail(s,m,face,a,b,.329,z+.458,n=5 if face.ns else 3,h=1.23)
            # The lowest glazed return remains open to the court behind the stainless rails.
            if i:
                for j in range(7):
                    face.box(s,(a+b)/2,.154,z+.621+.134*j,b-a,.044,.044,m.green)
        if i==0:
            for q in range(3):
                x=left+.256+q*1.812
                f.box(k,x+.853,2.657,z+2.413,1.71,.042,1.328,m.fog)
    f.slab(g,left-.126,right+.126,reach+.038,-.108,14.738,15.319,m.band)
    f.slab(g,left-.049,right+.049,reach-.041,-.059,15.313,15.371,m.asphalt)
    rainpipe(s,f,m,left-.115,.239,13.83)
    st.add(BLOCK,'北翼四开间与门厅悬挑白板',g)
    st.add(BLOCK,'薄荷绿玻璃及两根白色圆柱',k)
    st.add(BLOCK,'门厅绕角栏杆及遮片',s)


def install(st,m):
    arcade(st,m)
    bridge(st,m)
    blue(st,m)
    glass_front(st,m)
