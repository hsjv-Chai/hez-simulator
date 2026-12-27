# SPDX-License-Identifier: GPL-3.0-or-later
"""Surveyed court cover, structure and field-side details.
All local dimensions use v1.2.0 world units (metres). Frame time codes are in notes.
"""
import math
from math import sin,cos,pi,sqrt
from kit import *

W,E=62.97,100.325
YN,PITCH=167.86,8.122
NB=12
YS=YN-NB*PITCH
STEEL='白色氟碳漆'
MESH='包塑围网'
SHEET='膜结构·暖白'
TRIM='膜结构·接缝'
SILVER='压顶·银灰'

def profile(t):
    w=1-t*t
    return (8.01+.31*(t+t*t)+8.14*w+2.69*t*t*w+
            1.52*t*w-1.4*t*t*w**2-1.43*t*w**3)

def edge(t,l):
    """Structural longitudinal line before introducing the scallop."""
    x=W+(E-W)*(.5+.5*t)
    y=YN-l*PITCH-.293*(t+1)+1.35*(1-t*t)*(1+.28*t)*(1-l/6)
    return Vector((x,y,profile(t)))

def fabric(t,l):
    v=edge(t,l)
    # Curved half-panel at the eave. Exact rib locations are invariant.
    s=l-math.floor(l)
    a=max(0,sin(pi*s))**.64
    v.x-=math.copysign(2.34*a*abs(t)**4,t)
    v.z+=a*(3.1*abs(t)**3.38+.069*(1-abs(t)))
    return v

def offset(v,z):
    return (v.x,v.y,v.z+z)

def sweep(batch,points,r,mat,n=8):
    """Closed, smooth pipe. Keep a transported normal through all sections."""
    p=[Vector(v)for v in points]
    vv=[];fs=[];axis=None
    for i,v in enumerate(p):
        w=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized()
        axis=(w.orthogonal() if axis is None else axis-w*axis.dot(w)).normalized()
        h=w.cross(axis)
        for k in range(n):
            a=2*pi*k/n
            vv.append(tuple(v+r*(axis*cos(a)+h*sin(a))))
            if i:
                j=(i-1)*n+k
                b=(i-1)*n+(k+1)%n
                fs.append((j,b,b+n,j+n))
    smooth=range(len(fs))
    fs.extend([tuple(reversed(range(n))),tuple(range(len(vv)-n,len(vv)))])
    batch.solid(vv,fs,mat,smooth)

def skin(b):
    # Single continuous cloth with a closed return below it, modelled on both sides.
    nx,ny=48,16*NB
    k=nx+1
    p=[fabric(-1+2*i/nx,j/16) for j in range(ny+1)for i in range(nx+1)]
    N=len(p)
    v=[tuple(q) for q in p]+[offset(q,-.046)for q in p]
    fs=[]
    for j in range(ny):
        for i in range(nx):
            h=j*k+i
            fs.append((h,h+k,h+k+1,h+1))
            fs.append((N+h+1,N+h+k+1,N+h+k,N+h))
    smooth=range(len(fs))
    ring=([j*k for j in range(ny)]+[ny*k+i for i in range(nx)]+
          [j*k+nx for j in range(ny,0,-1)]+[i for i in range(nx,0,-1)])
    for i,a in enumerate(ring):
        c=ring[(i+1)%len(ring)]
        fs.append((a,N+a,N+c,c))
    b.solid(v,fs,SHEET,smooth)

def structure(ref):
    sheet=Shape();skin(sheet)
    lip=Shape();ribs=Shape();posts=Shape();tie=Shape();mount=Shape()
    for i in range(NB+1):
        def p(t,lower=False):
            # Follow the steeper shoulder. A constant drop would leave
            # the outer tube up to 59.5 mm above the fabric near the eave.
            return offset(edge(t,i),-.985 if lower else -.154-.078*abs(t)**4)
        for lower,r in [(False,.129),(True,.114)]:
            sweep(ribs,[p(j/36,lower)for j in range(-36,37)],r,STEEL,10)
        for j in range(25):
            t=j/12-1
            ribs.rod(p(t),p(t,True),.050,STEEL,7)
            if j<24:ribs.rod(p(t,j%2==0),p(t+1/12,j%2!=0),.056,STEEL,7)
        # Clamps at each arch springing.
        for sign in (-1,1):
            v=edge(sign,i)
            mount.box(v.x,v.y,v.z-.232,.46,.39,.365,STEEL)
            mount.box(v.x,v.y,v.z-.498,.489,.444,.068,SILVER)
            for dy in (-.097,.097):
                mount.rod((v.x-.251,v.y+dy,v.z-.219),(v.x+.251,v.y+dy,v.z-.219),.038,SILVER,8)
        mid=edge(0,i)
        mount.rod(offset(mid,-.91),offset(mid,-2.035),.045,STEEL)
        mount.box(mid.x,mid.y,mid.z-2.05,1.014,.107,.065,SILVER)
        for sign in (-1,1):
            mount.box(mid.x+sign*.312,mid.y,mid.z-2.145,.297,.283,.161,'深色烤漆')
            mount.box(mid.x+sign*.312,mid.y,mid.z-2.227,.268,.25,.027,'灯罩')
            if i%2==0:tie.rod(offset(mid,-1.776),p(sign*.752,True),.010,SILVER,5)
        if not i:continue
        for sign in (-1,1):
            # Two curved struts rise from a single foot halfway between arches.
            a=edge(sign,i-1);b=edge(sign,i)
            center=(a+b)/2
            xx=center.x; yy=center.y
            posts.box(xx,yy,.171,.565,.987,.119,'灰混凝土')
            posts.box(xx,yy,.267,.484,.862,.073,SILVER)
            posts.box(xx,yy,.403,.395,.634,.221,STEEL)
            for pm,end in ((1,a),(-1,b)):
                path=[]
                for j in range(25):
                    u=j/24
                    y=yy+pm*(.081*(1-u)+(.5*PITCH)*u**1.54)
                    x=xx-sign*.055*sin(pi*u)
                    path.append((x,y,.307+u*(end.z-.666)))
                sweep(posts,path,.181,STEEL,12)
                for dx in (-.167,.167):
                    posts.rod((xx+dx,yy+pm*.351,.292),(xx+dx,yy+pm*.351,.37),.033,SILVER,6)
            sweep(lip,[offset(fabric(sign,i-1+j/32),-.069)for j in range(33)],.081,STEEL,8)
            v=(a+b)/2
            posts.box(v.x,v.y,v.z-.219,.328,PITCH+.025,.358,SILVER)
            posts.box(v.x,v.y,v.z-.045,.365,PITCH+.026,.058,STEEL)
            mount.box(v.x,v.y,v.z-.473,.192,.37,.165,'深色烤漆')
            mount.box(v.x,v.y,v.z-.555,.179,.344,.026,'灯罩')
        for j in range(1,6):
            l=i-1+j/6
            sweep(lip,[offset(fabric(t/24,l),.001)for t in range(-24,25)],.010,TRIM,5)
    for t in (-.5,0,.5):
        for dz in ((-.984,) if t==0 else (-.158,-.986)):
            tie.rod(offset(edge(t,0),dz),offset(edge(t,NB),dz),.086,STEEL)
    new=[]
    for part,title,z in [(sheet,'十二跨张拉膜 · 双侧弧口',12.),(lip,'分瓣收边与拼缝',10.1),
                         (ribs,'十三榀弧梁 · 双弦斜腹杆',12.),(posts,'两列分叉曲撑与锚脚',.12),
                         (tie,'纵向系杆与横索',13.),(mount,'柱头及顶灯',10.)]:
        obj=part.finish('J0·风雨球场 | '+title,ref,((W+E)/2,(YN+YS)/2,z))
        new.append(obj.name)
    d.objects[new[0]]['HZ2_拟合']='0130 / 0138 两次航拍的西侧接缝与端拱轮廓。跨距约 8.12 m。东侧回收量及支承断面为估计。'
    return new

def fence(ref):
    """Retain the two intermediate gate positions. Round posts and real diamond wire."""
    vi=set()
    for p in ref.data.polygons:
        if ref.data.materials[p.material_index].name==MESH:vi.update(p.vertices)
    assert len(vi)==12048
    trim(ref,lambda p,i:i in vi)
    rail=Shape();net=Shape()
    a,b=63.40,99.83
    y0,y1=70.276,167.492
    z0,z1=.192,3.585
    h=z1-z0
    panels=[]
    for x in (a,b):
        for lo,hi in [(y0,99.384),(104.398,132.227),(136.294,y1)]:
            panels.append((x,lo,0,1,hi-lo))
    for y in (y0,y1):panels.append((a,y,1,0,b-a))
    anchors=set()
    for x,y,dx,dy,L in panels:
        def loc(t,z,sh=0.0):return (x+t*dx+sh*dy,y+t*dy-sh*dx,z)
        count=math.ceil(L/3.32)
        for j in range(count+1):
            key=tuple(round(v,3)for v in loc(j*L/count,0))
            if key in anchors:continue
            anchors.add(key)
            rail.rod(loc(j*L/count,.104),loc(j*L/count,z1+.031),.054,MESH)
            rail.rod(loc(j*L/count,.114),loc(j*L/count,.195),.086,MESH)
            rail.rod(loc(j*L/count,z1+.015),loc(j*L/count,z1+.054),.061,MESH)
        for z,r in [(z1,.036),(z0,.021)]:
            rail.rod(loc(0,z),loc(L,z),r,MESH)
        # Reduced density makes the woven pattern editable at campus scale.
        for k in range(1,math.ceil((L+h)/.131)):
            start=k*.131-h
            A=max(0.,-start)
            B=min(h,L-start)
            if B-A<.004:continue
            net.rod(loc(start+A,z0+A,.003),loc(start+B,z0+B,.003),.0034,MESH,5)
            net.rod(loc(start+A,z1-A,-.003),loc(start+B,z1-B,-.003),.0034,MESH,5)
    r=rail.finish('J0·风雨球场 | 圆柱与两处侧向缺口',ref,(81,119,.12))
    n=net.finish('J0·风雨球场 | 菱形勾花网',ref,(81,119,.12))
    n['HZ2_估值']='现场近照 01400、01401。菱形方向与圆立柱有实拍，线径、孔径和未见段为简化。'
    return [r.name,n.name]

def equipment():
    items=[ob for ob in d.objects if ob.type=='MESH' and ob.data==d.objects['篮架'].data]
    assert len(items)==12
    # Maintain all twelve transforms, make the new frame a shared datablock.
    hoop=Shape()
    glass='玻璃·浅中性';green='包塑围网';ivory='象牙白·窗框';rim='红漆'
    # In the source, adjacent bases interpenetrated by ~0.29 m, and all feet
    # floated 0.10 m over the slab. The rectified rear foot clears its neighbour.
    for x in (-.32,.32):
        for y in (1.47,2.35):
            hoop.box(x,y,.022,.151,.151,.080,SILVER)
            hoop.rod((x,y,.060),(x,y,.129),.043,STEEL,8)
    hoop.box(0,1.905,.364,.895,1.108,.485,green)
    hoop.box(0,1.905,.616,.916,1.132,.046,STEEL)
    hoop.box(0,1.482,1.918,.293,.28,2.614,green)
    hoop.box(0,1.467,1.325,.365,.357,1.385,green)
    hoop.box(0,.788,3.257,.187,1.578,.173,green)
    hoop.box(0,.163,3.296,1.345,.159,.141,green)
    for s in (-1,1):
        hoop.rod((s*.098,1.46,2.398),(s*.586,.137,3.32),.045,green,8)
        hoop.rod((s*.121,1.42,2.85),(s*.606,.145,3.81),.039,green,8)
        hoop.rod((s*.085,1.55,1.68),(s*.281,2.29,.628),.041,SILVER,8)
    # Court boards are set to the existing layout. Additional training boards
    # are not inferred from partial game photographs.
    hoop.box(0,.054,3.477,1.766,.024,1.016,glass)
    for s in (-1,1):
        hoop.box(s*.89,.055,3.477,.045,.077,1.1,green)
        hoop.box(s*.302,.031,3.291,.038,.012,.478,ivory)
        hoop.box(0,.055,3.477+s*.53,1.78,.077,.047,green)
        hoop.box(0,.031,3.291+s*.22,.617,.012,.038,ivory)
    hoop.box(0,-.05,3.035,.18,.199,.069,rim)
    def ring(a,r,z):return (r*cos(a),-.367+r*sin(a),z)
    for j in range(32):
        hoop.rod(ring(j*pi/16,.228,3.037),ring((j+1)*pi/16,.228,3.037),.012,rim,8)
    for j in range(12):
        for k in range(6):
            for s in (-1,1):
                a=(j*2+(k%2))*pi/12
                hoop.rod(ring(a,.222-.014*k,3.022-.071*k),
                         ring(a+s*pi/12,.208-.014*k,2.951-.071*k),.0038,ivory,5)
    ob=hoop.finish('J0·篮架临时基准',items[0],(0,0,0))
    data=ob.data
    data.name='J0·风雨球场 | 共用篮架、篮网与落脚'
    for obj in items:
        obj.data=data
        obj['HZ2_校核']='沿用原位置。脚座落地并缩短，背靠背无穿插。'
    d.objects.remove(ob,do_unlink=True)
    return len(items)

def apply():
    original=d.objects['白色大跨膜顶 · 抛物线主拱']
    steel=d.objects['白色钢桁架 · 斜撑与拉杆']
    assert (len(original.data.vertices),len(steel.data.vertices))==(15326,23568)
    assert set(original.users_collection)==set(steel.users_collection)
    items=structure(original)
    park(original);park(steel)
    items+=fence(d.objects['棚下篮球场 · 篮筐与界线'])
    total=equipment()
    return dict(new=items,bays=NB,ribs=NB+1,pitch_m=PITCH,w_e_intersection=[W,E],
                west_eave_ys=[YS,YN],hoops=total,gate_gaps_m=[[99.384,104.398],[132.227,136.294]])
