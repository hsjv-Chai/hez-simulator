# SPDX-License-Identifier: GPL-3.0-or-later
"""Occupied south classroom. Timber easels, display sheets and the two work groups."""
from math import cos,sin,pi
from kit import Shape
from survey_parts import ball,beam
from ib_parts import B,Face,finish,lum
z=B[3]


def presentation(g,m,f,x,d,h,w,H,j):
    """Block out the visible layouts only, with no invented text or identifiable people."""
    f.box(g,x,d,h,w,.027,H,m.china)
    def patch(u,v,width,height,tint,offset):
        f.box(g,x+u*w,d+.015+.0005*offset,h+v*H,width*w,.001,height*H,tint)
    if j%2:
        patch(-.03,.125,.831,.447,m.grey,1)
        patch(.006,.21,.77,.239,m.chalk,2)
        for i in range(7):
            patch((i-3)*.092,.133,.069,.159,m.green,3)
        patch(-.097,-.063,.742,.031,m.birch,3)
    else:
        patch(.0,.033,.917,.702,m.chalk,1)
        patch(.0,-.198,.884,.156,m.border[0],2)
        for i in range(3):
            patch(-.29+.281*i,.049,.239,.341,m.birch if i!=1 else m.red,3)
            for n in range(3):
                patch(-.29+.281*i,.177-n*.112,.201,.068,m.alloy,4)
    for i in range(4):
        patch(-.121,-.344-i*.024,.667,.009,m.silver,5)


def stand(g,m,x,j):
    y=51.227
    for dx in (-.379,.379):
        beam(g,(x+dx,y+.222,z+.012),(x+dx*.184,y-.077,z+1.504),.047,.036,m.oak)
    beam(g,(x,y-.464,z),(x,y-.058,z+1.535),.056,.034,m.oak)
    g.box(x,y+.069,z+.892,1.067,.127,.056,m.birch)
    g.box(x,y-.048,z+1.317,.072,.035,.814,m.birch)
    g.box(x,y+.087,z+1.533,.201,.052,.062,m.oak)
    presentation(g,m,Face('N',y),x,.055,z+1.223,1.104,.609,j)


def chair(g,m,x,y,side,swivel):
    black=m.wrought
    for j in range(5 if swivel else 4):
        if swivel:
            a=2*pi*j/5
            u,v=x+.302*cos(a),y+.302*sin(a)
            g.rod((u,v,z+.078),(x,y,z+.141),.024,black)
            g.rod((u-.024,v,z+.039),(u+.023,v,z+.039),.039,m.foot)
        else:
            u,v=x+(-1)**j*.21,y+(-1)**(j//2)*.201
            g.rod((u,v,z+.012),(x+.81*(u-x),y+.85*(v-y),z+.455),.017,m.steel)
    if swivel:
        g.rod((x,y,z+.129),(x,y,z+.451),.044,black)
    back=m.shadow if swivel else m.cream
    ball(g,x,y,z+.459,.251,.238,.045,back,14,7,power=.422)
    ball(g,x,y+.236*side,z+(.841 if swivel else .709),.247,.051,.371 if swivel else .226,back,12,8,power=.383)
    for s in (-1,1):
        g.rod((x+s*.224,y+.047*side,z+.469),(x+s*.224,y+.147*side,z+.713),.016,black if swivel else m.steel)
        g.box(x+s*.224,y+.038*side,z+.693,.054,.299,.038,black if swivel else m.red)


def install(st,m):
    g,s,k=Shape(),Shape(),Shape()
    for j,x in enumerate((-154.116,-152.691,-151.36,-149.88,-148.47,-146.922,-145.448)):
        stand(s,m,x,j)
    for j,y in enumerate((54.026,56.726)):
        x=-148.305
        g.box(x,y,z+.741,4.638,1.283,.056,m.birch if j else m.cream)
        g.box(x,y,z+.989,4.621,.034,.451,m.silver)
        for dx in (-2.261,-.764,.764,2.261):
            g.box(x+dx,y,z+.383,.048,1.209,.724,m.band)
            g.box(x+dx,y,z+.937,.031,1.173,.339,m.grey)
            for sign in (-1,1):
                g.box(x+dx,y+.558*sign,z+.021,.077,.076,.042,m.foot)
        for i in range(3):
            cx=x+(i-1)*1.526
            side=-1 if (i+j)%2 else 1
            g.box(cx-.493,y+.277*side,z+.786,.285,.053,.036,m.iron)
            for offset in range(3):
                g.box(cx+.331,y+.329*side,z+.776+.011*offset,.294,.209,.009,m.chalk)
            chair(k,m,cx+.1,y+.949*side,side,i==1)
    x,y=-153.129,54.243
    g.box(x,y,z+.747,2.19,.879,.075,m.walnut)
    g.box(x,y+.379,z+.488,2.098,.086,.417,m.oak)
    for side in (-1,1):
        g.box(x+side*.91,y,z+.367,.327,.809,.711,m.walnut)
    chair(k,m,x,y-.747,-1,True)
    leather=finish('黑皮革',(.035,.028,.025),.476,detail=67)
    for j in range(3):
        v=55.481+j*.761
        ball(k,-155.321,v,z+.338,.443,.39,.194,leather,12,9,power=.27)
        ball(k,-155.639,v,z+.617,.122,.389,.407,leather,12,9,power=.361)
    for v in (55.011,57.476):
        ball(k,-155.351,v,z+.479,.392,.104,.269,leather,10,7,power=.33)
    for j,x in enumerate((-151.785,-150.71)):
        f=Face('S',58.455)
        f.box(s,x,.02,z+.061,.957,.161,.119,m.alloy)
        f.box(s,x,-.031,z+1.061,.021,.019,2.034,m.steel)
        presentation(s,m,f,x,.054,z+1.099,.886,1.94,j)
        f.box(s,x,.056,z+2.077,.916,.038,.026,m.grey)
    st.add('上层·办公室','分隔工位与木桌',g)
    st.add('上层·办公室','临窗画架与两块展板',s,note='按实拍保留画架和展板的位置、版式和色块，图文细节尚不可读。')
    st.add('上层·办公室','转椅与三座沙发',k)
