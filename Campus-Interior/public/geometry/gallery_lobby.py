# SPDX-License-Identifier: GPL-3.0-or-later
"""Zhenhua Hall entrance, raised passage and backstage landing. Scene 31 only.

World metres. The existing open double doors, window frames and the fan
auditorium remain the reference. The two pianos are local assets. Their
observed relative bench poses are independent of the building survey.
"""
from math import pi, atan2, ceil, floor, sin, cos, tan
from random import Random

import bmesh
from mathutils import Vector, Matrix

from kit import Shape, scene, d, bpy
from survey_parts import colour, cuboid, grain, place, require, section, tree
from gallery_fittings import TAG
from gallery_arcade import ANNEX, Z, FACE
import gallery_entrance as portal
import gallery_instruments as piano


LABEL='门厅·'
KEY=TAG+LABEL
NOTE=('箴华音乐厅门厅。双窗和地弹门接原门套，立式琴、暗色中带、两段台阶及石墙据多视角估位。'
      '琴键和踏板按常见规格，门后空间、吊顶构造及灯光为局部近似。')
# The doorway and the stripe have different centre lines.
Y=149.193
A,B=148.048,150.338
L,R=Y-.715,Y+.715
UP=Z+.920
CEIL=Z+3.455
STEP=.184
GO=.362
STAIR=-114.6
LAND=STAIR-4*GO
DOWN=-121.26
FOOT=DOWN-4*GO
END=-126.68
NECK=-112.785
# V37 m56–80 and m152–159 locate this inside corner independently of the piano.
PIER=-110.770
EAST=-104.032
NW=151.193
# V37 m148–150, jamb in the vestibule on the right.
POST=-107.845
JAMB=-107.893
DARK=151.79
BAY=152.17
VEST=153.62
# Origin of the measured oblique wall, whose local +Y goes into the wall.
NX,NY=.55638209,.83092657
DX,DY=-113.15,148.265185
OBLIQUE=place(DX,DY,0.,atan2(NX,-NY))
D0,D1=-(EAST-DX)/NY,(A-DY)/NX
SEAM=.0019
PITCH=.715
GLASS=TAG+portal.FRAME
PORT=TAG+portal.PANEL
# The short return is at 45 degrees to the main passage, with all floor
# joints continuing in the original building grid through the change in axis.
SQ=2.**.5
BACK=place(-126.,146.,0.,pi/4)
BO=-5.575
BS,BN=-1.1,1.604
BX=FOOT+126.
BS1=BX*SQ+BS
BN1=(END+126.)*SQ+BN
BEND=(END+126.)+BN*SQ+146.
BSEND=BX+BS*SQ+146.


def originals():
    """Open the two recesses behind the former north wall, after arcade.originals."""
    sc=scene('31')
    ob=sc.objects[ANNEX]
    require(list(ob.users_scene)==[sc] and ob.data.users==1,'Entrance wall must be private to 31')
    # One passage to the two side doors and a shallower recess behind
    # the pots. Leave the wall above, below and between them intact.
    holes=((-110.485,-107.238),(-106.974,-103.919))
    bm=bmesh.new()
    M=ob.matrix_world
    inv=M.inverted()
    try:
        bm.from_mesh(ob.data)
        panels=[]
        for face in bm.faces:
            v=[M@t.co for t in face.verts]
            if len(v)!=4 or any(abs(t.y-151.8813)>.003 for t in v):
                continue
            z,h=min(t.z for t in v),max(t.z for t in v)
            if h-z>4.8:
                panels.append((face,min(t.x for t in v),max(t.x for t in v),z,h,v[0].y))
        require(len(panels)==2 and min(p[1] for p in panels)<-111.
                and max(p[2] for p in panels)>-103.93,'Original north return')
        for face,left,right,low,high,y in panels:
            def piece(a,b,z,h):
                if b-a<.001 or h-z<.001:
                    return
                corners=[(a,z),(a,h),(b,h),(b,z)]
                f=bm.faces.new([bm.verts.new(inv@Vector((x,y,u))) for x,u in corners])
                f.material_index=face.material_index
                f.normal_update()
                if f.normal.dot(face.normal)<0:
                    f.normal_flip()
            start=left
            for a,b in holes:
                u,v=max(a,left),min(b,right)
                if v<=u:
                    continue
                piece(start,u,low,high)
                piece(u,v,low,Z-.087)
                piece(u,v,CEIL+.136,high)
                start=v
            piece(start,right,low,high)
        bmesh.ops.delete(bm,geom=[t[0] for t in panels],context='FACES_ONLY')
        loose=[v for v in bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm,geom=loose,context='VERTS')
        bm.to_mesh(ob.data)
    finally:
        bm.free()
    ob.data.update()
    ob['HZ2_门厅']='仅切开原北墙的前室入口和盆花墙凹，接入北侧附翼。'
    return {}


def _surfaces():
    def mat(name,c,r=.53,m=0.,grain_args=None,coat=0.,glow=0.):
        q=colour(KEY+name,c,r,m,glow=glow)
        if grain_args:
            grain(q,*grain_args)
        if coat:
            bs=next(n for n in q.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Coat Weight'].default_value=coat
            bs.inputs['Coat Roughness'].default_value=.147
        return q

    def tiles(name,rgb,rough,scale,depth,contrast,coat):
        batch=[]
        for i,f in enumerate((.958,.986,1.,1.024,1.047)):
            tile=mat(name+str(i+1),tuple(k*f for k in rgb),rough+i*.004,
                     grain_args=(scale+i,depth,contrast),coat=coat)
            if scale>200:
                # Finer flecks mixed with irregular dark grains. Keep the
                # face polished, so the windows reflect across tile joints.
                t=tile.node_tree
                noise=t.nodes['survey_grain']
                q=t.nodes.new('ShaderNodeTexNoise')
                q.location=(-512,438)
                q.inputs['Scale'].default_value=87.+i
                q.inputs['Detail'].default_value=2.43
                q.inputs['Roughness'].default_value=.632
                t.links.new(noise.inputs['Vector'].links[0].from_socket,q.inputs['Vector'])
                speck=t.nodes.new('ShaderNodeValToRGB')
                speck.location=(-259,538)
                ramp=speck.color_ramp
                ramp.elements[0].position=.322
                ramp.elements[0].color=(.108,.117,.123,1.)
                ramp.elements[1].position=.475
                ramp.elements[1].color=(1.024,1.051,1.093,1.)
                for r,y in ((.391,.479),(.574,1.137),(.692,1.36)):
                    ramp.elements.new(r).color=(y,y*1.031,y*1.069,1.)
                t.links.new(q.outputs[0],speck.inputs[0])
                base=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
                base.location=(332,111)
                mixed=t.nodes.new('ShaderNodeMixRGB')
                mixed.location=(58,378)
                mixed.blend_type='MULTIPLY'
                mixed.inputs[0].default_value=.93
                t.links.new(base.inputs['Base Color'].links[0].from_socket,mixed.inputs[1])
                t.links.new(speck.outputs[0],mixed.inputs[2])
                t.links.new(mixed.outputs[0],base.inputs['Base Color'])
                next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').location=(657,111)
            batch.append(tile)
        return batch

    return dict(
        pale=tiles('芝麻白地砖',(.342,.342,.336),.278,251,.000122,.794,.141),
        ink=tiles('玄灰石',(.041,.043,.05),.274,146,.000131,.31,.145),
        wall=tiles('墙身浅麻石',(.39,.382,.379),.187,222,.000041,.936,.283),
        sand=mat('米黄挂条',(.511,.434,.359),.332,grain_args=(52,.00024,.522)),
        joint=mat('浅缝',(.229,.211,.191),.729),
        line=mat('墨色拼线',(.017,.018,.024),.252,grain_args=(112,.000137,.251),coat=.21),
        shell=mat('暗缝',(.038,.035,.035),.778),
        top=mat('顶面乳白',(.762,.748,.722),.801),
        trim=mat('白铝压框',(.62,.628,.607),.323,.448),
        iron=mat('槽铁',(.118,.14,.149),.38,.639),
        silver=mat('不锈钢',(.532,.548,.551),.247,.82),
        gold=mat('旧铜',(.475,.309,.141),.31,.728),
        sheen=mat('浅金方片',(.734,.587,.336),.372,.359,grain_args=(566,.000072,.186)),
        frame=mat('胡桃门套',(.206,.083,.036),.363,grain_args=(46,.00022,.43,(1.,1.,.047)),coat=.204),
        light=mat('榉木门',(.594,.329,.137),.385,grain_args=(52,.00017,.34,(1.,1.,.032)),coat=.142),
        maple=mat('浅木套线',(.544,.301,.127),.412,grain_args=(64,.00023,.331,(1.,1.,.051))),
        ochre=mat('樱桃木门',(.349,.151,.064),.411,grain_args=(55,.00017,.419,(1.,1.,.051)),coat=.13),
        red=mat('消防红漆',(.48,.009,.021),.331,.13,coat=.255),
        darkred=mat('红漆背衬',(.193,.006,.012),.419),
        letter=mat('禁烟黑印',(.012,.012,.016),.479),
        paper=mat('丝印白',(.854,.837,.785),.472),
        paint=mat('消防朱红字',(.604,.014,.028),.398),
        vermilion=mat('砖红小印',(.365,.026,.035),.411),
        brass=mat('家校牌黄铜',(.475,.323,.163),.323,.566,coat=.091),
        inked=mat('匾额藏蓝',(.009,.015,.024),.453,.04),
        rosewood=mat('紫檀框',(.056,.017,.032),.341,.048,coat=.188),
        alloy=mat('亚光铝板',(.399,.414,.426),.368,.581),
        deep=mat('壁箱底色',(.012,.021,.037),.563),
        deepred=mat('应急箱暗红底',(.103,.006,.013),.444),
        wine=mat('灭火器箱深红漆',(.251,.009,.012),.39,.093,coat=.15),
        tint=colour(KEY+'应急箱茶玻璃',(.123,.012,.021),.185,.12,.397),
        glass=colour(KEY+'烟色钢化',(.033,.061,.076),.145,.18,.52),
        green=mat('绿标釉面',(.009,.096,.05),.403,.06),
        led=mat('出口灯透片',(.052,.542,.147),.34,glow=2.),
        glow=mat('方灯透片',(.94,.951,1.),.372,glow=6.4),
        cream=mat('乳色搪瓷',(.676,.634,.548),.396,.079),
        slate=mat('屏幕暗面',(.018,.019,.027),.166,.118,coat=.371),
        lens=mat('深蓝镜片',(.012,.024,.029),.164,.327,coat=.34),
        blank=mat('雾面留白',(.656,.623,.564),.691),
        leather=mat('菱格深棕',(.081,.027,.021),.428,grain_args=(617,.00022,.296),coat=.122))


def _put(st,name,g,pose=None,group='室内',note=NOTE):
    obj=st.add('音乐厅'+group,LABEL+name,g,(0.,0.,0.) if pose is not None else None,note=note)
    if pose is not None:
        obj.matrix_world=st.basis@pose
    return obj


def _cuts(a,b,unit,anchor=0.,extra=()):
    marks={a,b}
    for i in range(floor((a-anchor)/unit),ceil((b-anchor)/unit)+1):
        x=anchor+unit*i
        if a+.021<x<b-.021:
            marks.add(x)
    for x in extra:
        if a<x<b:
            marks={k for k in marks if k in (a,b) or abs(x-k)>.012}
            marks.add(x)
    return sorted(marks)


def _bevel(g,x,y,z,w,depth,h,m,r=.003,b=.0012,axis='Z'):
    piano._block(g,x,y,z,w,depth,h,m,r,b,axis)


def _line(g,p,x,z,w,h,depth=.018,y=0.):
    _bevel(g,x,y-depth*.43,z,w,depth,h,p['sand'],.003,.0015,'Y')


def _stone(g,p,left,right,z0,z1,holes=(),anchor=0.,depth=.099,base=True,seed=34):
    """Stone face at local Y=0. Negative Y is the public side."""
    xs=_cuts(left,right,.724,anchor,[x for a,b,z,h in holes for x in (a,b)])
    zs=_cuts(z0,z1,.723,Z+.106,[v for a,b,z,h in holes for v in (z,h)])
    rand=Random(seed)
    for a,b in zip(xs,xs[1:]):
        for z,h in zip(zs,zs[1:]):
            if any(u<(a+b)*.5<v and k<(z+h)*.5<r for u,v,k,r in holes):
                continue
            # Lap 3 mm of backing at the external corners and above the
            # ceiling, sealing the diagonal reveals against grazing light.
            cuboid(g,a-.003 if a==left else a,.0014,z-.003 if z==z0 else z,
                   b+.003 if b==right else b,depth,h+.003 if h==z1 else h,p['joint'])
            cuboid(g,a+SEAM*.5,0.,z+SEAM*.5,b-SEAM*.5,.012,h-SEAM*.5,rand.choice(p['wall']))
            if base and abs(z-z0)<.001:
                cuboid(g,a+.0004,-.008,z,b-.0004,.004,min(z+.102,h),p['line'])


def _wall(st,p,name,pose,left,right,z0=Z,z1=CEIL,holes=(),base=True,anchor=0.,strips=()):
    g=Shape()
    _stone(g,p,left,right,z0,z1,holes,anchor,base=base)
    for x,z,w in strips:
        _line(g,p,x,z,w,.112)
    return _put(st,name,g,pose)


def _clip(points,plane):
    """Half-plane cut used on the two oblique walls and the tile grid."""
    pts=[]
    def offset(q):
        return plane[0]*q[0]+plane[1]*q[1]-plane[2]
    for v,w in zip(points,points[1:]+points[:1]):
        a,b=offset(v),offset(w)
        if a>=0:
            pts.append(v)
        if a*b<0:
            f=a/(a-b)
            pts.append(tuple(x+f*(y-x) for x,y in zip(v,w)))
    unique=[]
    for u in pts:
        if all(abs(u[0]-v[0])+abs(u[1]-v[1])>.00014 for v in unique):
            unique.append(u)
    if len(unique)<3 or abs(sum(a*d-b*c for (a,b),(c,d) in zip(unique,unique[1:]+unique[:1])))<1.e-6:
        return []
    return unique


def _field(g,p,x0,x1,y0,y1,h,ink=(),lines=(),angle=False,seed=23,strip=.068):
    """Cut the actual polished pieces around the dark bands and cross strips."""
    rand=Random(seed)
    def outline(a,b,u,v):
        pts=[(a,u),(b,u),(b,v),(a,v)]
        if angle:
            planes=((NX,NY,DX*NX+DY*NY),) if angle is True else angle
            for plane in planes:
                pts=_clip(pts,plane)
                if not pts:
                    break
        return pts
    def inside(t,y,boxes):
        return any(a<=t<=b and v<=y<=w for a,b,v,w in boxes)

    stripe=tuple((x-w*.5,x+w*.5,u,v)
                 for x,u,v,w in (line if len(line)==4 else (*line,strip) for line in lines))
    mark=stripe+tuple(ink)
    xs=_cuts(x0,x1,PITCH,-104.69,[x for a,b,u,v in mark for x in (a,b)])
    ys=_cuts(y0,y1,PITCH,Y,[k for a,b,u,v in mark for k in (u,v)])
    section(g,outline(x0,x1,y0,y1),h-.074,h-.016,p['joint'])
    for a,b in zip(xs,xs[1:]):
        for u,v in zip(ys,ys[1:]):
            if b-a<.004 or v-u<.004:
                continue
            t,y=(a+b)*.5,(u+v)*.5
            colour=p['line'] if inside(t,y,stripe) else rand.choice(p['ink' if inside(t,y,ink) else 'pale'])
            points=outline(a+.001,b-.001,u+.001,v-.001)
            if points:
                section(g,points,h-.017,h,colour)


def _flight(g,p,sign,foot):
    # Both runs have five risers and four independent treads. The fifth
    # nosing is part of the upper landing. The stripe continues over each riser.
    for i in range(5):
        h=Z+STEP*(i+1)
        x=foot+sign*GO*i
        if i<4:
            g.box(x+sign*GO*.5,Y,(h+Z-.101)*.5,GO,B-A,h-Z+.035,p['joint'])
        else:
            g.box(x+sign*.019,Y,(h+Z-.101)*.5,.04,B-A,h-Z+.035,p['joint'])
        for j,(u,v) in enumerate(zip((A,L,Y,R),(L,Y,R,B))):
            m=p['ink'][1+(i+j)%3] if j in (1,2) else p['pale'][(i+j)%5]
            y=(u+v)*.5
            width=v-u
            if i<4:
                g.box(x+sign*GO*.5,y,h-.017,GO-.003,width-.0016,.034,m)
            g.box(x+sign*.004,y,h-STEP*.5-.011,.021,width-.0016,STEP-.021,m)
            _bevel(g,x+sign*.008,y,h-.014,.035,width-.002,.028,m,.003,.0011)
            g.box(x-sign*.007,y,h-.031,.003,width-.002,.004,p['shell'])


def _paving(st,p):
    g=Shape()
    bars=((-106.8,Y,150.622),(-108.175,150.607,151.91),(-108.963,150.607,151.91),
          (-109.555,147.087,L),(-111.7455,150.640,151.37,.1163))
    _field(g,p,NECK,EAST,DY+D0*NX,NW,Z,((NECK,-104.709,L,R),),bars,True)
    _field(g,p,NECK,PIER,NW,DARK,Z,lines=bars)
    _field(g,p,-106.849,EAST,NW,BAY,Z)
    _field(g,p,-109.792,POST,NW,151.775,Z,lines=bars)
    _field(g,p,-110.281,-107.447,151.775,VEST,Z,lines=bars)
    _field(g,p,STAIR,NECK,A,B,Z,((STAIR,NECK,L,R),))
    _put(st,'入口拼花',g)
    g=Shape()
    _flight(g,p,-1,STAIR)
    _flight(g,p,1,FOOT)
    _field(g,p,DOWN,LAND,A,B,UP,((LAND-1.208,LAND,L,R),(DOWN,DOWN+1.208,L,R)),
           ((-118.008,L,R),(-119.419,L,R)))
    _put(st,'双向石阶',g)
    g=Shape()
    _field(g,p,END,FOOT,A,B,Z,((-125.956,FOOT,L,R),),
           ((-123.786,A,L),(-124.501,A,L)),strip=.11)
    _put(st,'下阶落地',g)


def _entry(st,p):
    holes=[(-b,-a,z,h) for a,b,z,h in portal.SECTIONS[:4]]
    holes.append((-portal.RIGHT-.357,-portal.LEFT+.357,Z,4.031))
    base=place(EAST,0.,0.,-pi/2)
    _wall(st,p,'双窗内墙',base,-BAY,-DY-D0*NX,Z,CEIL,holes,anchor=-Y,
          strips=((-143.21,2.035,.456),(-143.19,3.57,.502)))
    g=Shape()
    _stone(g,p,-147.82,-142.16,CEIL,4.857,holes,anchor=-Y,base=False)
    _put(st,'上亮内返',g,base)
    g=Shape()
    # Continue the four masonry reveals right up to the installed frames.
    # Keep the threshold and both 90-degree leaves of the original doorway.
    for a,b,z,h in portal.SECTIONS[:4]:
        for y in (a-.013,b+.013):
            cuboid(g,EAST-.002,y-.015,z,FACE-.09,y+.015,h,p['wall'][2])
        for zz in (z-.014,h+.014):
            cuboid(g,EAST-.002,a-.032,zz-.015,FACE-.09,b+.032,zz+.015,p['wall'][3])
        if z<2.:
            _bevel(g,EAST+.106,(a+b)*.5,z-.015,.311,b-a+.088,.044,p['sand'],.004,.0016)
    cuboid(g,EAST,144.22,4.837,FACE-.093,146.63,4.891,p['top'])
    _put(st,'窗洞与石台',g)
    _wall(st,p,'厅侧折墙',OBLIQUE,D0,D1,holes=((-5.028,-3.06,Z,3.45),HYDRANT),
          strips=((-8.5,2.038,.681),(-10.016,2.757,.547),(-8.27,3.568,.852),
                  (-9.018,3.471,.481),(-5.59,3.915,.77),(-1.811,3.938,.85)))
    # Rectangular pier returns form the three recesses along the north side.
    _wall(st,p,'琴侧返墙',place(NECK,0.,0.,pi/2),B,DARK,
          strips=((151.206,3.61,.746),))
    g=Shape()
    _stone(g,p,NECK,PIER,Z,CEIL,depth=.022,base=False)
    _put(st,'合琴内衬',g,place(0.,DARK,0.))
    _wall(st,p,'琴侧窄柱',place(PIER,0.,0.,-pi/2),-DARK,-NW)
    _wall(st,p,'北侧门楣',place(0.,NW,0.),PIER,-106.849,
          holes=((-109.792,POST,Z,3.508),),anchor=-109.792)
    _wall(st,p,'花墙返面',place(-106.849,0.,0.,pi/2),NW,BAY)
    _wall(st,p,'北窗花位',place(0.,BAY,0.),-106.849,EAST,
          strips=((-105.473,2.583,.759),(-104.77,2.493,.615)))


def _vestibule(st,p):
    g=Shape()
    for x,w in ((-109.757,.076),((POST+JAMB)*.5,POST-JAMB)):
        _bevel(g,x,(151.789+NW)*.5,2.193,w,.642,2.622,p['ink'][1])
        for z in (1.719,2.551):
            _bevel(g,x,(151.789+NW)*.5,z,w+.003,.644,.004,p['shell'],.001,.00045)
    span=POST+109.792
    _bevel(g,POST-span*.5,(NW+151.78)*.5,3.525,span+.024,.646,.084,p['ink'][0])
    g.box(POST-span*.5,(NW+151.78)*.5,3.925,span+.010,.6,.798,p['top'])
    _put(st,'北侧黑框',g)
    for i,(x,y) in enumerate(((-110.281,-109.792),(POST,-107.447))):
        _wall(st,p,'前室短墙'+str(i),place(0.,151.775,0.,pi),-y,-x)
    _wall(st,p,'前室西墙',place(-110.281,0.,0.,pi/2),151.775,VEST,
          holes=((152.287,153.54,Z,3.493),))
    _wall(st,p,'前室东墙',place(-107.447,0.,0.,-pi/2),-VEST,-151.775,
          holes=((-153.54,-152.287,Z,3.493),))
    _wall(st,p,'前室后壁',place(0.,VEST,0.),-110.281,-107.447)
    g=Shape()
    for j in range(4):
        _bevel(g,-108.849,-.009,Z+(.5+j)*.863,1.454,.021,.861,p['ink'][1+j%3],.002,.0008,'Y')
    _vestibule_prints(g,p)
    _put(st,'前室暗板',g,place(0.,VEST,0.),note='只留可见的前室、侧门和提示框，不复制通知或延伸门后空间。')


def _passage(st,p):
    low=((-126.604,-125.316,Z,3.478),(-114.575,-113.356,Z,3.478))
    _wall(st,p,'北廊石壁',place(0.,B,0.),END,NECK,holes=low,base=False,
          strips=((-124.52,1.88,.554),(-124.566,3.791,.567),(-123.471,2.712,.614),
                  (-122.857,3.783,.382),(-122.883,1.887,.406),(-120.543,2.807,.551),
                  (-119.224,3.723,.582),(-117.712,2.831,.511),(-116.448,3.721,.568),
                  (-115.513,2.786,.482)))
    _wall(st,p,'南廊石壁',place(0.,A,0.,pi),-NECK,-DOWN,
          holes=((119.695,121.24,UP,4.305),),base=False,
          strips=((114.223,1.923,.612),(115.064,3.781,.615),(115.813,3.69,.532),
                  (116.247,2.792,.641),(117.682,3.74,.697),(118.67,2.797,.546)))
    # The leading side of the stair ends against a short straight reveal
    # before the 45-degree continuation.
    _wall(st,p,'梯角收面',place(FOOT,0.,0.,-pi/2),-A,-BSEND)
    _wall(st,p,'下阶侧衬',place(0.,A,0.,pi),-DOWN,-FOOT,base=False)
    _wall(st,p,'尽头石墙',place(END,0.,0.,pi/2),BEND,B)
    g=Shape()
    for a,b in ((END,-126.604),(-125.316,FOOT),(STAIR,-114.575),(-113.356,NECK)):
        if b>a:
            cuboid(g,a,B-.011,Z,b,B+.004,Z+.101,p['line'])
    for i in range(5):
        for x in (-116.778,-120.99):
            for y,j in ((A,1),(B,-1)):
                g.box(x+i*.129,y+j*.004,UP+.048,.128,.009,.083,p['sand'])
    _put(st,'走道踢脚',g)
    g=Shape()
    # The same straight cross inlays are visible obliquely after the turn.
    lines=tuple((x,x+271.55,min(L,x+272.98)) for x in (-129.506+j*.715 for j in range(9)))
    cuts=((1.,1.,20.+BO*SQ),(-1.,1.,272.+BS*SQ),(1.,-1.,-272.-BN*SQ))
    _field(g,p,-126.+(BO-BN)/SQ,END,146.+(BO+BS)/SQ,BEND,Z,lines=lines,angle=cuts,strip=.11)
    _field(g,p,END,FOOT,146.+(BO+BS)/SQ,A,Z,lines=lines,angle=cuts[:2],strip=.11)
    _put(st,'转角斜铺',g)
    _wall(st,p,'菱门尽端',BACK@place(BO,0.,0.,pi/2),BS,BN,
          holes=((-.69,1.195,Z,3.483),))
    _wall(st,p,'背廊双开间',BACK@place(0.,BN,0.),BO,BN1,
          holes=((-5.336,-3.438,Z,3.483),(-1.667,.256,Z,3.483)))
    _wall(st,p,'背廊灯槽墙',BACK@place(0.,BS,0.,pi),-BS1,-BO,
          strips=((-2.026,2.919,.486),(-.883,3.741,.455),(1.364,2.834,.612),
                  (2.761,3.682,.625),(4.262,2.751,.529)))


def _pillows(g,p,a,b,z,h,y):
    """Deeply pressed diamond quilting, including the clipped edge pads."""
    mat=p['leather']
    pitch=(b-a)/3.
    step=(h-z)/7.
    for j in range(15):
        for i in range(4):
            cx=a+(i+(.5 if j%2 else 0.))*pitch
            cz=z+j*step*.5
            pts=[(cx-pitch*.5,cz),(cx,cz-step*.5),(cx+pitch*.5,cz),(cx,cz+step*.5)]
            for v in ((1,0,a),(-1,0,-b),(0,1,z),(0,-1,-h)):
                pts=_clip(pts,v)
                if not pts:
                    break
            if len(pts)<3:
                continue
            u=sum(q[0] for q in pts)/len(pts)
            t=sum(q[1] for q in pts)/len(pts)
            rings=[]
            for s,distance in ((.991,.003),(.989,-.003),(.948,-.009),(.85,-.015),(.578,-.018)):
                rings.append([(u+(x-u)*s,y+distance,t+(v-t)*s) for x,v in pts])
            piano._loft(g,rings,mat)


def _lever(g,p,x,y,z,side,plate):
    m=p['silver']
    if plate:
        _bevel(g,x,y-.008,z-.009,.069,.019,.244,m,.009,.001,'Y')
        _bevel(g,x,y-.018,z-.009,.057,.004,.226,p['iron'],.006,.0006,'Y')
    else:
        for v in (z,z+.114):
            g.rod((x,y+.002,v),(x,y-.012,v),.035,m,20)
    for v in (z,z-.044 if plate else z+.114):
        g.rod((x,y-.005,v),(x,y-.026,v),.021,m,16)
    k=z-.044 if plate else z+.114
    g.rod((x,y-.024,k),(x,y-.027,k),.012,p['gold'],14)
    _bevel(g,x,y-.027,k,.014,.002,.003,p['shell'],.0008,.0004,'Y')
    g.rod((x,y-.013,z),(x,y-.075,z),.016,m,16)
    if plate:
        # The return door has a gently lowered lever widening at the end.
        ring=[]
        for u,v,r in ((-.013,.0,.008),(-.005,.0,.014),(.027,.0,.012),
                      (.077,-.012,.009),(.113,-.017,.013),(.128,-.013,.014),
                      (.137,-.01,.009),(.14,-.009,.004)):
            ring.append([(x+u*side,y-.074+r*cos(i*pi/6),z+v+r*side*sin(i*pi/6))
                         for i in range(12)])
        piano._loft(g,ring,m)
        g.rod((x,y-.027,k),(x,y-.029,k),.006,p['shell'],12)
        _bevel(g,x,y-.028,k-.007,.008,.004,.014,p['shell'],.001,.0004,'Y')
    else:
        _bevel(g,x+side*.058,y-.074,z,.137,.026,.029,m,.009,.0029,'Y')


def _door(g,p,a,b,z,h,kind):
    deep=kind in ('pad','room','single')
    double=kind not in ('single','frost')
    padded=kind=='pad'
    mat=p['maple'] if kind=='light' else p['frame']
    stile=.102 if double else .092
    depth=.304 if deep else .125
    inner=depth-.029
    left,right=a+stile,b-stile
    top=h-stile
    for x in (a+stile*.5,b-stile*.5):
        _bevel(g,x,depth*.5,(z+h)*.5,stile-.003,depth,h-z,mat,.004,.0014)
        _bevel(g,x,-.007,(z+h)*.5,stile,.022,h-z,mat,.0028,.0011,'Y')
    _bevel(g,(a+b)*.5,depth*.5,h-stile*.5,b-a-2*stile,depth,stile,mat,.003,.001)
    _bevel(g,(a+b)*.5,-.008,h-stile*.5,b-a,.023,stile-.002,mat,.004,.0011,'Y')
    cuboid(g,a,.0,z-.037,b,depth+.026,z+.002,p['ink'][0])
    cuboid(g,left-.002,inner+.026,z+.001,right+.002,depth+.045,top+.002,p['shell'])
    if kind=='frost':
        _bevel(g,(a+b)*.5,inner,(z+top)*.5,right-left-.011,.04,top-z-.013,p['blank'])
        return
    for j in range(2 if double else 1):
        lo=(left if j==0 else (left+right)*.5)+.004
        hi=(right if j==1 or not double else (left+right)*.5)-.004
        field=p['leather' if padded else 'light' if kind=='light' else 'ochre']
        _bevel(g,(lo+hi)*.5,inner+.022,(z+top)*.5,hi-lo,.047,top-z-.014,field,.005,.0018,'Y')
        if padded:
            _pillows(g,p,lo+.013,hi-.013,z+.019,top-.017,inner-.002)
            for rim in (lo+.006,hi-.006):
                _bevel(g,rim,inner-.007,(z+top)*.5,.014,.02,top-z-.017,field,.004,.001)
        barrel=lo-.003 if j==0 else hi+.003
        for v in (z+.271,(z+top)*.5,top-.269):
            g.rod((barrel,inner-.006,v-.091),(barrel,inner-.006,v+.091),.0083,
                  p['silver' if deep else 'gold'],12)
            for dz in (-.073,.007,.071):
                g.rod((barrel,inner-.006,v+dz-.006),(barrel,inner-.006,v+dz+.006),.0098,p['iron'],12)
        if not double or (j==0 if padded else j==1):
            side=-1 if padded or not double else 1
            x=hi-.073 if side<0 else lo+.073
            _lever(g,p,x,inner-(.021 if padded else .002),z+1.117,side,deep)


def _doors(st,p):
    locations=(('下层浅木门',OBLIQUE,-5.028,-3.06,Z,3.45,'light'),
               ('上层浅木门',place(0.,A,0.,pi),119.695,121.24,UP,4.305,'light'),
               ('梯前木门',place(0.,B,0.),-114.575,-113.356,Z,3.478,'single'),
               ('梯后木门',place(0.,B,0.),-126.604,-125.316,Z,3.478,'single'),
               ('西侧门套',place(-110.281,0.,0.,pi/2),152.287,153.54,Z,3.493,'frost'),
               ('东侧门套',place(-107.447,0.,0.,-pi/2),-153.54,-152.287,Z,3.493,'frost'),
               ('菱格对门',BACK@place(BO,0.,0.,pi/2),-.69,1.195,Z,3.483,'pad'),
               ('菱格侧门',BACK@place(0.,BN,0.),-5.336,-3.438,Z,3.483,'pad'),
               ('斜廊侧门',BACK@place(0.,BN,0.),-1.667,.256,Z,3.483,'room'))
    for key,pose,a,b,z,h,kind in locations:
        g=Shape()
        _door(g,p,a,b,z,h,kind)
        _put(st,key,g,pose,'门框')


def _music_wall(st,p):
    # Alternating raised tiles, as measured on the return wall. Redraw
    # only the two repeated architectural characters in simple strokes.
    notes=((149.453,4.244),(148.672,4.023),(149.16,3.694),(148.702,3.22),
           (149.42,3.151),(148.688,2.743),(149.411,2.674),(149.024,2.489),
           (149.385,2.008),(148.662,1.84),(149.266,1.545),(148.647,1.286))
    g=Shape()
    for k in range(4):
        _bevel(g,149.017,-.018,Z+.105+(k+.5)*.838,1.422,.043,.837,
               p['ink'][2 if k%2 else 1],.003,.001,'Y')
    yin=((-1,6,0,5),(-5,4,5,4),(-3,4,-2,1),(3,4,2,1),(-6,1,6,1),
         (-4,-.5,4,-.5),(-4,-.5,-4,-6),(4,-.5,4,-6),(-4,-3,4,-3),(-4,-5.7,4,-5.7))
    yue=((4,6,-4,4),(-4,4,-5,.3),(-5,.3,5,.3),(0,3,0,-5.4),
         (0,-5.4,-1.6,-5.2),(-2,0,-5,-4),(2,0,5,-4))
    for i,(x,z) in enumerate(notes):
        _bevel(g,x,-.047,z,.145,.018,.145,p['sheen'],.005,.0013,'Y')
        for u,v,w,q in yin if i%2==0 else yue:
            a,b=x+.008*u,z+.008*v
            c,h=x+.008*w,z+.008*q
            g.rod((a,-.056,b),(c,-.056,h),.0032,p['gold'],6)
    _put(st,'音乐方砖',g,place(END,0.,0.,pi/2))


def _switch(g,p,x,z):
    _bevel(g,x,-.006,z,.105,.017,.105,p['cream'],.005,.001,'Y')
    _bevel(g,x,-.017,z,.071,.01,.069,p['blank'],.003,.0009,'Y')
    g.box(x,-.022,z+.02,.015,.001,.002,p['silver'])


# V37, 208.5–234.5 s. Each sign is in its own wall frame, +X to the
# reader's right and -Y out towards the hall. Dimensions are in metres.
HYDRANT=(-1.596,-.956,2.072,2.894)
LANGUAGE=(150.740,2.966,.408,.178)
SMOKE=(151.373,2.949,.358,.168)
CASE=(-1.278,2.483,.784,.944)
EMERGENCY=(-1.339,-.228,.768,1.831)
EXTINGUISHER=(-.699,-.167,.384,1.520)


def _stroke(g,m,x,y,z,u,v,w,d=.00057):
    r=.5*w/((u-x)**2+(v-z)**2)**.5
    a,b=(v-z)*r,(x-u)*r
    q=((x+a,z+b),(u+a,v+b),(u-a,v-b),(x-a,z-b))
    g.shell([(i,y+.00016,j) for i,j in q],[(i,y-d,j) for i,j in q],m)


def _linework(g,m,y,q,w,d=.00057):
    for (x,z),(u,v) in zip(q,q[1:]):
        _stroke(g,m,x,y,z,u,v,w,d)


def _print(g,m,text,x,y,z,w,h,gap=.13,arc=0.,d=.00063):
    """Lay out hand-drawn outlines on a line or circular baseline.

    w is the complete ink line width. The leaf is bedded into its backing
    by the same small allowance as the laboratory lettering.
    """
    from gallery_labtype import stamp
    widths=[.47 if c==' ' else .46 if c in 'iI' else .71 if c in '1tr'
            else .91 if c.isascii() else 1. for c in text]
    unit=w/(sum(widths)+gap*(len(text)-1))
    start=-.5*w
    dies=[]
    for c,k in zip(text,widths):
        t=start+.5*k*unit
        start+=(k+gap)*unit
        if c==' ':
            continue
        # Angle at the end of the baseline in radians.
        angle=2.*arc*t/w
        a,b=cos(angle),sin(angle)
        u,v=(.5*w*b/arc,.5*w*(a-1.)/arc) if arc else (t,0.)
        for outlines in _TYPE[c]:
            sets=[]
            for seq in outlines:
                path=[]
                for i,j in zip(seq[::2],seq[1::2]):
                    px=i*unit/480.*(k if c!='I' else 1.)
                    pz=j*h/480.
                    path.extend(((u+px*a+pz*b)*1.e5,(v-px*b+pz*a)*1.e5))
                sets.append(path)
            dies.append(sets)
    stamp(g,dies,x,y,z,d,m)


def _emblem(g,p,x,y,z,r):
    # Annular gold rim, dark field and the pale sun above two small leaves.
    # V37 shows the silhouette but no legible lettering round the perimeter.
    g.rod((x,y+.00018,z),(x,y-.00072,z),r,p['sheen'],32)
    g.rod((x,y-.00058,z),(x,y-.00114,z),r*.782,p['gold'],32)
    g.rod((x,y-.00096,z),(x,y-.00147,z),r*.715,p['green'],32)
    g.rod((x,y-.00134,z+.16*r),(x,y-.00192,z+.16*r),r*.411,p['sheen'],20)
    for i in (-1,1):
        _stroke(g,p['sheen'],x,y-.00181,z-.262*r,x+i*.63*r,z-.137*r,.17*r)
    g.box(x,y-.00221,z-.384*r,r*.644,.00041,r*.057,p['gold'])


def _card(g,p,x,y,z,w,h):
    _bevel(g,x,y*.5+.00033,z,w,.00066-y,h,p['green'],.003,.00081,'Y')
    for i in (-1,1):
        g.box(x,y-.00023,z+i*(h*.5-.0015),w-.004,.00066,.0016,p['gold'])


def _notice(g,p):
    # Two stacked cigarettes and a rising plume in the photographed symbol.
    x,z,w,h=SMOKE
    y=-.003
    _bevel(g,x,-.0011,z,w,.0038,h,p['paper'],.0026,.00047,'Y')
    cx=x-.077
    g.rod((cx,y+.0001,z),(cx,y-.00057,z),.0635,p['paint'],40)
    g.rod((cx,y-.00035,z),(cx,y-.00097,z),.0545,p['paper'],40)
    for i,u in enumerate((-.004,-.020)):
        g.box(cx-.004,y-.00113,z+u,.062,.00059,.0102-.0018*i,p['letter'])
        g.box(cx+.032,y-.00113,z+u,.006,.00059,.0102-.0018*i,p['letter'])
        g.box(cx+.039,y-.00113,z+u,.002,.00059,.0102-.0018*i,p['paint'])
        q=(((.004,.047),(-.004,.043),(-.006,.034),(.001,.027),(.008,.026),
            (.012,.017),(.029,.017),(.035,.012),(.035,.005)),
           ((.006,.047),(.013,.045),(.017,.041),(.016,.03),(.029,.03),
            (.036,.027),(.041,.021),(.041,.006)))[i]
        _linework(g,p['letter'],y-.00095,[(cx+u,z+v) for u,v in q],.00241)
    _stroke(g,p['paint'],cx-.041,y-.00151,z+.041,cx+.041,z-.041,.0063)
    _print(g,p['letter'],'禁止吸烟',x+.082,y,z+.041,.114,.025,.203)
    _print(g,p['letter'],'NO SMOKING',x+.082,y,z+.012,.116,.011,.076)
    # The two lines below the heading and the bottom contact are unreadable.
    for v,k,n in ((-.009,.108,'paint'),(-.023,.126,'paint'),(-.062,.153,'letter')):
        for a,b in ((-.53,.28),(-.22,.44),(.25,.23)):
            g.box(x+.083+(a+.5*b)*k,y-.00018,z+v,b*k,.00053,.0033,p[n])


def _brass(g,p):
    x,z=-2.256,3.189
    w,h=.720,.468
    _line(g,p,x,z-.302,w+.008,.091)
    _bevel(g,x,-.009,z,w,.021,h,p['gold'],.005,.0012,'Y')
    _bevel(g,x,-.024,z,w-.018,.012,h-.018,p['brass'],.003,.0012,'Y')
    for i in (-1,1):
        g.box(x,-.03025,z+i*.211,w-.039,.00072,.0026,p['inked'])
        g.box(x+i*.338,-.03025,z,.0026,.00072,h-.044,p['inked'])
        for j in (-1,1):
            u,v=x+i*.337,z+j*.210
            _stroke(g,p['inked'],u-i*.023,-.03037,v,u,v-j*.023,.0037)
            g.rod((u-i*.006,-.0304,v-j*.006),(u-i*.006,-.032,v-j*.006),.0037,p['gold'],10)
    _print(g,p['inked'],'杭州市教育局家长学校总校',x,-.030,z+.147,.611,.037,.23,.788)
    _print(g,p['vermilion'],'杭二中指导站',x,-.030,z-.078,.428,.051,.272)


def _plates(st,p):
    for title,pose,spots in (
        ('内窗开关',place(EAST,0.,0.,-pi/2),(-148.288,-148.404,-151.723)),
        ('琴边开关',place(NECK,0.,0.,pi/2),(150.755,)),
        ('开琴上开关',OBLIQUE,(-6.933,)),
        ('斜廊开关',BACK@place(0.,BS,0.,pi),(-3.462,)),
        ('侧门开关',place(0.,B,0.),(-124.915,-113.223)),
        ('前室开关',place(0.,VEST,0.),(-110.09,-107.65))):
        g=Shape()
        for x in spots:
            _switch(g,p,x,Z+1.591)
        _put(st,title,g,pose,'五金')
    g=Shape()
    x,z,w,h=LANGUAGE
    _card(g,p,x,-.039,z,w,h)
    _emblem(g,p,x-.137,-.039,z,.041)
    _print(g,p['paper'],'请说普通话',x+.052,-.039,z+.028,.261,.041,.173)
    _print(g,p['paper'],'请用规范字',x+.052,-.039,z-.028,.261,.041,.173)
    _put(st,'琴侧绿牌',g,place(NECK,0.,0.,pi/2),'五金')
    g=Shape()
    _notice(g,p)
    _put(st,'北窗禁烟牌',g,place(-106.849,0.,0.,pi/2),'五金')
    g=Shape()
    x,z=-.749,3.060
    _card(g,p,x,-.007,z,.355,.130)
    _print(g,p['paper'],'管理责任人',x-.095,-.007,z+.041,.126,.019,.178)
    for v in (.037,.046):
        g.box(x-.028,-.00733,z+v,.0026,.0009,.0026,p['paper'])
    _emblem(g,p,x+.146,-.007,z+.035,.017)
    # The clear insert is intentionally empty. Do not model the personal name.
    _bevel(g,x,-.0078,z-.019,.205,.002,.079,p['slate'],.002,.00049,'Y')
    for i in (-1,1):
        g.box(x+i*.101,-.009,z-.019,.002,.0008,.079,p['silver'])
    g.box(x,-.009,z+.02,.202,.0008,.002,p['silver'])
    _put(st,'门侧绿牌',g,OBLIQUE,'五金')
    g=Shape()
    _brass(g,p)
    _put(st,'折墙铜牌',g,OBLIQUE,'五金')
    # Retain the artwork's blank paper and the original shelf position.
    g=Shape()
    x,z,w,h=-105.72,3.532,.842,1.104
    _bevel(g,x,-.015,z,w,.035,h,p['frame'],.008,.0017,'Y')
    _bevel(g,x,-.034,z,w-.056,.01,h-.056,p['blank'],.004,.0009,'Y')
    _line(g,p,x,z-.5*h-.058,w+.034,.099)
    _put(st,'琴侧画框',g,place(0.,BAY,0.),'五金')



def _fire_wall(g,p):
    x,z,w,h=CASE
    a,b=x-w*.5,x+w*.5
    low,high=z-h*.5,z+h*.5
    # A continuous opaque back closes the inset. Only the front glass is
    # modelled. Its latch sits on the left upright, not in the central field.
    ca,cb,cz,ch=HYDRANT
    cuboid(g,ca+.0008,.075,cz+.0008,cb-.0008,.100,ch-.0008,p['deep'])
    cuboid(g,ca+.0005,-.0182,cz+.0005,cb-.0005,.077,ch-.0005,p['deep'])
    for j in (-1,1):
        u=x+j*.345
        _bevel(g,u,-.013,z,.094,.031,h,p['alloy'],.0025,.00094,'Y')
        _bevel(g,x,-.013,z+j*.433,.598,.031,.078,p['alloy'],.002,.0007,'Y')
        g.box(x+j*.303,-.025,z,.009,.008,.788,p['trim'])
        g.box(x,-.025,z+j*.391,.601,.008,.009,p['trim'])
        for v in (-1,1):
            _stroke(g,p['joint'],x+j*.304,-.02853,z+v*.395,
                    x+j*.390,z+v*.470,.00155,.00031)
    _bevel(g,x,-.0193,z,.603,.0034,.786,p['glass'],.003,.0006,'Y')
    # Wide latch rim, dark slot and inset red push pad.
    _bevel(g,x-.336,-.029,z,.041,.009,.111,p['silver'],.006,.0013,'Y')
    _bevel(g,x-.336,-.033,z,.030,.005,.096,p['lens'],.003,.00067,'Y')
    _bevel(g,x-.336,-.036,z-.016,.020,.004,.026,p['paint'],.002,.00051,'Y')
    g.box(x-.336,-.0363,z-.037,.02,.002,.004,p['trim'])
    g.box(x-.336,-.0358,z+.027,.015,.0017,.002,p['trim'])
    g.box(x,-.0291,high-.017,.093,.002,.033,p['darkred'])
    g.box(x,-.0303,high-.017,.086,.0016,.028,p['alloy'])
    for j in (-1,1):
        g.box(x+j*.018,-.0312,high-.017,.031,.00051,.004,p['darkred'])
    g.rod((x-.167,-.0208,2.766),(x-.167,-.02164,2.766),.028,p['darkred'],16)
    g.box(x-.167,-.02189,2.766,.044,.0006,.0046,p['paint'])
    _print(g,p['paint'],'消火栓箱',-1.254,-.021,2.624,.379,.129,.141)
    _print(g,p['vermilion'],'Fire hydrant box',-1.254,-.021,2.519,.380,.049,.039)
    _print(g,p['paint'],'火警119',-1.252,-.021,2.388,.228,.057,.137)
    # Small red manufacturer imprint, only its lengths are recoverable.
    for j in range(8):
        u=-1.25+(j-3.5)*.041
        for dz in (-.0096,.002,.0114):
            g.box(u,-.02119,2.266+dz,.024+.004*(j%3),.00062,.006,p['vermilion'])
    # The silver plaque above the aluminium box is a separate framed object.
    # The title follows the nine red groups in the registered frames.
    # The two narrow footer lines are schematic, with no date or attribution.
    x,z=-1.281,3.157
    _bevel(g,x,-.0097,z,.588,.0206,.404,p['rosewood'],.005,.0014,'Y')
    _bevel(g,x,-.019,z,.527,.005,.351,p['alloy'],.002,.0007,'Y')
    for s in (-1,1):
        g.box(x+s*.265,-.0206,z,.003,.0038,.354,p['gold'])
        g.box(x,-.0206,z+s*.178,.532,.0038,.003,p['gold'])
    _print(g,p['vermilion'],'杭州市示范家长学校',x,-.0215,z+.102,.515,.031,.518,1.143)
    for j,r in enumerate((.282,.118)):
        for k in range(8):
            g.box(x+r*(k-3.5)*.125,-.02168,z-.102-j*.029,r*.098,.00061,.006,p['iron'])


def _diagram(g,p):
    # V37 m75/77/78/79. The six image panels are relief pictograms only.
    x,z=-1.256,1.923
    _bevel(g,x,-.0022,z,.440,.0056,.169,p['paint'],.003,.00056,'Y')
    _print(g,p['paper'],'消火栓的使用方法',x-.004,-.005,1.980,.232,.021,.197)
    _print(g,p['sheen'],'119',x+.178,-.005,1.981,.042,.017,.12)
    g.box(x-.171,-.00534,1.979,.022,.00095,.032,p['paper'])
    g.box(x-.151,-.00534,1.979,.011,.00095,.013,p['paper'])
    g.box(x-.010,-.00533,1.960,.153,.00092,.0023,p['cream'])
    paths=(((0.,-.017),(-.011,-.004),(-.009,.015),(.006,.017),(.013,.001),(.004,-.011)),
           ((-.019,.002),(-.008,.001),(.006,-.007),(.013,.008),(.016,.018)),
           ((-.020,.011),(-.005,.003),(.013,-.003),(.019,-.014)),
           ((-.014,-.018),(-.014,.018),(.013,.018),(.013,-.007),(.002,-.007)),
           ((-.020,.014),(.001,.003),(.012,-.013),(.002,-.018)),
           ((-.019,.012),(.019,-.013)))
    for j,q in enumerate(paths):
        u=x+(j-2.5)*.066
        g.box(u,-.00531,1.923,.058,.00091,.056,p['paper'])
        _linework(g,p['iron'],-.00581,[(u+a,1.923+b) for a,b in q],.0086)
        _stroke(g,p['vermilion'],u-.010,-.00646,1.918+j*.002,u+.005,1.912+j*.004,.0051)
        g.box(u,-.00529,1.889,.046,.00085,.003,p['cream'])
    for u,w in ((-.132,.126),(-.026,.057),(.139,.097)):
        g.box(x+u,-.00529,1.862,w,.00085,.004,p['cream'])
    # Separate green inspection card and a five-slot outlet on its left.
    u=-1.568
    g.box(u,-.00147,1.951,.175,.0035,.104,p['paper'])
    g.box(u,-.00342,1.984,.175,.00081,.038,p['green'])
    for i in (-1,1):
        g.box(u+i*.029,-.00339,1.931,.0012,.00052,.065,p['joint'])
    for q in (1.916,1.935,1.955):
        g.box(u,-.00343,q,.165,.00062,.00094,p['joint'])
    g.box(u+.037,-.00397,1.984,.074,.00052,.004,p['paper'])
    u=-1.891
    _bevel(g,u,-.0062,1.311,.108,.015,.102,p['cream'],.004,.0012,'Y')
    for i in (-1,1):
        g.box(u+i*.009,-.0139,1.331,.004,.00064,.009,p['shell'])
        _stroke(g,p['shell'],u+i*.017,-.01378,1.286,u+i*.009,1.293,.0037)
    g.box(u,-.01393,1.306,.004,.0007,.009,p['shell'])


def _red_cases(g,p):
    # All free depths were fitted with Z fixed at the existing stone floor.
    # Use a dark closure behind the glazed door. No contents are inferred.
    x,y,w,top=EMERGENCY
    base=Z+.041
    cuboid(g,x-w*.5+.008,y+.028,base,x+w*.5-.008,-.012,top-.017,p['deepred'])
    for i in (-1,1):
        u=x+i*(w*.5-.010)
        _bevel(g,u,(y-.010)*.5+.002,(top+Z)*.5-.003,.02,-y-.014,top-Z-.006,p['red'])
        _bevel(g,x+i*.316,y+.013,(top+base)*.5,.122,.027,top-base-.017,p['red'],.003,.00063,'Y')
    for a,b in ((base,1.063),(1.700,top-.009)):
        g.box(x,y+.013,(a+b)*.5,.514,.027,b-a,p['red'])
    _bevel(g,x,(y-.010)*.5,top-.007,w,-y-.010,.014,p['red'],.005,.0013)
    _bevel(g,x,y+.009,1.3815,.515,.010,.641,p['tint'],.002,.00047,'Y')
    # Two visible horizontal bands through the tinted face.
    for b in (1.243,1.541):
        g.box(x,y+.018,b,.508,.007,.019,p['vermilion'])
    handle=x-.302
    _bevel(g,handle,y-.002,1.480,.046,.007,.135,p['silver'],.004,.001,'Y')
    _bevel(g,handle,y-.007,1.480,.029,.008,.118,p['alloy'],.003,.0008,'Y')
    for j in (-1,1):
        g.box(handle+j*.014,y-.012,1.48,.002,.0029,.11,p['paper'])
    g.rod((handle,y+.001,1.367),(handle,y-.022,1.367),.016,p['silver'],16)
    g.rod((handle,y-.021,1.367),(handle,y-.026,1.367),.0109,p['deep'],14)
    _stroke(g,p['iron'],handle-.006,y-.0263,1.372,handle+.006,1.362,.0031)
    _print(g,p['paper'],'消防应急箱',x,y+.004,1.564,.345,.043,.398,.656)
    _print(g,p['paper'],'非紧急情况请勿打开',x,y+.004,1.393,.319,.026,.143)
    _print(g,p['paper'],'火警119',x,y+.004,1.297,.162,.029,.119)
    x,y,w,top=EXTINGUISHER
    base=Z+.046
    _bevel(g,x,(y-.013)*.5,(base+top)*.5,w-.012,-y-.013,top-base,p['darkred'],.005,.0013)
    _bevel(g,x,(y-.012)*.5,top-.007,w+.005,-y-.002,.016,p['wine'],.004,.0011)
    for a,b in ((base,1.272),(1.274,top-.014)):
        g.box(x,y-.001,(a+b)*.5,w-.017,.003,b-a,p['wine'])
    for i in (-1,1):
        g.box(x+i*(w*.5-.018),y+.018,Z+.025,.025,.042,.050,p['wine'])
        g.box(x+i*(w*.5-.018),-.041,Z+.025,.025,.042,.050,p['wine'])
    _print(g,p['paper'],'灭火器箱',x-.008,y-.0025,1.401,.226,.041,.188)
    _print(g,p['paper'],'Fire Extinguisher Box',x-.008,y-.0025,1.358,.223,.016,.079)
    _print(g,p['paper'],'火警',x-.083,y-.0025,1.095,.081,.034,.197)
    _print(g,p['paper'],'119',x+.062,y-.0025,1.095,.077,.031,.128)
    # A small handset between the Chinese label and 119.
    _linework(g,p['paper'],y-.0026,[(x-.028,1.101),(x-.020,1.108),
              (x+.010,1.108),(x+.016,1.101)],.007)
    g.box(x-.006,y-.0028,1.090,.030,.00088,.014,p['paper'])
    g.rod((x-.006,y-.0031,1.090),(x-.006,y-.0037,1.090),.004,p['wine'],9)


def _fire(st,p):
    g=Shape()
    _fire_wall(g,p)
    _diagram(g,p)
    _red_cases(g,p)
    _put(st,'红箱与铝框',g,OBLIQUE,'设备',
         '墙内一扇消火栓玻璃，下设说明牌及两只独立红箱。上方镜框单置，未辨小字与柜内物品省略。')


def _vestibule_prints(g,p):
    # V37 m148–150. Reproduce the green trims, the column spacing and
    # the three rows of panels. The personal entries themselves are omitted.
    x,z=-108.818,3.143
    _bevel(g,x,-.029,z,.728,.020,.480,p['green'],.004,.00081,'Y')
    for i in (-1,1):
        u=x+i*.179
        g.box(u,-.03927,z+.007,.354,.00084,.443,p['paper'])
        g.rod((u-.146,-.0395,z+.202),(u-.146,-.0406,z+.202),.012,p['green'],16)
        g.box(u,-.040,z+.155,.197,.0008,.011,p['iron'])
    for i in range(15):
        length=.278 if i%5<4 else .154
        g.box(x-.311+length*.5,-.03987,z+.109-.021*i,length,.00071,.003,p['iron'])
    for row,n in enumerate((4,4,3)):
        for col in range(n):
            u=x+.179+(col-(n-1)*.5)*.078
            v=z+.065-row*.106
            g.box(u,-.03981,v,.061,.00066,.074,p['joint' if (row+col)%3==0 else 'iron'])
            g.box(u,-.03992,v-.047,.043,.00068,.004,p['iron'])
    # Paired pictograms to the left and right of the original passage.
    for u,skirt in ((-109.887,False),(-107.735,True)):
        y=-.024
        _card(g,p,u,y,3.134,.182,.225)
        g.rod((u,y+.00015,3.212),(u,y-.00079,3.212),.013,p['paper'],16)
        for i in (-1,1):
            g.box(u+i*.008,y-.00026,3.121,.0108,.00091,.048,p['paper'])
            _stroke(g,p['paper'],u+i*.016,y,3.191,u+i*(.033 if skirt else .022),3.149,.0082)
        a,b=(.014,.027) if skirt else (.017,.017)
        outline=((u-b,3.139),(u+b,3.139),(u+a,3.193),(u-a,3.193))
        g.shell([(x,y+.00028,z) for x,z in outline],[(x,y-.00077,z) for x,z in outline],p['paper'])
        for j in range(4):
            g.box(u+(j-1.5)*.026,y-.00021,3.078,.021,.00082,.0041,p['cream'])
        g.box(u,y-.00028,3.058,.059,.00088,.0034,p['cream'])


def _dedication(g):
    # Rectified V37 m155–161. The central year is not legible.
    # Three fine rules preserve the ink band in that interval.
    m=colour(KEY+'琴盖贴金',(.824,.466,.123),.325,.369)
    y,z=.28750,1.184
    _print(g,m,'杭州二中',-.574,y,z,.181,.052,.113)
    _print(g,m,'届学生留念',-.3015,y,z,.2205,.052,.106)
    for j in range(3):
        g.box(-.448,y-.00026,z+(j-1)*.009,.061-.006*(j%2),.00086,.0046,m)


def _equipment(st,p):
    # The dark upright display is a reflective panel with no page content.
    g=Shape()
    _bevel(g,0.,0.,.027,.856,.457,.054,p['iron'],.023,.003)
    _bevel(g,0.,0.,1.174,.949,.12,2.292,p['shell'],.047,.008,'Y')
    _bevel(g,0.,-.066,1.298,.871,.017,1.994,p['slate'],.031,.003,'Y')
    _bevel(g,0.,-.061,.616,.873,.023,.011,p['iron'])
    _put(st,'落地屏',g,place(-104.55,146.508,Z,-pi*.494),'设备')
    g=Shape()
    _bevel(g,0.,0.,.693,.469,.429,1.386,p['cream'],.024,.004)
    _bevel(g,0.,-.209,1.168,.273,.061,.393,p['iron'],.027,.007,'Y')
    _bevel(g,0.,-.237,1.253,.192,.009,.112,p['slate'],.008,.001,'Y')
    for i in (-1,0,1):
        g.rod((i*.041,-.242,1.234),(i*.041,-.247,1.234),.006,p['led'],10)
    _bevel(g,0.,-.225,.746,.3,.08,.241,p['joint'],.013,.002,'Y')
    _bevel(g,0.,-.261,.653,.319,.179,.019,p['iron'],.011,.002)
    for i in (-1,1):
        g.rod((i*.065,-.265,.902),(i*.065,-.265,.843),.012,p['silver'],12)
        _bevel(g,i*.065,-.255,.914,.051,.044,.03,p['red' if i<0 else 'trim'])
    for j in range(9):
        _bevel(g,(j-4)*.031,-.302,.663,.013,.067,.003,p['shell'],.004,.00061)
    _bevel(g,0.,-.215,.364,.071,.013,.551,p['iron'],.005,.001)
    _bevel(g,0.,-.226,.835,.162,.043,.063,p['cream'],.008,.0015)
    _put(st,'饮水机',g,place(-104.318,147.298,Z,-pi*.5),'设备')


# The open piano keeps its native dimensions. V37 m59/71/78 and m157/160
# share a single upright scale for the closed piano and its bench. Keep
# the front and returns fixed. Only the back of the case is foreshortened
# to clear the current lining, sill and exterior window.
INSTRUMENTS=(('open','开琴',(-107.269,145.194,atan2(NX,-NY))),
             ('closed','合琴',(-111.817601,151.191651,-.028599)))
CLOSED_UNIT=1.155168
CLOSED_DEPTH=.486
CLOSED_BENCH=(-.018766,-.398412,-.008824)


def _instrument_plan(kind,x,y,a):
    pose=place(x,y,Z,a)
    opts=dict(case_depth=None,bench_pose=piano.BENCH_OFFSETS[kind],unit=1.)
    if kind=='closed':
        pose=pose@Matrix.Scale(CLOSED_UNIT,4)
        opts.update(case_depth=CLOSED_DEPTH,bench_pose=CLOSED_BENCH,unit=CLOSED_UNIT)
    return pose,opts


def _instruments(st):
    for kind,label,(x,y,a) in INSTRUMENTS:
        m,opts=_instrument_plan(kind,x,y,a)
        body=piano.make_piano(kind,case_depth=opts['case_depth'])
        if kind=='closed':
            _dedication(body)
        seat=piano.make_bench(kind)
        piano.verify_shapes(kind,body,seat,**opts)
        u,v,t=opts['bench_pose']
        _put(st,label+'立式琴',body,m,'琴具')
        _put(st,label+'长凳',seat,m@place(u,v,0.,t),'琴具')


def _exit_marker(st,p):
    g=Shape()
    _bevel(g,-123.179,-.007,1.603,.518,.022,.207,p['trim'],.009,.001,'Y')
    _bevel(g,-123.179,-.022,1.603,.457,.012,.153,p['shell'],.004,.0007,'Y')
    m=p['led']
    x=-123.176
    for u in (-.039,.039):
        g.box(x+u,-.03,1.602,.007,.005,.124,m)
    g.box(x,-.03,1.664,.086,.005,.008,m)
    for dxy in ((-.005,1.639,-.019,1.604),(-.019,1.604,-.044,1.579),
                (-.015,1.605,.02,1.584),(.02,1.584,.024,1.558),
                (.0,1.629,.037,1.62),(-.009,1.629,-.036,1.628),
                (-.036,1.628,-.048,1.613),(.071,1.605,.193,1.605),
                (.193,1.605,.157,1.638),(.193,1.605,.157,1.572)):
        a,b,c,k=dxy
        g.rod((x+a,-.035,b),(x+c,-.035,k),.006,m,6)
    g.rod((x+.005,-.036,1.648),(x+.005,-.029,1.648),.01,m,10)
    _put(st,'转角绿灯',g,place(0.,B,0.),'五金')


def _backxy(x,y):
    return -126.+(x-y)/SQ,146.+(x+y)/SQ


def _ceilings(st,p):
    g=Shape()
    outline=((NECK,DY-(NECK-DX)*NX/NY),(EAST,DY+D0*NX),(EAST,BAY),
             (-106.849,BAY),(-106.849,NW),(-107.447,NW),(-107.447,VEST),
             (-110.281,VEST),(-110.281,NW),(PIER,NW),(PIER,DARK),(NECK,DARK))
    section(g,list(outline),CEIL,CEIL+.091,p['top'])
    cuboid(g,END,A,CEIL+.065,NECK,B,CEIL+.121,p['top'])
    for u,v in ((A,Y-.674),(Y-.519,Y+.519),(Y+.674,B)):
        cuboid(g,END,u,CEIL,NECK,v,CEIL+.068,p['top'])
    for u in (Y-.604,Y+.604):
        for x in (-114.97,-117.32,-120.51,-123.68,-125.211):
            _bevel(g,x,u,CEIL+.062,.151,.073,.008,p['iron'])
    for x in (END+.121,NECK-.137):
        g.box(x,Y,CEIL+.034,.248,B-A,.068,p['top'])
    _bevel(g,NECK+.09,Y,CEIL-.051,.252,B-A,.106,p['top'])
    section(g,[_backxy(BO,BS),(FOOT,BSEND),(FOOT,A),(END,A),(END,BEND),
               _backxy(BO,BN)],CEIL,CEIL+.091,p['top'])
    _put(st,'顶棚双槽',g)
    g=Shape()
    cuboid(g,BO,1.09,CEIL-.074,BN1,BN,CEIL+.008,p['top'])
    cuboid(g,BO,BS+.204,CEIL-.074,BS1-.186,-.606,CEIL+.004,p['top'])
    warm=colour(KEY+'背廊藏光',(.97,.617,.326),.41,glow=4.3)
    cuboid(g,BO+.082,BS+.083,CEIL-.021,BS1-.267,BS+.146,CEIL+.003,warm)
    _put(st,'背廊檐槽',g,BACK)

    g=Shape()
    pts=[(-107.594,147.729),(-107.594,Y),(-110.463,Y),(-108.808,152.688),
         (-115.92,Y),(-119.008,Y),(-122.414,Y),(-124.392,148.313)]
    pts.extend(_backxy(u,.256) for u in (-4.082,-1.623,1.283))
    for x,y in pts:
        _bevel(g,x,y,CEIL-.007,.267,.267,.021,p['trim'],.005,.0015)
        _bevel(g,x,y,CEIL-.018,.246,.246,.006,p['joint'],.003,.0008)
        _bevel(g,x,y,CEIL-.022,.221,.221,.006,p['glow'],.004,.0007)
    _put(st,'方形嵌灯',g,group='灯具')


# Small pool lights constrained by the ceiling and the solid wall returns.
# Keep the daylight opening clear and the illumination local to 31.
LIGHTS=((-107.591,147.729,.411,.411,24.),(-110.463,Y,.48,.48,29.),
        (-115.92,Y,.43,.43,18.),(-119.008,Y,.41,.41,16.),
        (-122.414,Y,.39,.39,17.),(-124.392,148.313,.34,.34,17.),
        (*_backxy(-4.082,.256),.38,.38,19.),(*_backxy(-1.623,.256),.45,.45,21.))


def _lights(st):
    group=st.group('音乐厅局部照明')
    for i,(x,y,w,h,power) in enumerate(LIGHTS):
        name=KEY+'廊灯'+str(i+1)
        require(name not in d.objects,'Duplicate hall lamp')
        light=d.lights.new(name,'AREA')
        light.shape='RECTANGLE'
        light.size,light.size_y=w,h
        light.energy=power
        light.color=(1.,.965,.914)
        light.specular_factor=.236
        light.spread=1.346 if i==0 else 1.92
        light.use_shadow=True
        light.use_custom_distance=True
        light.cutoff_distance=4.35
        ob=d.objects.new(name,light)
        ob.location=(x,y,CEIL-.043)
        ob['HZ2_依据']='嵌灯下的局部照明。强度与配光按踏步和石面可读性估计。'
        group.objects.link(ob)
        st.objects.append(name)


def install(st):
    require(st.full and st.s is None and st.key==TAG,'Use the walkable hall only')
    require(PORT in scene('31').objects and GLASS in scene('31').objects,'Install the portal first')
    p=_surfaces()
    _paving(st,p)
    _entry(st,p)
    _vestibule(st,p)
    _passage(st,p)
    _music_wall(st,p)
    _doors(st,p)
    _fire(st,p)
    _equipment(st,p)
    _plates(st,p)
    _instruments(st)
    _exit_marker(st,p)
    _ceilings(st,p)
    _lights(st)
    import gallery_lobby_plants
    gallery_lobby_plants.install(st,KEY,_put,Z)
    bpy.context.view_layer.update()


def _read(ob):
    """Recreate a piano's untransformed local mesh after saving a file."""
    g=Shape()
    g.verts=[tuple(v.co) for v in ob.data.vertices]
    g.faces=[tuple(f.vertices) for f in ob.data.polygons]
    g.mats=list(ob.data.materials)
    g.indices=[f.material_index for f in ob.data.polygons]
    return g


def _check_recess(sc,body,bench):
    """Verify the occupied bay, including its floor and ceiling, in world metres."""
    world=Matrix.Identity(4)
    upright=tree([body],world)
    seat=tree([bench],world)
    walls=tree([sc.objects[KEY+n] for n in ('琴侧返墙','合琴内衬','琴侧窄柱','北侧门楣',
                                           '琴边开关','琴侧绿牌','顶棚双槽')],world)
    require(not upright.overlap(walls) and not seat.overlap(walls) and not upright.overlap(seat),
            'Piano and bench clear of returns')
    xyz=[body.matrix_world@v.co for v in body.data.vertices]
    left=min(q.x for q in xyz)-NECK
    right=PIER-max(q.x for q in xyz)
    rear=DARK-max(q.y for q in xyz)
    require(left>.106 and right>.14 and rear>.009,'Closed piano recess clearance')
    require(abs(max(q.z for q in xyz)-2.3421)<.0002 and abs(min(q.z for q in xyz)-Z)<.0002,
            'Closed piano cap and wheel levels')
    floor_ob=sc.objects[KEY+'入口拼花']
    paving=tree([floor_ob],world)
    count=0
    for j in range(12):
        y=NW+.027+.049*j
        for dx in (.024,.076,.133):
            p=(PIER-dx,y,Z+.28)
            for shape,target,sign in ((paving,Z,-1.),(walls,CEIL,1.)):
                pt=shape.ray_cast(p,(0.,0.,sign),3.27)[0]
                require(pt is not None and abs(pt.z-target)<.017,'Piano recess slab extent')
                count+=1
    for z in (1.176,2.591,3.882):
        for y in (NW+.102,DARK-.129):
            pt=walls.ray_cast((PIER-.158,y,z),(1.,0.,0.),.20)[0]
            require(pt is not None and abs(pt.x-PIER)<.002,'Inside face of piano pier')
            count+=1
    for x,ink in ((-111.821,False),(-111.795,True),(-111.696,True),(-111.668,False)):
        pt,_,i,_=paving.ray_cast((x,150.81,Z+.11),(0.,0.,-1.),.13)
        require(pt is not None and abs(pt.z-Z)<.001,'Recess paving')
        material=floor_ob.data.materials[floor_ob.data.polygons[i].material_index]
        require((material.name==KEY+'墨色拼线')==ink,'Piano inlay width')
        count+=1
    gold=body.data.materials.find(KEY+'琴盖贴金')
    ink=[body.data.vertices[i].co for face in body.data.polygons
         if face.material_index==gold for i in face.vertices]
    require(ink and abs(min(q.x for q in ink)+.665)<.004 and
            abs(max(q.x for q in ink)+.191)<.004 and
            abs(max(q.z for q in ink)-1.210)<.004 and
            abs(min(q.z for q in ink)-1.158)<.004,'Piano dedication dimensions')
    return dict(cap_z=round(max(q.z for q in xyz),5),recess_probes=count,
                clearance=[round(v,4) for v in (left,right,rear)])


def _keys(sc):
    summaries={}
    for kind,label,(x,y,a) in INSTRUMENTS:
        body=sc.objects[KEY+label+'立式琴']
        bench=sc.objects[KEY+label+'长凳']
        pose,opts=_instrument_plan(kind,x,y,a)
        u,v,yaw=opts['bench_pose']
        for ob,frame in ((body,pose),(bench,pose@place(u,v,0.,yaw))):
            require(max((m-n).length for m,n in zip(ob.matrix_world,frame))<.00012,
                    'Instrument register '+ob.name)
        summaries[kind]=piano.verify_shapes(kind,_read(body),_read(bench),**opts)
        if kind=='closed':
            summaries[kind].update(_check_recess(sc,body,bench))
    return summaries


def _glazing(sc):
    """Count the glass faces in both directions with the original shell present."""
    glass=sc.objects[PORT]
    local=tree([glass],Matrix.Identity(4))
    wall=tree([sc.objects[n] for n in (PORT,ANNEX,TAG+portal.SKIN,KEY+'双窗内墙',
                                      KEY+'上亮内返',KEY+'窗洞与石台')],Matrix.Identity(4))
    count=0
    for k,(a,b,z,h) in enumerate(portal.SECTIONS[:4]):
        for level in ((z+h)*.5,) if k>1 else ((z+2.196)*.5,(2.196+h)*.5):
            for x,sign in ((EAST-.02,1.),(FACE+.04,-1.)):
                ray=(x,(a+b)*.5,level)
                direction=(sign,0.,0.)
                point,_,index,_=local.ray_cast(ray,direction,.59)
                require(point is not None and abs(point.x-(FACE-.086-.004*sign))<.0001,
                        'Blocked lobby frame')
                m=glass.data.materials[glass.data.polygons[index].material_index]
                require(m.name==TAG+'双窗冷玻璃' and m.diffuse_color[3]<.34,'Missing clear glazing')
                first=wall.ray_cast(ray,direction,.59)[0]
                require(first is not None and (point-first).length<.0001,'Wall through glazing')
            count+=1
    return count


def _walk(hall):
    samples=[]
    # Three tracks enter through the actual opening and turn to align
    # with the inlay. Continue over both flights and the narrow return.
    for dy in (-.451,.037,.478):
        for i in range(15):
            t=i/14.
            x=-103.524-3.423*t
            y=portal.MID+(Y-portal.MID)*max(0.,2.*t-1.)
            samples.append((x,y+dy,Z))
        for xa,xb,z in ((-106.963,STAIR+.078,Z),(LAND-.089,DOWN+.079,UP),
                        (FOOT-.09,-125.924,Z)):
            for j in range(30):
                samples.append((xa+(xb-xa)*j/29,Y+dy,z))
        for base,k in ((STAIR,-1.),(FOOT,1.)):
            for i in range(4):
                samples.append((base+GO*(i+.5)*k,Y+dy,Z+(i+1)*STEP))
        for i in range(20):
            samples.append((-108.839+dy,Y+i*.213,Z))
        for j in range(35):
            samples.append((*_backxy(3.58-j*.248,.239+dy),Z))
    for x,y,z in samples:
        foot=hall.ray_cast((x,y,z+1.986),(0.,0.,-1.),2.032)[0]
        require(foot is not None and abs(foot.z-z)<.018,'Lobby clearance '+str((x,y,z,foot)))
    for x,k in ((STAIR,-1.),(FOOT,1.)):
        for i in range(5):
            for y in (A+.159,Y+.17,B-.162):
                q=(x+k*(GO*i-.113),y,Z+STEP*(i+.51))
                hit=hall.ray_cast(q,(k,0.,0.),.2)[0]
                require(hit is not None and abs(hit.x-x-k*GO*i)<.012,'Missing lobby riser')
    return len(samples)


def _spill(hall,lamps):
    """Sample the falloff cone, including the strip joint at a stair nose."""
    count=0
    for ob in lamps:
        r=ob.data.size*.48
        p=ob.matrix_world.translation
        for dx,dy in ((0.,0.),(r,0.),(-r,0.),(0.,r),(0.,-r)):
            start=p+Vector((dx,dy,0.))
            for j in range(8):
                radius=tan(.5*ob.data.spread*j/7.)
                for i in range(36):
                    direction=Vector((cos(i*pi/18)*radius,sin(i*pi/18)*radius,-1.))
                    hit=hall.ray_cast(start,direction,8.)[0]
                    require(hit is not None and hit.z>Z-.17 and hit.x<-103.86,
                            'Escaped lobby light '+ob.name)
                    count+=1
    return count


def _check_signs(sc):
    """Read the rebuilt wall section and signs back from the installed meshes."""
    samples=0

    def inspect(label,pose,probes,face):
        nonlocal samples
        ob=sc.objects[KEY+label]
        shape=tree([ob],pose)
        for x,z,y,material in probes:
            hit,_,i,_=shape.ray_cast((x,-.36,z),(0.,1.,0.),.47)
            require(hit is not None and abs(hit.y-y)<.00019 and
                    ob.data.materials[ob.data.polygons[i].material_index].name==KEY+material,
                    'Lobby sign surface '+str((label,x,z,hit)))
            samples+=1
        # Counts refer to the actual triangles of the front ink and its
        # side walls, so a blank plate cannot pass the placement checks.
        for material,minimum in face:
            slots={i for i,m in enumerate(ob.data.materials) if m.name==KEY+material}
            require(sum(p.material_index in slots for p in ob.data.polygons)>=minimum,
                    'Lobby ink missing '+label+material)

    inspect('琴侧绿牌',place(NECK,0.,0.,pi/2),
            ((150.556,3.025,-.039,'绿标釉面'),(150.603,2.973,-.04092,'浅金方片')),
            (('丝印白',700),))
    inspect('北窗禁烟牌',place(-106.849,0.,0.,pi/2),
            ((151.296,2.889,-.00357,'消防朱红字'),(151.298,2.947,-.00508,'消防朱红字'),
             (151.524,3.010,-.003,'丝印白')),(('禁烟黑印',380),))
    inspect('门侧绿牌',OBLIQUE,((-.749,3.040,-.0088,'屏幕暗面'),),
            (('丝印白',380),))
    inspect('折墙铜牌',OBLIQUE,((-2.251,3.177,-.030,'家校牌黄铜'),),
            (('匾额藏蓝',700),('砖红小印',300)))
    inspect('红箱与铝框',OBLIQUE,
            ((-1.280,3.172,-.0215,'亚光铝板'),(-1.519,2.655,-.021,'烟色钢化'),
             (-1.333,1.654,-.224,'应急箱茶玻璃'),(-1.659,1.593,-.2285,'消防红漆'),
             (-.705,1.189,-.1695,'灭火器箱深红漆'),(-1.895,1.312,-.0137,'乳色搪瓷')),
            (('消防朱红字',500),('丝印白',2500)))
    x,y,angle=INSTRUMENTS[1][2]
    inspect('合琴立式琴',_instrument_plan('closed',x,y,angle)[0],
            (), (('琴盖贴金',350),))
    inspect('前室暗板',place(0.,VEST,0.),
            ((-109.887,3.212,-.02479,'丝印白'),(-107.735,3.212,-.02479,'丝印白'),
             (-108.818,3.143,-.039,'绿标釉面')),(('丝印白',70),))
    wall=tree([sc.objects[KEY+'厅侧折墙']],OBLIQUE)
    box=tree([sc.objects[KEY+'红箱与铝框']],OBLIQUE)
    a,b,z,h=HYDRANT
    openings=returns=0
    for i in range(9):
        x=a+(b-a)*(i+.5)/9.
        for j in range(11):
            level=z+(h-z)*(j+.5)/11.
            pt=wall.ray_cast((x,-.311,level),(0.,1.,0.),.432)[0]
            back=box.ray_cast((x,.175,level),(0.,-1.,0.),.12)[0]
            require(pt is None and back is not None and abs(back.y-.100)<.00012,
                    'Hydrant opening or back panel')
            openings+=1
        for level in (z-.009,h+.009,3.159):
            pt=wall.ray_cast((x,-.03,level),(0.,1.,0.),.04)[0]
            require(pt is not None and abs(pt.y)<.0021,'Hydrant lower or upper return')
            returns+=1
    for x in (a-.009,b+.009):
        for j in range(11):
            level=z+(h-z)*(j+.5)/11.
            pt=wall.ray_cast((x,-.03,level),(0.,1.,0.),.04)[0]
            require(pt is not None and abs(pt.y)<.0021,'Hydrant jamb')
            returns+=1
    # The short right jamb controls visibility of the green pictogram as
    # the camera passes the vestibule. Probe its two edges and the head.
    frame=tree([sc.objects[KEY+n] for n in
        ('北侧黑框','北侧门楣','前室短墙1')],Matrix.Identity(4))
    sections=0
    for y in (151.216,151.501,151.756):
        for level in (1.026,1.96,2.82,3.41):
            pt=frame.ray_cast((JAMB-.37,y,level),(1.,0.,0.),.58)[0]
            require(pt is not None and abs(pt.x-JAMB)<.00012,'Vestibule right jamb')
            sections+=1
        pt=frame.ray_cast((JAMB-.051,y,3.317),(0.,0.,1.),.33)[0]
        require(pt is not None and abs(pt.z-3.483)<.00012,'Vestibule head')
        sections+=1
    for y in (151.245,151.706):
        pt=frame.ray_cast((POST+.10,y,2.256),(-1.,0.,0.),.12)[0]
        require(pt is not None and abs(pt.x-POST)<.00012,'Vestibule right return')
        sections+=1
    floor=tree([sc.objects[KEY+'入口拼花']],Matrix.Identity(4))
    edges=0
    for i in range(23):
        for dx in (.006,.026,.049,.085):
            q=(JAMB-dx,NW+.013+.025*i,Z+.112)
            pt=floor.ray_cast(q,(0.,0.,-1.),.156)[0]
            require(pt is not None and abs(pt.z-Z)<.017,'Vestibule paving at jamb')
            edges+=1
    return dict(edge_floor=edges,samples=samples,opening=openings,returns=returns,sections=sections,
                lettering=len(_TYPE),diagrams=6,cabinets=3)


def verify():
    sc=scene('31')
    owned=[o for o in sc.objects if o.name.startswith(KEY)]
    require(owned and all(list(o.users_scene)==[sc] for o in owned),'Lobby must stay in 31')
    lamps=[o for o in owned if o.type=='LIGHT']
    meshes=[o for o in owned if o.type=='MESH']
    require(len(lamps)==len(LIGHTS) and all(
        o.data.type=='AREA' and o.data.use_custom_distance and o.data.use_shadow
        and o.data.cutoff_distance<=4.36 and 0.<o.data.energy<31.
        and abs(o.matrix_world.translation.z-CEIL+.043)<.0001 for o in lamps),'Lobby ceiling lights')
    for name in ('入口拼花','合琴内衬','下阶落地','北侧黑框','顶棚双槽','双向石阶','音乐方砖',
                 '梯前木门','梯后木门','下层浅木门','上层浅木门','菱格对门','菱格侧门','斜廊侧门',
                 '西侧门套','东侧门套','北面盆花','窗侧盆花','窗下弧冠','北墙阔叶','窗内阔叶',
                 '红箱与铝框','转角斜铺','饮水机','落地屏'):
        require(KEY+name in sc.objects,'Lobby part missing '+name)
    signs=_check_signs(sc)
    notes=_keys(sc)
    panes=_glazing(sc)
    local=Matrix.Identity(4)
    hall=tree(meshes,local)
    # The master can have either the original shared wall or a private
    # five-window lining. Only inspect the adjoining systems in this file.
    import gallery_east, gallery_understair
    checked=0
    for name in (ANNEX,'铝合金窗组.2473','合 · 扇形礼堂 · 放射状前缘',
                 gallery_east.SHELL,gallery_east.LINING,gallery_east.INNER,
                 gallery_understair.FLOOR,'J5·台口·浅木台唇和双侧踏步',
                 TAG+'台唇及两侧五级踏步',TAG+'西南五窗内衬和前排木门',
                 TAG+'西南侧墙波浪木带',TAG+'东北侧墙波浪木带',
                 '29 镜框 · 深木场墙与大屏','J5·台口·弯折侧墙及两块弧屏',
                 '29 边幕 · 酒红侧帷及绒质天幕'):
        ob=sc.objects.get(name)
        if ob is not None:
            require(not hall.overlap(tree([ob],local)),'Lobby crosses '+name)
            checked+=1
    del hall
    arches=[sc.objects[n] for n in (ANNEX,PORT,GLASS,TAG+portal.SKIN,TAG+portal.THRESHOLD)]
    hall=tree(meshes+arches,local)
    steps=_walk(hall)
    rays=_spill(hall,lamps)
    return dict(meshes=len(meshes),lights=len(lamps),rays=rays,panes=panes,pianos=notes,
                floor_samples=steps,risers=10,adjacent=checked,signs=signs)


# Hand-drawn outlines for the public notices above. Half-em = 240.
# Each part has a counterclockwise contour followed by its cutouts. No
# font files, photos, names or external resources are needed.
_TYPE={
    '请':(
        (
            (225,205,105,205,105,245,55,245,55,205,-65,205,-65,155,55,155,55,145,
             -45,145,-45,95,55,95,55,85,-85,85,-85,35,245,35,245,85,105,85,
             105,95,205,95,205,145,105,145,105,155,225,155),
        ),
        (
            (-180,235,-215,200,-120,105,-85,140),
        ),
        (
            (205,-245,205,25,-45,25,-45,-81,-60,-65,-115,-121,-115,85,-245,85,-245,35,
             -165,35,-165,-208,-143,-217,-45,-119,-45,-245,5,-245,5,-165,155,-165,155,-195,
             95,-195,95,-245),
            (155,-45,5,-45,5,-25,155,-25),
            (5,-95,155,-95,155,-115,5,-115),
        ),
    ),
    '说':(
        (
            (-15,234,-54,205,6,125,-65,125,-65,-65,10,-65,-3,-128,-95,-220,-60,-255,
             43,-152,60,-65,95,-65,95,-225,218,-225,251,-124,204,-109,182,-175,145,-175,
             145,-65,225,-65,225,125,131,125,194,228,152,254,74,125,67,125),
            (-15,-15,-15,75,175,75,175,-15,42,-15,21,-11,20,-15),
        ),
        (
            (-180,235,-215,200,-120,105,-85,140),
        ),
        (
            (-143,-217,-25,-100,-60,-65,-115,-121,-115,85,-245,85,-245,35,-165,35,-165,-208),
        ),
    ),
    '普':(
        (
            (-225,165,-225,115,-181,115,-194,107,-139,25,-245,25,-245,-25,245,-25,245,25,
             139,25,194,107,181,115,225,115,225,165,99,165,155,220,120,255,30,165,
             -30,165,-120,255,-155,220,-99,165),
            (-141,115,-85,115,-85,25,-99,25,-86,33),
            (35,115,35,25,-35,25,-35,115),
            (85,25,85,115,141,115,86,33,99,25),
        ),
        (
            (185,-35,-185,-35,-185,-245,185,-245),
            (135,-85,135,-115,-135,-115,-135,-85),
            (135,-195,-135,-195,-135,-165,135,-165),
        ),
    ),
    '通':(
        (
            (-200,235,-235,200,-140,105,-105,140),
        ),
        (
            (-245,85,-245,35,-165,35,-165,-128,-254,-195,-225,-234,-140,-171,-68,-225,245,-225,
             245,-175,225,-175,225,105,104,105,218,200,209,225,-85,225,-85,175,112,175,
             58,131,-7,174,-34,133,9,105,-85,105,-85,-151,-115,-128,-115,85),
            (45,-105,45,-175,-35,-175,-35,-105),
            (45,-25,45,-55,-35,-55,-35,-25),
            (175,-55,95,-55,95,-25,175,-25),
            (175,-105,175,-135,135,-135,135,-175,95,-175,95,-105),
            (45,25,-35,25,-35,55,45,55),
            (175,25,95,25,95,55,175,55),
        ),
    ),
    '话':(
        (
            (-245,85,-245,35,-165,35,-165,-208,-143,-217,-45,-119,-45,-225,205,-225,205,-15,
             105,-15,105,35,245,35,245,85,105,85,105,163,212,206,194,252,75,205,
             55,205,55,201,-68,180,-60,132,55,151,55,85,-85,85,-85,35,55,35,
             55,-15,-45,-15,-45,-81,-60,-65,-115,-121,-115,85),
            (155,-65,155,-175,5,-175,5,-65),
        ),
        (
            (-180,235,-215,200,-120,105,-85,140),
        ),
    ),
    '用':(
        (
            (205,225,-205,225,-205,-96,-251,-236,-204,-251,-155,-104,-155,-85,-25,-85,-25,-245,
             25,-245,25,-85,155,-85,155,-195,75,-195,75,-245,205,-245),
            (25,175,155,175,155,85,25,85),
            (-155,85,-155,175,-25,175,-25,85),
            (-25,-35,-155,-35,-155,35,-25,35),
            (155,35,155,-35,25,-35,25,35),
        ),
    ),
    '规':(
        (
            (-255,-204,-216,-235,-117,-111,-113,-89,-44,-175,-5,-144,-100,-25,-25,-25,-25,-85,
             25,-85,25,175,155,175,155,-85,205,-85,205,225,-25,225,-25,145,-95,145,
             -95,245,-145,245,-145,145,-225,145,-225,95,-145,95,-145,25,-245,25,-245,-25,
             -150,-25,-152,-34,-155,-36,-153,-38,-163,-89),
            (-95,25,-95,95,-25,95,-25,25),
        ),
        (
            (-40,-255,82,-133,95,-88,95,-225,219,-225,250,-102,202,-90,181,-175,145,-175,
             145,-55,105,-55,115,-24,115,145,65,145,65,-16,38,-107,-75,-220),
        ),
    ),
    '范':(
        (
            (-245,135,-105,135,-105,75,-65,75,-65,-195,-6,-225,219,-225,250,-102,202,-90,
             181,-175,6,-175,-15,-165,-15,35,115,35,115,-27,76,-53,4,-29,-11,-76,
             84,-107,165,-53,165,85,105,85,105,135,245,135,245,185,105,185,105,245,
             55,245,55,185,-55,185,-55,245,-105,245,-105,185,-245,185),
            (55,135,55,85,-55,85,-55,135),
        ),
        (
            (-185,114,-214,75,-95,-14,-66,25),
        ),
        (
            (-225,14,-254,-25,-135,-114,-106,-75),
        ),
        (
            (-235,-220,-200,-255,-65,-120,-100,-85),
        ),
    ),
    '字':(
        (
            (-225,165,-225,15,-175,15,-175,115,175,115,175,15,225,15,225,165,50,165,
             -40,255,-75,220,-19,165),
        ),
        (
            (245,-35,44,-35,158,60,149,85,-145,85,-145,35,52,35,-25,-28,-25,-35,
             -245,-35,-245,-85,-25,-85,-25,-175,-105,-175,-105,-225,25,-225,25,-85,245,-85),
        ),
    ),
    '管':(
        (
            (-226,114,-194,94,-153,161,-110,161,-65,94,-38,112,-5,79,-219,79,-219,-19,
             -181,-19,-181,41,181,41,181,-19,219,-19,219,79,45,79,47,80,16,110,
             47,161,90,161,135,94,166,115,135,161,239,161,239,199,110,199,105,206,
             94,199,69,199,86,226,54,246,25,199,21,199,21,192,-11,138,-20,147,
             -41,126,-65,161,-1,161,-1,199,-90,199,-95,206,-106,199,-131,199,-114,226,
             -146,246,-175,199,-179,199,-179,192),
        ),
        (
            (179,-219,179,-111,-101,-111,-101,-79,139,-79,139,19,-139,19,-139,-219),
            (-101,-19,101,-19,101,-41,-101,-41),
            (141,-149,141,-181,-101,-181,-101,-149),
        ),
    ),
    '理':(
        (
            (-242,202,-242,158,-162,158,-162,42,-242,42,-242,-2,-162,-2,-162,-135,-248,-167,
             -233,-208,-32,-133,-36,-122,68,-122,68,-178,-82,-178,-82,-222,242,-222,242,-178,
             112,-178,112,-122,222,-122,222,-78,112,-78,112,-22,222,-22,222,222,-42,222,
             -42,202),
            (-42,42,-118,42,-118,158,-42,158),
            (68,-22,68,-78,-42,-78,-42,-108,-47,-92,-118,-119,-118,-2,-42,-2,-42,-22),
            (112,178,178,178,178,122,112,122),
            (2,178,68,178,68,122,2,122),
            (112,78,178,78,178,22,112,22),
            (2,78,68,78,68,22,2,22),
        ),
    ),
    '责':(
        (
            (242,82,22,82,22,98,182,98,182,142,22,142,22,158,202,158,202,202,
             22,202,22,242,-22,242,-22,202,-202,202,-202,158,-22,158,-22,142,-182,142,
             -182,98,-22,98,-22,82,-242,82,-242,38,242,38),
        ),
        (
            (-162,22,-162,-162,-119,-162,-228,-209,-211,-248,-48,-178,1,-130,-9,-151,211,-249,
             229,-209,122,-162,162,-162,162,22),
            (16,-115,22,-109,22,-22,118,-22,118,-160),
            (-22,-22,-22,-91,-72,-142,-118,-162,-118,-22),
        ),
    ),
    '任':(
        (
            (-65,158,-58,115,58,135,58,22,-82,22,-82,-22,58,-22,58,-178,-62,-178,
             -62,-222,222,-222,222,-178,102,-178,102,-22,242,-22,242,22,102,22,102,144,
             227,186,214,227,76,182,58,182,58,178),
        ),
        (
            (-91,248,-154,102,-162,102,-162,88,-250,-23,-217,-50,-162,18,-162,-242,-118,-242,
             -118,76,-52,231),
        ),
    ),
    '人':(
        (
            (-24,250,-47,47,-84,-47,-140,-121,-258,-216,-224,-258,-100,-159,-36,-73,3,25,
             15,-10,78,-137,223,-258,258,-217,122,-103,65,10,19,148,30,244),
        ),
    ),
    '禁':(
        (
            (-1,179,-101,179,-101,239,-139,239,-139,179,-239,179,-239,141,-160,141,-246,38,
             -218,14,-139,108,-139,1,-101,1,-101,95,-40,33,-13,60,-95,141,-1,141),
        ),
        (
            (-179,-39,179,-39,179,-1,-179,-1),
        ),
        (
            (239,-81,-239,-81,-239,-119,-104,-119,-226,-217,-203,-246,-74,-143,-93,-119,-19,-119,
             -19,-201,-79,-201,-79,-239,19,-239,19,-119,93,-119,74,-143,203,-246,226,-217,
             104,-119,239,-119),
        ),
        (
            (239,179,139,179,139,239,101,239,101,179,1,179,1,141,80,141,-6,38,
             22,14,101,108,101,1,139,1,139,108,218,14,246,38,160,141,239,141),
        ),
    ),
    '止':(
        (
            (222,62,42,62,42,242,-2,242,-2,-178,-98,-178,-98,122,-142,122,-142,-178,
             -242,-178,-242,-222,242,-222,242,-178,42,-178,42,18,222,18),
        ),
    ),
    '吸':(
        (
            (-242,-142,-88,-142,-150,-224,-116,-250,-41,-151,1,-45,6,13,20,-30,75,-112,
             8,-162,-70,-214,-46,-250,32,-198,99,-148,104,-155,223,-250,250,-217,136,-125,
             130,-116,179,-51,229,74,223,82,133,82,189,213,183,222,-82,222,-82,182,
             -242,182),
            (20,178,127,178,71,47,77,38,168,38,141,-29,105,-78,60,-10,15,123),
            (-78,-128,-78,178,-23,178,-41,-35),
            (-198,-98,-198,138,-122,138,-122,-98),
        ),
    ),
    '烟':(
        (
            (242,-222,242,222,-42,222,-42,167,-46,170,-98,91,-98,242,-142,242,-142,27,
             -150,14,-144,10,-161,-92,-250,-226,-214,-250,-119,-108,-118,-97,-43,-190,-42,-189,
             -42,-222),
            (-42,-123,-108,-40,-99,12,-42,99),
            (198,62,122,62,122,162,78,162,78,62,2,62,2,178,198,178),
            (2,-148,37,-170,100,-69,107,-49,174,-150,198,-134,198,-178,2,-178),
            (78,18,78,12,70,6,76,-3,60,-51,2,-145,2,18),
            (198,-109,122,7,122,18,198,18),
        ),
        (
            (-206,147,-247,134,-194,-27,-153,-14),
        ),
    ),
    '消':(
        (
            (-180,231,-211,200,-120,109,-89,140),
        ),
        (
            (193,230,110,93,129,82,92,82,92,242,48,242,48,82,11,82,30,96,
             -56,210,-90,184,-13,82,-62,82,-62,-242,-18,-242,-18,-142,178,-142,178,-198,
             98,-198,98,-242,222,-242,222,82,154,82,230,207),
            (178,38,178,-18,-18,-18,-18,38),
            (-18,-98,-18,-62,178,-62,178,-98),
        ),
        (
            (-224,110,-250,76,-136,-10,-110,24),
        ),
        (
            (-192,-229,-91,-52,-128,-31,-229,-208),
        ),
    ),
    '火':(
        (
            (210,165,175,190,55,23,14,147,24,239,-19,244,-41,45,-79,-49,-136,-125,
             -250,-217,-223,-250,-104,-155,-41,-71,1,35,2,45,20,-8,83,-134,223,-250,
             250,-217,117,-106,60,7,85,-10),
        ),
        (
            (-149,168,-188,151,-111,-28,-72,-11),
        ),
    ),
    '栓':(
        (
            (251,60,156,154,84,251,76,251,4,154,-38,112,-38,122,-118,122,-118,242,
             -162,242,-162,122,-242,122,-242,78,-164,78,-249,-111,-209,-129,-162,-22,-162,-242,
             -118,-242,-118,-22,-63,-90,-42,-73,-42,-102,58,-102,58,-178,-82,-178,-82,-222,
             242,-222,242,-178,102,-178,102,-102,202,-102,202,-58,102,-58,102,18,202,18,
             202,48,220,29),
            (-117,78,-72,78,-91,60,-60,29,-42,48,-42,18,58,18,58,-58,-34,-58,
             -118,48),
            (188,62,-28,62,36,126,80,184,124,126),
        ),
    ),
    '箱':(
        (
            (-147,250,-176,202,-182,202,-182,193,-230,113,-193,90,-152,158,-112,158,-66,90,
             -30,114,-60,158,-2,158,-30,113,-2,96,-2,42,-98,42,-98,122,-142,122,
             -142,42,-242,42,-242,-2,-157,-2,-249,-168,-212,-189,-142,-63,-142,-242,-98,-242,
             -98,-72,-20,-151,-2,-132,-2,-222,222,-222,222,102,151,102,170,114,140,158,
             242,158,242,202,112,202,106,210,93,202,74,202,90,227,53,250,24,202,
             18,202,18,193,2,165,2,202,-88,202,-94,210,-107,202,-126,202,-110,227),
            (-98,-2,-2,-2,-2,-108,-98,-11),
            (126,102,14,102,48,158,88,158),
            (178,2,42,2,42,58,178,58),
            (42,-42,178,-42,178,-88,42,-88),
            (178,-178,42,-178,42,-132,178,-132),
        ),
    ),
    '警':(
        (
            (239,199,183,199,168,204,166,199,89,199,106,226,74,246,45,199,41,199,
             41,192,9,139,-41,139,-41,161,19,161,19,199,-41,199,-41,239,-79,239,
             -79,199,-121,199,-121,239,-159,239,-159,199,-239,199,-239,161,-181,161,-195,139,
             -199,139,-199,132,-246,54,-214,34,-179,92,-179,11,-79,11,-79,1,-28,1,
             -25,-1,-239,-1,-239,-39,12,-39,20,-47,28,-39,239,-39,239,-1,229,-1,
             246,26,150,84,176,110,194,161,239,161),
            (25,1,120,58,219,-1,28,-1),
            (46,127,90,84,1,31,15,101,26,94),
            (-79,139,-121,139,-121,161,-79,161),
            (-35,39,-61,39,-61,99,-175,99,-173,101,-23,101),
            (-99,61,-99,49,-141,49,-141,61),
            (154,161,144,130,120,107,66,160),
        ),
        (
            (-159,-89,159,-89,159,-51,-159,-51),
        ),
        (
            (-159,-139,159,-139,159,-101,-159,-101),
        ),
        (
            (-159,-239,159,-239,159,-151,-159,-151),
            (121,-189,121,-201,-121,-201,-121,-189),
        ),
    ),
    '防':(
        (
            (242,142,126,142,44,250,10,224,72,142,-62,142,-31,213,-37,222,-222,222,
             -222,-242,-178,-242,-178,178,-93,178,-145,57,-82,-27,-82,-87,-105,-98,-162,-98,
             -162,-142,-95,-142,-38,-113,-38,-13,-95,63,-62,141,-62,98,18,98,18,2,
             0,-92,-90,-226,-54,-250,40,-108,62,-2,156,-2,140,-178,58,-178,58,-222,
             180,-222,204,41,62,42,62,98,242,98),
        ),
    ),
    '应':(
        (
            (242,162,69,162,-20,251,-51,220,8,162,-182,162,-182,-38,-201,-133,-249,-230,
             -210,-249,-159,-147,-138,-42,-138,118,242,118),
        ),
        (
            (11,108,-28,91,49,-88,88,-71),
        ),
        (
            (-89,68,-128,51,-51,-128,-12,-111),
        ),
        (
            (-162,-222,74,-222,87,-230,92,-222,242,-222,242,-178,118,-178,160,-109,227,94,
             186,107,120,-91,68,-178,-162,-178),
        ),
    ),
    '急':(
        (
            (-230,106,-206,70,-182,86,-182,78,31,78,40,69,49,78,138,78,138,42,
             -142,42,-142,-2,138,-2,138,-38,-182,-38,-182,-82,-174,-82,-250,-207,-213,-230,
             -130,-93,-149,-82,-102,-82,-102,-222,116,-222,147,-126,106,-113,84,-178,-58,-178,
             -58,-82,-49,-82,40,-171,71,-140,12,-82,149,-82,130,-96,216,-210,250,-184,
             173,-82,182,-82,182,122,92,122,153,182,145,202,-67,202,-50,224,-84,250,
             -122,202,-155,156),
            (68,158,31,122,-129,122,-125,124,-99,158),
        ),
    ),
    '非':(
        (
            (-38,242,-82,242,-82,142,-222,142,-222,98,-82,98,-82,22,-222,22,-222,-22,
             -82,-22,-82,-83,-246,-124,-236,-166,-82,-128,-82,-242,-38,-242,-38,-117,-34,-116,
             -38,-97),
        ),
        (
            (82,242,38,242,38,-242,82,-242,82,-142,242,-142,242,-98,82,-98,82,-22,
             222,-22,222,22,82,22,82,98,222,98,222,142,82,142),
        ),
    ),
    '紧':(
        (
            (-158,222,-202,222,-202,38,-158,38),
        ),
        (
            (204,222,-62,222,-62,178,-29,178,44,106,32,100,-66,76,-60,52,-78,37,
             -78,242,-122,242,-122,18,-102,18,-174,-40,-164,-64,-73,-55,-134,-98,-125,-124,
             -113,-123,-230,-217,-203,-250,-70,-143,-88,-121,-22,-116,-22,-198,-82,-198,-82,-242,
             22,-242,22,-112,186,-100,193,-82,100,11,81,-9,80,-1,130,35,110,64,
             231,12,248,51,131,102,134,103,212,206),
            (101,67,-1,-4,-69,-11,-10,37,-15,44,48,60,81,76),
            (137,178,106,137,84,126,32,178),
            (112,-62,-23,-72,14,-46,84,-39,83,-34),
        ),
        (
            (70,-143,203,-250,230,-217,97,-110),
        ),
    ),
    '情':(
        (
            (222,202,102,202,102,242,58,242,58,202,-62,202,-62,158,58,158,58,142,
             -42,142,-42,98,58,98,58,82,-47,82,-90,169,-118,155,-118,242,-162,242,
             -162,-242,-118,-242,-118,129,-82,55,-82,38,-73,38,-70,31,-55,38,242,38,
             242,82,102,82,102,98,202,98,202,142,102,142,102,158,222,158),
        ),
        (
            (-175,118,-218,125,-245,-38,-202,-45),
        ),
        (
            (-42,-242,2,-242,2,-162,158,-162,158,-198,98,-198,98,-242,202,-242,202,22,
             -42,22),
            (158,-48,2,-48,2,-22,158,-22),
            (2,-92,158,-92,158,-118,2,-118),
        ),
    ),
    '况':(
        (
            (-200,211,-231,180,-120,69,-89,100),
        ),
        (
            (-106,-250,-24,-196,21,-128,38,-22,98,-22,98,-222,217,-222,246,-104,204,-94,
             183,-178,142,-178,142,-22,202,-22,202,222,-82,222,-82,-22,-5,-22,-21,-112,
             -56,-164,-130,-214),
            (-38,22,-38,178,158,178,158,22,22,22,2,25,2,22),
        ),
        (
            (-249,-210,-210,-229,-91,10,-130,29),
        ),
    ),
    '勿':(
        (
            (-230,-136,-204,-170,-105,-95,-40,-10,-4,118,72,118,40,-12,-17,-126,-130,-217,
             -103,-250,17,-154,80,-28,117,118,177,118,159,-97,142,-178,38,-178,38,-222,
             178,-222,201,-103,223,162,103,162,84,166,83,162,-17,162,-35,167,-36,162,
             -85,162,-51,230,-90,249,-133,162,-142,162,-142,145,-158,113,-251,20,-220,-11,
             -122,87,-107,118,-49,118,-80,10,-135,-65),
        ),
    ),
    '打':(
        (
            (-62,202,-62,158,78,158,78,-178,-2,-178,-2,-222,122,-222,122,158,242,158,
             242,202),
        ),
        (
            (-98,242,-142,242,-142,122,-242,122,-242,78,-142,78,-142,-22,-249,-69,-231,-109,
             -142,-69,-142,-178,-202,-178,-202,-222,-98,-222,-98,-50,-11,-11,-29,29,-98,-2,
             -98,78,-18,78,-18,122,-98,122),
        ),
    ),
    '开':(
        (
            (-222,202,-222,158,-102,158,-102,22,-242,22,-242,-22,-102,-22,-120,-111,-210,-223,
             -177,-250,-80,-129,-58,-22,78,-22,78,-242,122,-242,122,-22,242,-22,242,22,
             122,22,122,158,222,158,222,202),
            (78,22,-58,22,-58,158,78,158),
        ),
    ),
    '灭':(
        (
            (-242,222,-242,178,242,178,242,222),
        ),
        (
            (210,125,175,150,51,-24,15,84,24,159,-19,164,-41,-14,-78,-87,-153,-162,
             -249,-210,-230,-249,-127,-198,-42,-113,1,-26,2,-15,21,-70,85,-156,226,-250,
             250,-214,115,-124,59,-50,51,-26,85,-50),
        ),
        (
            (-150,109,-189,90,-110,-69,-71,-50),
        ),
    ),
    '器':(
        (
            (-202,242,-202,78,-25,78,-43,42,-242,42,-242,-2,-81,-2,-110,-20,-247,-66,
             -234,-107,-202,-97,-202,-242,-18,-242,-18,-78,-147,-78,-90,-60,-23,-15,-17,-2,
             13,-2,90,-59,147,-78,18,-78,18,-242,202,-242,202,-97,234,-107,247,-66,
             110,-21,85,-2,242,-2,242,42,189,42,152,78,202,78,202,242,18,242,
             18,95,-10,109,-18,91,-18,242),
            (-158,198,-62,198,-62,122,-158,122),
            (5,42,23,78,91,78,128,42,27,42,16,50,9,42),
            (62,198,158,198,158,122,62,122),
            (-158,-122,-62,-122,-62,-198,-158,-198),
            (62,-122,158,-122,158,-198,62,-198),
        ),
    ),
    '的':(
        (
            (-222,162,-222,-222,-18,-222,-18,12,-16,10,59,109,63,118,177,118,160,-178,
             78,-178,78,-222,200,-222,223,161,80,162,108,232,68,248,33,162,18,162,
             18,127,-18,78,-18,162,-105,162,-71,230,-110,249,-153,162),
            (-178,118,-145,118,-130,111,-127,118,-62,118,-62,2,-178,2),
            (-62,-178,-178,-178,-178,-42,-62,-42),
        ),
        (
            (43,50,10,23,117,-110,150,-83),
        ),
    ),
    '使':(
        (
            (242,162,102,162,102,242,58,242,58,162,-82,162,-52,231,-91,248,-154,102,
             -162,102,-162,88,-250,-23,-217,-50,-162,18,-162,-242,-118,-242,-118,76,-82,161,
             -82,118,58,118,58,102,-62,102,-62,-62,-33,-62,-50,-83,3,-126,-14,-144,
             -110,-216,-84,-250,14,-176,37,-153,69,-179,231,-248,248,-209,91,-141,68,-123,
             80,-111,92,-62,222,-62,222,102,102,102,102,118,242,118),
            (40,-89,34,-96,-8,-62,47,-62),
            (102,58,178,58,178,-18,102,-18),
            (-18,58,58,58,58,-18,-18,-18),
        ),
    ),
    '方':(
        (
            (-242,142,-242,98,-82,98,-82,22,-101,-73,-137,-146,-230,-216,-204,-250,-103,-174,
             -59,-87,-42,-2,136,-2,120,-178,18,-178,18,-222,160,-222,184,41,-38,42,
             -38,98,242,98,242,142,46,142,-36,250,-70,224,-8,142),
        ),
    ),
    '法':(
        (
            (-180,231,-211,200,-120,109,-89,140),
        ),
        (
            (48,242,48,142,-82,142,-82,98,48,98,48,22,-102,22,-102,-22,22,-22,
             -91,-210,-82,-224,180,-202,215,-250,250,-225,125,-50,90,-75,151,-161,-20,-175,
             72,-22,242,-22,242,22,92,22,92,98,222,98,222,142,92,142,92,242),
        ),
        (
            (-224,110,-250,76,-136,-10,-110,24),
        ),
        (
            (-229,-208,-192,-229,-91,-52,-128,-31),
        ),
    ),
    '杭':(
        (
            (242,142,126,142,44,250,10,224,72,142,-62,142,-62,122,-118,122,-118,242,
             -162,242,-162,122,-242,122,-242,78,-172,78,-248,-112,-208,-128,-162,-12,-162,-242,
             -118,-242,-118,-2,-63,-70,-30,-43,-118,68,-118,78,-18,78,-18,98,242,98),
        ),
        (
            (217,-222,246,-104,204,-94,183,-178,162,-178,162,42,-22,42,-22,-112,-110,-223,
             -77,-250,22,-128,22,-2,118,-2,118,-222),
        ),
    ),
    '州':(
        (
            (-206,127,-247,114,-194,-47,-153,-34),
        ),
        (
            (-2,222,-2,-7,-46,127,-87,114,-34,-47,-2,-37,-2,-202,42,-202,42,222),
        ),
        (
            (94,127,53,114,106,-47,147,-34),
        ),
        (
            (202,242,158,242,158,-242,202,-242),
        ),
        (
            (-196,-250,-120,-149,-98,-42,-98,222,-142,222,-142,-38,-160,-131,-230,-224),
        ),
    ),
    '市':(
        (
            (-242,162,-242,118,-22,118,-22,62,-182,62,-182,-182,-138,-182,-138,18,-22,18,
             -22,-242,22,-242,22,18,138,18,138,-138,78,-138,78,-182,182,-182,182,62,
             22,62,22,118,242,118,242,162,49,162,-40,251,-71,220,-12,162),
        ),
    ),
    '教':(
        (
            (-142,242,-142,162,-222,162,-222,118,-142,118,-142,62,-242,62,-242,18,-152,18,
             -250,-56,-224,-90,-159,-42,-72,-42,-121,-91,-247,-125,-235,-167,-122,-136,-122,-198,
             -182,-198,-182,-242,-78,-242,-78,-124,27,-95,15,-53,-37,-68,13,-18,8,-5,
             44,43,59,-48,94,-105,83,-126,-30,-217,-3,-250,117,-154,120,-148,123,-153,
             220,-251,251,-220,157,-127,143,-103,181,-27,199,98,242,98,242,142,182,142,
             162,144,161,142,97,142,127,234,86,247,51,142,38,142,38,107,4,62,
             -48,62,-42,67,-17,118,2,118,2,155,29,210,-10,229,-43,162,-98,162,
             -98,242),
            (-11,2,-108,2,-91,18,-28,18,-30,16),
            (-98,72,-98,118,-65,118,-78,93),
            (155,98,139,-13,116,-59,101,-32,80,92,82,98),
        ),
    ),
    '育':(
        (
            (230,43,181,84,180,103,160,102,116,138,242,138,242,182,29,182,-40,251,
             -71,220,-41,190,-49,182,-242,182,-242,138,-92,138,-173,57,-164,37,145,57,
             203,10),
            (97,97,-84,85,-31,138,11,138,20,129,29,138,51,138,50,137),
        ),
        (
            (-162,22,-162,-242,-118,-242,-118,-162,118,-162,118,-198,38,-198,38,-242,162,-242,
             162,22),
            (118,-22,118,-48,-118,-48,-118,-22),
            (-118,-118,-118,-92,118,-92,118,-118),
        ),
    ),
    '局':(
        (
            (-182,222,-182,22,-201,-114,-248,-232,-208,-248,-159,-126,-141,-2,176,-2,160,-178,
             102,-178,102,-38,-122,-38,-122,-182,78,-182,78,-222,200,-222,223,42,-138,42,
             -138,78,182,78,182,222),
            (138,178,138,122,-138,122,-138,178),
            (-78,-138,-78,-82,58,-82,58,-138),
        ),
    ),
    '家':(
        (
            (-222,162,-222,18,-178,18,-178,118,178,118,178,45,39,-48,-29,20,-11,38,
             162,38,162,82,-11,82,-20,91,-29,82,-162,82,-162,38,-72,38,-92,19,
             -227,-26,-214,-67,-68,-19,-60,-11,-51,-20,-92,-62,-208,-108,-192,-148,-68,-98,
             -20,-51,-1,-70,-72,-142,-228,-209,-211,-248,-48,-178,12,-118,18,-140,3,-198,
             -82,-198,-82,-242,37,-242,62,-140,48,-83,49,-82,105,-156,227,-230,250,-193,
             135,-124,91,-65,210,14,207,18,222,18,222,162,49,162,-40,251,-71,220,
             -12,162),
        ),
    ),
    '长':(
        (
            (-50,31,93,102,191,200,160,231,67,138,-69,70),
        ),
        (
            (226,-230,250,-194,116,-104,60,-22,242,-22,242,22,32,22,26,30,13,22,
             -78,22,-78,242,-122,242,-122,22,-242,22,-242,-22,-122,-22,-122,-223,-111,-230,
             49,-150,30,-111,-78,-165,-78,-22,8,-22,84,-136),
        ),
    ),
    '学':(
        (
            (-210,204,-148,122,-222,122,-222,-22,-178,-22,-178,78,73,78,86,70,92,78,
             178,78,178,-22,222,-22,222,122,120,122,190,226,154,250,68,122,23,122,
             -28,248,-68,232,-24,122,-94,122,-176,230),
        ),
        (
            (242,-58,41,-58,154,17,146,42,-142,42,-142,-2,49,-2,-22,-48,-22,-58,
             -242,-58,-242,-102,-22,-102,-22,-198,-102,-198,-102,-242,22,-242,22,-102,242,-102),
        ),
    ),
    '校':(
        (
            (242,142,126,142,44,250,10,224,72,142,-62,142,-62,122,-118,122,-118,242,
             -162,242,-162,122,-242,122,-242,78,-164,78,-249,-111,-209,-129,-162,-22,-162,-242,
             -118,-242,-118,-22,-63,-90,-30,-63,-46,-43,-37,-50,-14,-22,22,-112,49,-140,
             -89,-210,-70,-249,73,-178,80,-171,87,-178,230,-249,249,-210,111,-140,138,-112,
             179,-10,220,-51,251,-20,132,98,242,98),
            (27,98,-66,-18,-118,48,-117,78,-38,78,-38,98),
            (52,98,108,98,89,80,146,23,102,-88,80,-109,58,-88,17,16,70,83),
        ),
    ),
    '总':(
        (
            (-150,224,-88,142,-182,142,-182,-62,-175,-62,-249,-210,-210,-229,-131,-70,-149,-62,
             -102,-62,-102,-222,116,-222,147,-126,106,-113,84,-178,-58,-178,-58,-62,-49,-62,
             60,-171,91,-140,12,-62,149,-62,130,-73,213,-210,250,-187,174,-62,182,-62,
             182,142,88,142,150,224,116,250,34,142,-34,142,-116,250),
            (-138,98,138,98,138,-18,-138,-18),
        ),
    ),
    '二':(
        (
            (187,147,-187,147,-187,93,187,93),
        ),
        (
            (247,-113,-247,-113,-247,-167,247,-167),
        ),
    ),
    '中':(
        (
            (-27,-247,27,-247,27,-127,227,-127,227,147,27,147,27,247,-27,247,-27,147,
             -227,147,-227,-127,-27,-127),
            (-27,-73,-173,-73,-173,93,-27,93),
            (173,-73,27,-73,27,93,173,93),
        ),
    ),
    '指':(
        (
            (-162,242,-162,122,-242,122,-242,78,-162,78,-162,-27,-249,-70,-230,-109,-162,-75,
             -162,-178,-222,-178,-222,-222,-118,-222,-118,-53,-42,-15,-42,-242,202,-242,202,22,
             -42,22,-42,11,-50,29,-118,-5,-118,78,-42,78,-42,38,216,38,247,134,
             206,147,184,82,2,82,2,122,107,139,209,190,190,229,93,181,2,165,
             2,242,-42,242,-42,158,-45,158,-42,138,-42,122,-118,122,-118,242),
            (2,-22,158,-22,158,-88,2,-88),
            (158,-132,158,-198,2,-198,2,-132),
        ),
    ),
    '导':(
        (
            (102,-242,102,-82,242,-82,242,-38,102,-38,102,-2,196,-2,227,94,186,107,
             164,42,-138,42,-138,98,162,98,162,222,-182,222,-182,-2,58,-2,58,-38,
             -242,-38,-242,-82,-152,-82,-171,-100,-60,-211,-29,-180,-128,-82,58,-82,58,-198,
             -22,-198,-22,-242),
            (118,142,-138,142,-138,178,118,178),
        ),
    ),
    '站':(
        (
            (-242,122,-242,78,2,78,2,122,-56,122,-133,250,-170,227,-106,122),
        ),
        (
            (58,242,58,22,-2,22,-2,-222,222,-222,222,22,102,22,102,98,242,98,
             242,142,102,142,102,242),
            (178,-22,178,-178,42,-178,42,-22),
        ),
        (
            (-234,-227,-99,-182,-83,-185,-81,-177,-13,-154,-26,-113,-72,-128,-35,57,-77,65,
             -116,-128,-164,66,-206,56,-156,-146,-117,-137,-119,-143,-247,-186),
        ),
    ),
    '示':(
        (
            (-182,202,-182,158,182,158,182,202),
        ),
        (
            (-242,82,-242,38,-22,38,-22,-198,-102,-198,-102,-242,22,-242,22,38,242,38,
             242,82),
        ),
        (
            (104,10,70,-16,216,-210,250,-184),
        ),
        (
            (-220,-211,-143,-133,-70,-13,-107,10,-177,-107,-251,-180),
        ),
    ),
    '生':(
        (
            (222,122,22,122,22,242,-22,242,-22,122,-123,122,-93,214,-134,227,-179,90,
             -250,-4,-216,-30,-141,70,-138,78,-22,78,-22,-18,-182,-18,-182,-62,-22,-62,
             -22,-178,-242,-178,-242,-222,242,-222,242,-178,22,-178,22,-62,202,-62,202,-18,
             22,-18,22,78,222,78),
        ),
    ),
    '届':(
        (
            (-249,-232,-208,-249,-158,-126,-138,-2,-138,78,18,78,18,42,-122,42,-122,-222,
             202,-222,202,42,62,42,62,78,202,78,202,222,-182,222,-182,2,-202,-114),
            (-78,-68,-78,-2,18,-2,18,-68),
            (-78,-178,-78,-112,18,-112,18,-178),
            (158,-112,158,-178,62,-178,62,-112),
            (158,-2,158,-68,62,-68,62,-2),
            (158,122,-138,122,-138,178,158,178),
        ),
    ),
    '留':(
        (
            (-201,196,-201,18,-196,14,-56,54,-28,17,-29,16,-9,1,-181,1,-181,-231,
             181,-231,181,1,12,1,79,91,97,179,176,179,162,61,99,61,99,19,
             198,19,223,219,222,221,82,221,64,224,63,221,-11,221,-11,179,55,179,
             41,109,-2,51,-15,68,-26,106,-40,102,-76,149,-109,124,-83,89,-159,68,
             -159,164,-14,206,-26,246),
            (139,-41,139,-93,21,-93,21,-41),
            (-21,-41,-21,-93,-139,-93,-139,-41),
            (-139,-189,-139,-135,-21,-135,-21,-189),
            (21,-189,21,-135,139,-135,139,-189),
        ),
    ),
    '念':(
        (
            (250,70,113,138,0,251,-113,138,-250,70,-230,30,-87,102,0,189,87,102,
             230,30),
        ),
        (
            (-162,18,94,18,29,-63,63,-91,173,46,165,62,34,62,51,80,-20,151,
             -51,120,6,62,-162,62),
        ),
        (
            (-16,-29,-51,-56,36,-171,71,-144),
        ),
        (
            (170,-30,130,-50,200,-190,240,-170),
        ),
        (
            (-131,-68,-172,-51,-239,-212,-198,-229),
        ),
        (
            (116,-232,148,-136,106,-122,84,-188,-33,-188,-58,-169,-58,-58,-102,-58,-102,-191,
             -47,-232),
        ),
    ),
    '1':(
        (
            (187,-247,187,-193,27,-193,27,251,6,261,-158,123,-123,82,-27,162,-27,-193,
             -167,-193,-167,-247),
        ),
    ),
    '9':(
        (
            (52,249,-92,249,-189,152,-189,-14,-90,-89,50,-89,91,-57,91,-91,25,-191,
             -91,-191,-168,-140,-200,-188,-109,-249,55,-249,149,-109,149,-14,160,-6,149,10,
             149,152),
            (-70,-31,-131,14,-131,128,-68,191,28,191,91,128,91,14,30,-31),
        ),
    ),
    'N':(
        (
            (209,-254,209,249,151,249,151,-140,-179,264,-209,254,-209,-249,-151,-249,-151,140,
             179,-264),
        ),
    ),
    'O':(
        (
            (-209,132,-209,-132,-92,-249,92,-249,209,-132,209,132,92,249,-92,249),
            (68,191,151,108,151,-108,68,-191,-68,-191,-151,-108,-151,108,-68,191),
        ),
    ),
    'S':(
        (
            (-90,249,-209,154,-209,44,-88,-29,72,-29,151,-76,151,-126,70,-191,-88,-191,
             -180,-100,-220,-140,-112,-249,90,-249,209,-154,209,-44,88,29,-72,29,-151,76,
             -151,126,-70,191,88,191,180,100,220,140,112,249),
        ),
    ),
    'M':(
        (
            (-229,-249,-171,-249,-171,93,-12,-241,12,-241,171,93,171,-249,229,-249,229,256,
             190,265,0,-133,-190,265,-229,256),
        ),
    ),
    'K':(
        (
            (-209,-249,-151,-249,-151,-93,-31,7,175,-260,220,-225,13,44,220,216,184,260,
             -151,-19,-151,249,-209,249,-209,-67,-220,-76,-209,-90),
        ),
    ),
    'I':(
        (
            (-29,-249,29,-249,29,249,-29,249),
        ),
    ),
    'G':(
        (
            (-92,249,-209,132,-209,-132,-92,-249,112,-249,209,-152,209,9,11,9,11,-49,
             151,-49,151,-128,88,-191,-68,-191,-151,-108,-151,108,-68,191,86,191,176,80,
             220,116,114,249),
        ),
    ),
    'F':(
        (
            (202,242,-222,242,-222,198,-162,198,-162,-198,-222,-198,-222,-242,-38,-242,-38,-198,
             -118,-198,-118,-2,142,-2,142,42,-118,42,-118,198,158,198,158,138,202,138),
        ),
    ),
    'E':(
        (
            (209,249,-189,249,-189,-249,209,-249,209,-191,-131,-191,-131,-9,129,-9,129,49,
             -131,49,-131,191,209,191),
        ),
    ),
    'i':(
        (
            (24,176,24,244,-24,244,-24,176),
        ),
        (
            (-84,-244,104,-244,104,-196,24,-196,24,104,-104,104,-104,56,-24,56,-24,-196,
             -84,-196),
        ),
    ),
    'r':(
        (
            (155,104,33,104,-56,44,-56,104,-204,104,-204,56,-104,56,-104,13,-113,7,
             -104,-7,-104,-196,-204,-196,-204,-244,44,-244,44,-196,-56,-196,-56,-13,47,56,
             125,56,149,8,192,29),
        ),
    ),
    'e':(
        (
            (-184,-151,-68,-244,88,-244,193,-165,165,-127,72,-196,-52,-196,-136,-129,-136,-64,
             185,-64,189,-59,160,56,66,104,-68,104,-184,11),
            (-136,-11,-52,56,54,56,120,24,130,-16,-136,-16),
        ),
    ),
    'h':(
        (
            (184,-244,184,10,90,104,-47,104,-136,44,-136,244,-184,244,-184,13,-193,7,
             -184,-7,-184,-244,-136,-244,-136,-13,-33,56,70,56,136,-10,136,-244),
        ),
    ),
    'y':(
        (
            (-96,-365,-22,-317,27,-231,32,-228,31,-225,212,89,171,112,3,-179,-172,112,
             -212,88,-24,-226,-58,-283,-104,-315,-197,-291,-209,-337),
        ),
    ),
    'd':(
        (
            (-68,-244,47,-244,116,-202,116,-244,164,-244,164,-173,172,-168,164,-153,164,13,
             172,28,164,33,164,244,116,244,116,62,47,104,-68,104,-184,11,-184,-151),
            (33,-196,-52,-196,-136,-129,-136,-11,-52,56,33,56,116,7,116,-147),
        ),
    ),
    'a':(
        (
            (164,32,68,104,-88,104,-193,25,-165,-13,-72,56,52,56,116,8,116,-16,
             -46,-16,-184,-85,-184,-195,-86,-244,47,-244,116,-202,116,-244,164,-244,164,-173,
             172,-168,164,-153),
            (116,-64,116,-147,33,-196,-74,-196,-136,-165,-136,-115,-34,-64),
        ),
    ),
    'n':(
        (
            (-184,-244,-136,-244,-136,-13,-33,56,52,56,136,-11,136,-244,184,-244,184,11,
             68,104,-47,104,-136,44,-136,104,-184,104,-184,13,-193,7,-184,-7),
        ),
    ),
    't':(
        (
            (-64,224,-64,104,-184,104,-184,56,-64,56,-64,-172,35,-246,149,-217,137,-171,
             45,-194,-16,-148,-16,56,144,56,144,104,-16,104,-16,224),
        ),
    ),
    'b':(
        (
            (68,-244,184,-151,184,11,68,104,-46,104,-136,58,-136,244,-184,244,-184,35,
             -192,31,-184,14,-184,-154,-192,-171,-184,-175,-184,-244,-136,-244,-136,-198,-46,-244),
            (-136,5,-34,56,52,56,136,-11,136,-129,52,-196,-34,-196,-136,-145),
        ),
    ),
    'o':(
        (
            (-184,11,-184,-151,-68,-244,68,-244,184,-151,184,11,68,104,-68,104),
            (52,56,136,-11,136,-129,52,-196,-52,-196,-136,-129,-136,-11,-52,56),
        ),
    ),
    'x':(
        (
            (193,-219,35,-70,193,79,161,113,0,-38,-161,113,-193,79,-35,-70,-193,-219,
             -161,-253,0,-102,161,-253),
        ),
    ),
    'g':(
        (
            (-68,104,-184,11,-184,-111,-68,-204,67,-204,136,-162,136,-250,70,-316,-74,-316,
             -171,-268,-192,-311,-86,-364,90,-364,184,-270,184,-133,192,-128,184,-113,184,13,
             192,28,184,33,184,104,136,104,136,62,67,104),
            (-136,-89,-136,-11,-52,56,53,56,136,7,136,-107,53,-156,-52,-156),
        ),
    ),
    'u':(
        (
            (184,-244,184,-173,192,-168,184,-153,184,104,136,104,136,-147,53,-196,-52,-196,
             -136,-129,-136,104,-184,104,-184,-151,-68,-244,67,-244,136,-202,136,-244),
        ),
    ),
    's':(
        (
            (-88,104,-188,29,-158,-61,89,-102,127,-140,70,-196,-72,-196,-165,-127,-193,-165,
             -88,-244,90,-244,193,-140,111,-58,-122,-19,-132,11,-72,56,72,56,165,-13,
             193,25,88,104),
        ),
    ),
    'B':(
        (
            (70,249,-189,249,-189,-249,90,-249,189,-174,189,-46,124,3,169,48,169,174),
            (111,72,68,29,-131,29,-131,191,50,191,111,146),
            (131,-74,131,-146,70,-191,-131,-191,-131,-29,68,-29,80,-40,83,-38),
        ),
    ),
}
