# SPDX-License-Identifier: GPL-3.0-or-later
"""Sparse, forked winter shrubs at the two ends of the stone seat.

In the orbit of the pine, daylight passes through the bare lower stems of
two clipped shrubs. From the left most of the seat back is exposed. The
foliage only closes at the top. Above-ground fork placement is estimated.
"""
from math import pi, tau, sin, cos
from mathutils import Vector
from kit import d, scene
from gallery_surface import PREFIX, Finish
from gallery_hedge import _Hedge, _LEAF, _SMALL, _BASIC, _Z, _radial
from survey_parts import require

# Label, root, radii, top, angle, branch count, retained proportion, leaf colour.
SITES = (
    ('松后青篱',-75.114,111.558,.541,.456,1.41,.732,8,.841,'绿'),
    ('岸缘红篱',-75.962,111.596,.46,.361,1.47,.913,8,.562,'红'),
    ('圈旁半篱',-76.609,111.041,.378,.421,1.347,.611,7,.762,'黄'),
    ('松下萌蘖',-74.457,112.028,.511,.414,1.058,1.539,7,.732,'黄'),
    ('篱下枝',-74.843,111.307,.427,.414,.942,1.238,6,.512,'绿'),
    ('松下赤芽',-74.201,111.733,.535,.394,1.5,1.114,8,.431,'红'),
    ('松下横枝',-74.283,112.243,.605,.451,1.09,.528,7,.677,'绿'),
    ('凳端红梢',-72.819,115.593,.378,.384,1.672,.834,5,.314,'红'),
    ('背石疏叶',-73.421,113.51,.348,.245,.764,.276,5,.657,'红'),
    ('凳后青篱',-72.81,114.561,.525,.598,1.377,-1.245,6,.901,'绿'),
    ('凳端新枝',-72.67,115.057,.421,.443,1.167,-.953,7,.537,'黄'),
    ('石后红梢',-72.58,113.417,.37,.454,1.267,.286,5,.432,'红'),
    ('石旁枝',-72.726,112.938,.285,.373,.795,1.532,4,.373,'红'),
)
COLOURS = {
    '绿':(('修剪',2),('修剪',4),('金边',1),('金边',2),('修剪',5),
          ('金边',4),('紫叶',1),('金边',5),('修剪',8)),
    '红':(('紫叶',0),('紫叶',1),('紫叶',4),('紫叶',5),('紫叶',6),
          ('紫叶',7),('紫叶',3),('修剪',7),('修剪',8)),
    '黄':(('修剪',1),('金边',0),('金边',1),('金边',2),('金边',3),
          ('金边',4),('金边',5),('金边',6),('金边',7)),
}
NOTE = '绕拍中松树与救生圈之间的两丛灌木，低处通透、主枝外露。坐像另一侧的灌木较疏。修剪尺度与叶量估计。'


class Hedge(_Hedge):
    def grow(self,rx,ry,rz):
        n,density,red = self.habit
        rng = self.rng
        u = rng.uniform
        height = rz*2.
        def scale(a,t,z):
            return Vector((cos(a)*rx*t,sin(a)*ry*t,z*height))

        def spray(start,end,a,index):
            # Red growth is retained on the outermost pair of buds.
            self.stem(start,end,.00209,.00089,5)
            if u(0.,1.)>density:
                return
            k = rng.randint(5,9) if not red else rng.randint(8,12)
            for j in range(k):
                phase = a+2.399968*j+u(-.154,.154)
                t = .274+.717*(j+u(.018,.99))/k
                opening = u(-.698,.197)+.736*t
                col = rng.choice((2,3,3,4,5,5,6,7,8) if red else (0,1,2,2,3,4,4,5,6))
                if t>.859 and index%4==0:
                    col = 7 if j%2 else 8
                self.blade(start.lerp(end,t),phase,opening,col,_BASIC if t<.736 else _SMALL)

        for i in range(n):
            a = tau*(i+u(-.23,.24))/n
            reach = u(.515,.844) if i%4 else u(.111,.347)
            foot = scale(a,u(.041,.207),-.048)
            joint = scale(a+u(-.26,.26),reach*.516,u(.173,.331))
            neck = scale(a+u(-.19,.19),reach*.698,u(.398,.531))
            diameter = u(.013,.026)*min(1.,height)
            self.stem(foot,joint,diameter,.0158,10)
            self.stem(joint,neck,.0167,.0128,8)
            # The cut through a limb is often lower than the outer buds.
            stop = neck+_Z*u(.039,.133)
            self.stem(neck,stop,.0127,.0104,7)
            for k in range(6):
                branch = a+(k-2)*u(.16,.389)
                p = neck.lerp(joint,u(.39,.985) if k in (0,4,5) else u(.035,.293))
                h = u(.725,.974)-abs(k-2)*u(.026,.123)
                r = min(1.036,reach+u(.021,.36))
                mid = scale(branch+u(-.23,.23),.862*r,h*u(.757,.918))
                top = scale(branch,r,h)
                self.stem(p,mid,.0091,.0054,7)
                self.stem(mid,top,.0058,.0034,6)
                for j in range(5):
                    y = (j+u(.029,.953))/5.
                    start = mid.lerp(top,y) if j else p.lerp(mid,.778)
                    az = branch+j*2.39675+u(-.242,.272)
                    end = start+_radial(az)*u(.025,.086)+_Z*u(.024,.097)
                    spray(start,end,az,k+j)
                    if j and u(.0,1.)<.486:
                        tip = end+_radial(az-.476)*u(.036,.06)+_Z*u(-.015,.063)
                        spray(end,tip,az+.831,k-j)
                if k%3==0:
                    leg = p.lerp(mid,.519)
                    heel = leg+_radial(branch+1.05)*u(.036,.157)
                    self.stem(leg,heel,.0058,.0027,6)
                    spray(heel,heel+_radial(branch-.57)*.062+_Z*u(-.07,.094),branch,k)

    def fit(self,x,y,z,rx,ry,rz):
        # Preserve the bare lengths of trunk below the first fork.
        import numpy as np
        v = np.array(self.g.verts)
        v[:,:2] *= [rx,ry]/np.abs(v[:,:2]).max(axis=0)
        v[:,2] *= rz*2/v[:,2].max()
        self.g.verts = (v+[x,y,z]).tolist()


def install(st,slope):
    f = Finish('冬篱·木栓',(.167,.091,.047),.716)
    v = f.node('VectorMath',f.pos,(2.41,2.63,.848))
    v.operation = 'MULTIPLY'
    scar = f.noise(37.,3.17,.591,v.outputs[0])
    cracks = f.noise(141.,2.,.659,v.outputs[0])
    bark = f.mix((.05,.025,.016,1.),(.314,.204,.11,1.),f.ramp(scar,.364,.687,0.,1.),'MIX')
    f.set('Base Color',f.mix(bark,f.ramp(cracks,.186,.774,.48,1.29)))
    f.relief(f.add(scar,f.mul(cracks,.476)),.00215,.55)
    wood = f.ready()
    for j,(label,x,y,a,b,h,yaw,n,density,c) in enumerate(SITES):
        leaf = [d.materials[_LEAF+name+str(i)] for name,i in COLOURS[c]]
        plant = Hedge(25332+j*127,'紫叶' if c=='红' else '修剪',leaf,wood,close=True)
        plant.habit = n,density,c=='红'
        site = (x,y,slope.level(x,y),a,b,h*.5,yaw)
        data = plant.add(st,label,site)
        ob = d.objects[data['name']]
        ob['HZ2_依据'] = NOTE


def verify():
    sc = scene('31')
    leaves = 0
    for label,x,y,a,b,h,*_ in SITES:
        ob = sc.objects[PREFIX+label]
        require(len(ob.users_scene)==1 and ob['HZ2_叶片数']>57 and
                abs(ob.location.x-x)+abs(ob.location.y-y)<.0001 and
                abs(ob.dimensions.z-h)<.125,label)
        leaves += ob['HZ2_叶片数']
    return dict(sites=len(SITES),blades=leaves)
