# SPDX-License-Identifier: GPL-3.0-or-later
"""Suspended metal trunk lines, side branches, circular mouths and strips."""
from math import sin,cos,pi
from kit import Shape
import hall_current as h
from badminton_courts import strand

# The air distribution rhythm is independent of the eight rooflights.
# First two branches and east ends continue the visible spacing by inference.
DUCTS=(184.31,189.92,195.62,201.65,207.23,212.82,218.09,223.09,228.91,234.04)
OUTLETS=(186.54,192.21,198.06,203.77,209.041,214.45,219.421,224.81,230.46,235.93)
AXES=(60.12,65.108,70.459,75.884,81.158,86.338)
LOW=8.603


def _terminal(a,k,x,y):
    # Rolled, open bell and internal concentric vanes. The centre is recessed.
    z=LOW
    a.rod((x,y,z+.335),(x,y,z+.471),.214,k['灰框'],20)
    a.rod((x,y,z+.070),(x,y,z+.34),.201,k['灯盘'],24,.204)
    a.rod((x,y,z+.064),(x,y,z+.086),.208,k['白漆'],24)
    profile=[(.201,.085),(.213,.062),(.232,.042),(.264,.019),
             (.285,.014),(.288,.006),(.284,0.),(.263,.006),
             (.233,.026),(.206,.046),(.189,.068),(.189,.082)]
    def annulus(profile,m,n=24):
        ring=len(profile)
        vs=[]
        fs=[]
        for j in range(n):
            t=2*pi*j/n
            for i,(r,off) in enumerate(profile):
                vs.append((x+r*cos(t),y+r*sin(t),z+off))
                q=(j+1)%n
                l=(i+1)%ring
                fs.append((j*ring+i,j*ring+l,q*ring+l,q*ring+i))
        a.solid(vs,fs,m,range(len(fs)))
    annulus(profile,k['灯盘'])
    a.rod((x,y,z+.057),(x,y,z+.07),.183,k['截面'],20)
    annulus([(.129,.055),(.157,.024),(.157,.018),(.149,.017),(.118,.055)],k['灯盘'])
    annulus([(.084,.056),(.112,.019),(.105,.015),(.073,.041)],k['钢架'])
    a.rod((x,y,z+.027),(x,y,z+.059),.068,k['灯盘'],16)
    for dy in (-.105,0.,.105):
        rx=(.176**2-dy**2)**.5
        a.box(x,y+dy,z+.045,2*rx,.006,.013,k['护栏'])
    a.box(x+.20,y,z+.218,.03,.081,.108,k['接口'])
    strand(a,[(x+.218,y,z+.233),(x+.271,y,z+.187),(x+.306,y,z+.20),
              (x+.322,y,z+.258),(x+.332,y,z+.586),(x+.226,y,z+.667)],.006,k['机脚'])


def _trunks(a,k):
    for x in (59.1,88.503):
        a.box(x,210.44,9.856,.942,56.46,.877,k['银管'])
        for j in range(24):
            y=182.283+2.389*j
            a.box(x,y,9.856,.965,.035,.905,k['接口'])
            for side in (-1,1):
                xx=x+side*.471
                for dx in (.226,1.967):
                    a.rod((xx,y+dx,9.874),(xx+side*.01,y+dx,9.874),.042,k['截面'],10)
                if j<23:
                    a.box(xx,y+1.262,9.649,.024,.81,.19,k['接口'])
                    a.box(xx+side*.014,y+1.262,9.649,.01,.753,.13,k['孔隙'])
        # Pipe along the length and paired hangers at the roof shoes.
        a.rod((x,181.95,10.36),(x,238.7,10.36),.053,k['接口'])
        for v in h.TRUSS:
            for off in (-.434,.434):
                a.rod((x+off,v,10.298),(x+off,v,10.93),.011,k['灰框'])
    for i,(y,out) in enumerate(zip(DUCTS,OUTLETS)):
        a.box(73.80,y,9.51,29.80,.706,.482,k['银管'])
        for j in range(18):
            xx=59.843+j*1.638
            a.box(xx,y,9.510,.024,.748,.514,k['接口'])
            for x in (xx-.215,xx+.215):
                for side in (-1,1):
                    a.rod((x,y+side*.352,9.510),(x,y+side*.364,9.51),
                          .034,k['截面'],10)
                a.rod((x,y,9.266),(x,y,9.271),.029,k['截面'],8)
            if j%2==0:
                z=13.46-1.83*((xx-73.985)/15.825)**2
                for sign in (-1,1):
                    a.rod((xx,y+.297*sign,9.768),(xx,y+.297*sign,z-.47),.0085,k['灰框'],6)
                v=min(h.TRUSS,key=lambda v:abs(v-y))
                a.rod((xx,v,z-1.361),(xx,y,z-.468),.022,k['护栏'],8)
        for x in AXES:
            # Offset terminal supply, step-down from trunk to a thinner lateral.
            a.box(x,y+.367,9.328,.505,.363,.325,k['银管'])
            a.box(x,(y+out)/2+.321,9.211,.476,out-y-.138,.257,k['银管'])
            for t in (y+.598,out-.28):
                a.box(x,t,9.211,.492,.018,.276,k['接口'])
            a.box(x,out,9.189,.516,.52,.239,k['银管'])
            a.box(x,out+.235,9.193,.532,.032,.255,k['接口'])


def _lamps(a,k):
    # Three luminous ribs on each of the small square units, slanted inward.
    for x,sign in ((60.697,1),(87.278,-1)):
        for j in range(14):
            y=181.984+4.013*j
            for delta in (-.125,.125):
                a.rod((x,y+delta,9.228),(x,y+delta,10.54),.008,k['灰框'],6)
            z=9.068
            a.box(x,y,z+.193,.068,.293,.036,k['灰框'])
            for j2 in (-1,1):
                a.box(x,y+.163*j2,z+.062,.03,.017,.235,k['接口'])
            t=sign*.491
            def point(dx,dy,dz):
                return (x+cos(t)*dx-sin(t)*dz,y+dy,z+sin(t)*dx+cos(t)*dz)
            def slab(w,d,z,Z,m):
                def level(hh):
                    return [point(i*w,j*d,hh) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                a.shell(level(z),level(Z),m)
            slab(.212,.164,-.053,.052,k['接口'])
            slab(.191,.150,-.061,-.053,k['灰框'])
            for xx in (-.117,0.,.117):
                lo=[point(xx+i*.044,q*.132,-.075) for i,q in ((-1,-1),(1,-1),(1,1),(-1,1))]
                hi=[point(xx+i*.044,q*.132,-.061) for i,q in ((-1,-1),(1,-1),(1,1),(-1,1))]
                a.shell(lo,hi,k['钢架'])


def build(b):
    k=b.col
    a,boxes,lamps=Shape(),Shape(),Shape()
    _trunks(a,k)
    for v in OUTLETS:
        for x in AXES:
            _terminal(boxes,k,x,v)
    _lamps(lamps,k)
    for name,shape in [('两侧干管和横向支管',a),('吊式散流口与内格栅',boxes),
                       ('两侧悬吊矩形灯盘',lamps)]:
        b.add('拱下结构',name,shape,(74.,210.,9.),
              note='分支和散流口沿两组节距排布，保持与采光井独立。背面和两端按可见间距延续。')
    braces=Shape()
    for u in (60.13,65.108,70.459,75.884,81.158,86.338):
        z=13.46-1.83*((u-73.985)/15.825)**2-1.36
        braces.rod((u,182.468,z),(u,236.836,z),.046,k['钢架'],10)
        for j,(y,Y) in enumerate(zip(h.TRUSS,h.TRUSS[1:])):
            for s in (-1,1):
                braces.rod((u,y if s==1 else Y,z+.882),(u,(y+Y)/2,z),.017,k['钢架'],8)
    for x in (58.81,62.4,66.02,69.60,73.211,76.824,80.44,84.07,87.66):
        braces.rod((x,182.12,9.928),(x,237.84,9.928),.016,k['灰框'],8)
    b.add('拱下结构','纵向系杆和上部细管',braces,(73.,210.,11.3))
    return len(AXES)*len(OUTLETS)
