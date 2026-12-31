# SPDX-License-Identifier: GPL-3.0-or-later
"""Junfu Gym. Keep the v1.2 facade, roof drains, parapet and inner ceiling.
Only the folded metal skin changes. Dimensions in metres on the gym axes.
"""
from kit import *
from math import atan2,ceil

refname='坡屋面 · 立边咬合与檐沟'
origin=Vector((74.625847,47.535843,0.0))
rot=Matrix.Rotation(atan2(.917,51.743),3,'Z')
# Half spans. The upper hip line is pulled in to clear the high indoor purlins.
A,B,Z=25.87555,17.36717,16.25694
a,b,z=22.90,13.22,20.61
g,h=a-b,21.40
vent_x=-16.64

def world(p):
    return origin+rot@Vector(p)

def remove_old_skin(o):
    old=o.data
    picked=set()
    local=[rot.transposed()@(o.matrix_world@v.co-origin) for v in old.vertices]
    for p in old.polygons:
        # Vertical flashing on the outer wall uses the seam material too.
        xyz=[local[i]for i in p.vertices]
        if (p.material_index==5 or
            (p.material_index==6 and all(abs(v.x)<26.3 and abs(v.y)<18.1 for v in xyz)) or
            p.material_index==9):
            picked.update(p.vertices)
    remain=trim(o,lambda v,i:i in picked)
    o['HZ2_屋盖原网格']=old.name
    old.use_fake_user=True
    if any(p.material_index in (5,9) for p in o.data.polygons):
        raise RuntimeError('roof trim')
    return remain

def skin(sheet,metal):
    # Counter-clockwise plan. Same vertex at each matching hip intersection.
    sz=[(-1,-1),(1,-1),(1,1),(-1,1)]
    low=[(i*A,j*B,Z)for i,j in sz]
    knee=[(i*a,j*b,z)for i,j in sz]
    ridge=[(-g,0,h),(g,0,h)]
    outer=low+knee+ridge
    fs=[(i,(i+1)%4,4+(i+1)%4,4+i)for i in range(4)]+[
        (4,5,9,8),(5,6,9),(6,7,8,9),(7,4,8)]
    bottom=[tuple(10+i for i in reversed(f))for f in fs]
    skirt=[(i,10+i,10+(i+1)%4,(i+1)%4)for i in range(4)]
    sheet.solid([world(p)for p in outer]+[world((x,y,H-.049))for x,y,H in outer],
                fs+bottom+skirt,metal)
    return low,knee,ridge

def crown(frame,m,low,knee,ridge):
    def bar(u,v,r,lift):
        frame.rod(world(u)+Vector((0,0,lift)),world(v)+Vector((0,0,lift)),r,m,12)
    for i in range(4):
        bar(low[i],knee[i],.056,.025)
        bar(knee[i],ridge[int(i in (1,2))],.105,.038)
        bar(knee[i],knee[(i+1)%4],.039,.016)
        bar(low[i],low[(i+1)%4],.037,-.014)
    bar(*ridge,.105,.042)

def ribs(frame,m):
    """Fold ridges run with the fall line and terminate on each diagonal hip."""
    count=0
    for is_end in (True,False):
        U,V,u,v=(B,A,b,a) if is_end else (A,B,a,b)
        def pt(t,r,H):
            return world((sgn*r,t,H)if is_end else (t,sgn*r,H))
        for sgn in (-1,1):
            n=ceil(2*U/.286)
            for k in range(1,n):
                t=U*(2*k/n-1)
                f=min(1.,(U-abs(t))/(U-u))
                if f>.015:
                    frame.rod(pt(t,V,Z+.008),pt(t,V+f*(v-V),Z+f*(z-Z)+.008),.014,m,6)
                    count+=1
                if abs(t)>=u-.04:continue
                tstop=abs(t)+g if is_end else max(0,abs(t)-g)
                zstop=h-(h-z)*tstop/b if not is_end else h-(h-z)*(tstop-g)/b
                frame.rod(pt(t,v,z+.01),pt(t,tstop,zstop+.01),.014,m,6)
                count+=1
    return count

def hatch(frame,lip,dark):
    # The dark panel sits on the north pitch, not under the eaves.
    def plate(center,along,rise,width,length,thick,mat):
        t,v=along.normalized(),rise.normalized()
        w=t.cross(v)
        def corners(s):
            return [world(center+t*i*width/2+v*j*length/2+w*s*thick/2)
                    for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        frame.shell(corners(-1),corners(1),mat)
    U=Vector((1,0,0))
    R=Vector((0,B-b,Z-z)).normalized()
    N=U.cross(R)
    y=16.57
    c=Vector((vent_x,y,Z+(B-y)*(z-Z)/(B-b)))
    plate(c+.065*N,U,R,1.28,1.47,.116,lip)
    plate(c+.129*N,U,R,1.005,1.21,.019,dark)
    for i in range(6):
        plate(c+N*.145+R*(.155+.077*i),U,R,.91,.025,.025,lip)
    plate(c+N*.192+R*.769,U,Vector((0,1,-.15)),.95,.68,.058,lip)
    # Small pale capping plate on the opposite pitch.
    R=Vector((0,b,h-z)).normalized()
    N=U.cross(R)
    plate(Vector((-6.67,-2.84,h-2.84*(h-z)/b))+.071*N,U,R,1.82,.42,.08,lip)

def apply():
    s=activate('01')
    ref=s.objects[refname]
    mate=scene('31').objects['合 · '+refname]
    assert ref.parent==mate.parent
    metal,seam,dark=(ref.data.materials[i] for i in (5,6,9))
    old={}
    for number,o in (('31',mate),('01',ref)):
        activate(number)
        old[o.name]=remove_old_skin(o)
        assert old[o.name]>7000 and max((o.matrix_world@v.co).z for v in o.data.vertices)<17.65
    sheet,frame,fold,flashing=(Shape()for _ in range(4))
    rings=skin(sheet,metal)
    crown(frame,seam,*rings)
    cnt=ribs(fold,seam)
    hatch(flashing,seam,dark)
    obs=[]
    for work,label in zip([sheet,frame,fold,flashing],
                          ['双折坡金属外皮','折线与四角压脊','立边咬合','北坡检修口与坡面盖板']):
        o=work.finish('J0·君复·'+label,ref,world((0,0,Z)),mate.users_collection)
        o['HZ2_范围']='据航拍校正外形。折线标高为影像拟合，保留檐沟和室内界面，检修口细部为估计。'
        obs.append(o.name)
    return dict(objects=obs,removed_vertices=old,upper_span=[2*a,2*b],
                ridge_length=2*g,seam_count=cnt,hatch_x=vent_x)
