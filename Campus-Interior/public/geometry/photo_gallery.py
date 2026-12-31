# SPDX-License-Identifier: GPL-3.0-or-later
"""Zhongyun and Xiwen classroom galleries. No photo planes, stock textures or guessed classroom numbers."""
import math
from mathutils import Vector,Matrix
from kit import d,Shape,activate,scene,bpy
from survey_parts import Study,require,cuboid as span
from zhongyun_stair import LEVELS
from upper_walk import BAYS,LOUVRES
from gallery_finish import palette
import gallery_parts as detail
import gallery_fit,gallery_cycads

KEY='J6·'
SCOPE='按所给竖幅实景及两栋教学楼走廊同式的说明。保留各自开间、标高和入口。经照片比例换算，非现场测绘。'
AXIS=(81.966,114.914)
Y=(82.766,115.767)
XIWEN=(1.09752,5.38773,9.70675,14.02577)
CEILING=((2.895,3.052,3.059,2.782),(3.071,3.103,3.103,3.103))
NORTH_X=tuple(-27.819+(32.245+27.819)*i/6 for i in range(7))
NORTH_BAYS=tuple(-22.74085+9.97886*i for i in range(6))
NUM='一二三四'
RECESS=.009
def tag(north,i):return ('希文' if north else '仲云')+NUM[i]+'层'
def level(north,i):return (XIWEN if north else LEVELS)[i]+RECESS

class Gallery:
    def __init__(self,st,m,north,i):
        self.st,self.m,self.north,self.i=st,m,north,i
        self.label=tag(north,i)
        self.z=z=level(north,i)
        self.axis,self.y=AXIS[north],Y[north]
        self.top=z+CEILING[north][i]
        self.a,self.b=(-27.257,25.421) if north else (-23.511,26.517)
        self.ry=(114.098 if not i else 113.932) if north else (81.099 if i==0 else 81.068)
        self.piers=[]
        self.stats={'label':self.label,'floor_m':round(z,5),'head_m':CEILING[north][i]}
    def add(self,part,shape,note=''):
        obj=self.st.add(self.label, self.label+'·'+part,shape,note=note)
        obj['HZ2_楼层']=self.i+1
        return obj
    def facade(self):
        z,top,m,y=self.z,self.top,self.m,self.y
        wall,glass,doors,brackets=Shape(),Shape(),Shape(),Shape()
        sample=not self.north and self.i==1
        # The second-floor furnished room and four adjoining pairs of sashes survive exactly.
        # Balconies on the north building keep the wider five-light module.
        single=not self.north and self.i!=0
        a=self.a
        count=0; signs=0; windows=0
        for j,x in enumerate(NORTH_BAYS if self.north else BAYS):
            if self.north:
                items=[('w',x-1.314,4.443,5),('d',x+2.483,1.973,2)]
            elif self.i==0:
                if j==4:break # End bays have their own doors and set of measured sills.
                items=[('w',x-1.312,4.448,5),('d',x+2.486,1.972,2)]
            else:
                items=[('d',x-4.08943,1.042,1),('w',x-1.97882,2.9354,4),
                       ('w',x+1.97882,2.9354,4),('d',x+4.08943,1.042,1)]
            for k,(kind,u,w,n) in enumerate(items):
                l,r=u-w/2,u+w/2
                if l>=self.b-.12:continue
                if r>self.b:
                    require(self.north and kind=='w' and j==5,'Unexpected end window')
                    r=self.b-.156; w=r-l; u=(l+r)/2; n=2
                if l<self.a-.01:continue
                detail.reveal(wall,m,a,l,y,z,top+.062)
                h=min(2.905 if self.i else 2.746,top-z-.102)
                if not sample:
                    span(wall,l,y+.006,z+h+.018,r,y+.253,top+.062,m['lime'])
                    span(wall,l,y+.238,z+.004,r,y+.26,z+h+.033,m['shadow'])
                if kind=='w':
                    if sample:
                        detail.sill(glass,m,l,r,y,z,.850)
                        # White plaster returns at the fixed frames. Do not cover the sliding tracks.
                        for side in (-1,1):
                            glass.box(u+side*(w/2-.008),y+.101,z+1.874,.018,.186,2.043,m['lime'])
                        span(glass,l,y+.006,z+2.914,r,y+.137,top+.068,m['lime'])
                        span(glass,l,y+.006,z+1.321,r,y+.104,z+1.379,m['al'])
                        span(glass,l,y+.018,z+.847,r,y+.113,z+.897,m['al'])
                    else:
                        detail.casement(glass,m,l,r,y,z,h,n,variant=j+k,base=.853 if self.i else .805)
                    windows+=1
                else:
                    if sample:
                        detail.casing(doors,m,l,r,y,z,2.869)
                        span(wall,l,y+.006,z+2.891,r,y+.117,top+.062,m['lime'])
                    else:detail.classroom_door(doors,m,l,r,y,z,h,n>1)
                    count+=1
                    if not single or k==0:
                        # Fit to the pier at the first jamb. The plate is short enough to clear AC cases.
                        at=l-.113 if single else r+.166
                        if self.a+.09<at<self.b-.09:
                            detail.blade(brackets,m,at,y,z);signs+=1
                a=r
        end=self.b if self.north or self.i else 16.467
        detail.reveal(wall,m,a,end,y,z,top+.06)
        if not self.north and not self.i:
            # The last two recesses have different measured jambs, glazing and door depths.
            # Wrap the old sills and continue the lining to the porch, keeping the glazing.
            for l,r in ((16.4674,16.834),(17.914,18.295),(21.02,21.968),(24.693,25.074),(26.154,26.5211)):
                detail.reveal(wall,m,l,r,82.806,z,top+.054)
            for l,r in ((18.295,21.02),(21.968,24.693)):
                detail.sill(glass,m,l,r,82.79,z,.87)
                for h in (2.008,2.446,3.795):
                    glass.box((l+r)/2,82.808,h,r-l,.072,.06,m['al'])
                for j in range(5):
                    glass.box(l+(r-l)*j/4,82.815,2.9,.051,.068,1.838,m['al'])
            for l,r in ((16.834,17.914),(25.074,26.154)):
                detail.casing(doors,m,l,r,82.806,z,2.731,.169)
            span(wall,16.462,82.812,z-.016,26.52,82.864,z-.001,m['black'])
            windows+=2; count+=2
        self.add('粉墙与错缝砖裙',wall)
        self.add('排砖窗台和白窗',glass)
        self.add('门套与上亮',doors)
        self.add('班牌和插页框',brackets,'投影绿牌的白边、花印和插页框。文字与开间对应未定，不编排班号。')
        self.stats.update(windows=windows,doors=count,blades=signs)
    def piers_and_rails(self):
        m,z,top,i=self.m,self.z,self.top,self.i
        piers,rails,returning,service=Shape(),Shape(),Shape(),Shape()
        infill=Shape()
        panels=leaves=0
        def post(a,b,front,back,outer=False):
            if b<self.a-.1 or a>self.b+.1:return
            if outer:
                # Old street masonry is outside these reveals.
                # The granite foot under the existing 2F frame projects to z + 124.5 mm.
                # Keep the original block for the classroom reference, wrap to 127 mm here.
                lip=.021 if i==1 else 0.
                detail.bricks(piers,m,b,back,a,back,z,seed=int(b*54),mitre=(True,True),raise_toe=lip)
                span(piers,a,back-.036,z+detail.WAIST,b,back-.002,top+.078,m['lime'])
                for x,side in [(a,-1),(b,1)]:
                    if side==-1:detail.bricks(piers,m,x,back,x,front,z,seed=int(a*9),mitre=(True,False),raise_toe=lip)
                    else:detail.bricks(piers,m,x,front,x,back,z,seed=int(b*7),mitre=(False,True),raise_toe=lip)
                    span(piers,x-.007,front,z+detail.WAIST,x+.007,back-.003,top+.074,m['lime'])
            else:
                detail.pier(piers,m,a,b,front,back,z,top+.077)
            self.piers.append((a,b,back))
        def rail(a,b,**kw):
            nonlocal panels,leaves
            if b-a<.18:return
            leaves+=detail.fencing(rails,m,a,b,self.ry,z,**kw)
            panels+=1
        if self.north:
            for j,x in enumerate(NORTH_X[:6]):
                w=.587 if j==0 else .626
                post(x-w,x+w,113.765,114.308,False)
                if j in (1,4):detail.pipe(service,m,x+w-.108,114.376,z,top)
                # The open end of the last span stops at the stair wall.
                a=x+w-.003;b=NORTH_X[j+1]-.623 if j<5 else self.b
                if i==0 and j==0:
                    rail(a,-24.522);rail(-21.418,b)
                elif i==0 and j==4:
                    rail(a,15.842);rail(18.631,b)
                elif j<5:
                    mid=.5*(a+b)
                    post(mid-.213,mid+.213,113.765,114.238)
                    rail(a,mid-.212);rail(mid+.212,b)
                else:rail(a,b)
            if i==0:
                for a,b in [(-24.53,-21.407),(15.835,18.635)]:
                    span(returning,a,113.842,z-.055,b,114.187,z-.014,m['black'])
                span(returning,self.a,114.081,1.064,self.b,self.y+.1,z-.010,m['lime'])
            # A closed return in front of the existing tower, no invented upper flight.
            span(returning,25.388,113.768,z,25.477,self.y+.28,top+.069,m['lime'])
            detail.bricks(returning,m,25.377,self.y,25.377,113.86,z,seed=i+15)
            span(returning,-27.292,113.773,z,-27.252,self.y+.28,top+.063,m['lime'])
            detail.bricks(returning,m,-27.242,113.85,-27.242,self.y,z,seed=i)
        else:
            for j in range(6):
                u=BAYS[0]+(j-.5)*10.0537
                # Clear the existing brick reveal and the projecting 2F granite toe.
                w=1.178
                post(u-w,u+w,80.946,81.493,True)
                if i>1:
                    span(infill,u-w+.009,80.731,z,u+w-.009,81.462,top+.057,m['brick3'])
                if j==4:detail.pipe(service,m,u-.94,81.556,z,top)
            for j,x in enumerate(BAYS):
                a,b=x-3.851,x+3.851
                if i==0:
                    if j==0:rail(a,x-.962);rail(x+.962,b)
                    elif j!=4:rail(a,b)
                    continue
                if i==3:
                    post(x-.403,x+.403,80.639,81.365)
                    for u,v in ((a,x-.401),(x+.401,b)):
                        span(returning,u,80.643,z-.010,v,81.345,z+.37,m['brick3'])
                        span(returning,u,80.638,z+.361,v,81.364,z+.423,m['sill'])
                        rail(u,v,wall=.427,top=1.133)
                    continue
                post(x-.302,x+.302,80.929,81.332)
                for u,v in ((a,x-.296),(x+.296,b)):
                    rail(u,v,split=9,baskets=True,top=1.135 if i==2 else 1.153)
                # Preserve the trough position in the master. Rooms have no original third-floor planter.
                if i==2:
                    span(infill,a,80.62,z-.091,b,81.002,z+.041,m['al'])
                    span(infill,a+.032,80.644,z+.037,b-.032,80.984,z+.071,m['shadow'])
        self.add('白柱和砖包脚',piers)
        self.add('三瓣铁花与扶手',rails,'哑光深棕扶手、三瓣叶饰、窄竖杆与黑石底槛。按各开间净宽分格。')
        if returning.verts:self.add('端墙与外沿',returning)
        if infill.verts:
            self.st.add('室内补壳',self.label+'·外墙补壳',infill,local=True)
        self.stats.update(rail_sections=panels,trefoils=leaves)
        # Conduit and bracket shown in the photo. No route or device internals inferred.
        if i==1:
            detail.service(service,m,-8.724 if not self.north else -11.592,self.y+.005,top)
            detail.service(service,m,1.378 if not self.north else 8.368,self.y+.005,top,False)
        if i==1 and self.north:
            detail.softbox(service,24.728,self.axis+.034,z+.003,1.177,.866,.006,.028,m['mat'])
        if i==1 and not self.north:
            detail.softbox(service,25.381,self.axis+.081,z+.003,1.386,.833,.006,.032,m['mat'])
        if service.verts:self.add('管箍与小件',service,'局部白管、线槽、支架和端部红地垫。型号、所属楼层与安装开间均为试放。')
    def floor(self):
        g=Shape()
        start=self.ry+.007 if self.north else 81.105
        if not self.north and self.i==3:start=81.287
        self.stats['tile_pairs']=detail.deck(g,self.m,self.a,self.b,start,self.y+.056,self.axis,
                                      self.z,-11.09 if not self.north else -15.495,.600)
        self.add('双列水磨石和嵌边',g)
    def overhead(self):
        g,m,z=Shape(),self.m,self.top
        a=self.a;b=self.b if self.north or self.i<2 else 25.64
        y0=self.ry+.018;y1=self.y+.014
        phase=-12.315 if self.north else 1.306
        self.stats['battens']=detail.soffit(g,m,a,b,y0,y1,z,self.piers)
        self.add('横木格栅',g,'横向木条正面约占四成，按照片近端的明暗周期估算。遇柱裁短，顶内做暗底。')
        g=Shape()
        self.stats['fixtures']=detail.lights(g,m,a,b,y0,y1,z,phase,self.piers)
        self.add('灯管灯脚与托片',g)
        g=Shape()
        top=(5.023,9.342,13.661,18.42)[self.i] if self.north else (4.176,8.303,12.149,15.4455)[self.i]
        # Return the soffit to the outside plaster lintel and the door wall.
        outer=113.702 if self.north else 80.852
        span(g,a,outer,z-.052,b,y0+.006,top,m['lime'])
        span(g,a,y0-.006,z-.048,b,y0+.018,z+.063,m['sill'])
        span(g,a,y1-.011,z+.001,b,y1+.258,top,m['lime'])
        span(g,a,y0+.002,z+.075,b,y1+.003,z+.094,m['shadow'])
        if b<self.b-.05:
            span(g,b-.01,y0+.009,z,self.b,y1,z+.123,m['lime'])
        self.add('廊檐和吊顶收口',g)
    def install(self):
        self.floor();self.piers_and_rails();self.facade();self.overhead()
        self.stats['piers']=[list(p) for p in self.piers]
        return self.stats


def room_shell(st,m):
    """In the component scenes copy the profile of the missing campus slab, steps and grilles."""
    g=Shape()
    for i,base in enumerate(XIWEN):
        h=base if i else 1.069
        span(g,-28.045,113.773,h-.365,25.454,116.185,h,m['lime'])
        span(g,-27.744,116.039,base,25.48,116.22,base+CEILING[1][i]+.116,m['brick3'])
    for a,b in [(-24.529,-21.407),(15.835,18.635)]:
        for y,v,h in [(112.04,112.342,.287),(112.342,112.644,.451),(112.644,112.945,.615),
                      (112.945,113.247,.778),(113.247,113.549,.942),(113.524,113.896,1.069)]:
            span(g,a,y,.077,b,v,h,m['black'])
    # Both campus detail scenes already carry the live stair and the outdoor shell.
    if not st.full:
        st.add('室内补壳','希文·石阶与楼板',g,local=True)
    g=Shape()
    z=LEVELS[2]
    for x in LOUVRES:
        g.box(x,82.411,z+.454,1.009,.616,.899,m['al'])
        for j in range(14):
            g.box(x,82.086,z+.074+j*.06,1.083,.068,.029,m['steel'])
        g.box(x,82.389,z+.903,1.112,.675,.046,m['sill'])
    st.add('室内补壳','仲云三层·格栅箱',g,local=True)

def along(n,i,x,offset=.0):
    y=AXIS[n]+offset
    z=level(n,i)+1.478
    return (x,y,z),(x+10,y-.229,z-.532),25.4

VIEWS=[
    ('仲云二层·朝东',*along(False,1,-13.426,.001)),
    ('希文二层·朝东',*along(True,1,-17.835,.001)),
    ('仲云一层·廊口',*along(False,0,-13.46)),
    ('希文一层·两阶之间',*along(True,0,-17.835,.008)),
    ('仲云三层·挂伞',*along(False,2,-12.98,-.14)),
    ('希文三层·朝东',*along(True,2,-8.852)),
    ('仲云四层·窗槛',*along(False,3,-12.98)),
    ('希文四层·朝东',*along(True,3,1.79)),
    ('希文·三瓣花栏',(-10.616,115.445,6.767),(-7.599,113.81,6.275),29.25),
    ('仲云·双轨窗',(-3.796,81.93,6.036),(-.391,82.593,5.975),20.6),
]

def lights(st):
    # A broad diffuse source per gallery represents light returned by the courtyard.
    # Keep these lights on their own switch. No additional sun and no global exposure edit.
    col=st.group('庭院漫反射')
    for n in (0,1):
        for i in range(4):
            name=KEY+tag(n,i)+'·庭院返光'
            data=d.lights.new(name,'AREA')
            data.shape='RECTANGLE';data.size=52 if n else 49
            data.size_y=2.12
            data.energy=data.size*(3.5 if n else 2.55)
            data.color=(1.,.985,.955)
            ob=d.objects.new(name,data)
            col.objects.link(ob)
            ob.location=((-.93 if n else 1.424),AXIS[n]-1.745,level(n,i)+1.26)
            ob.rotation_euler=Vector((0,1,.178)).to_track_quat('-Z','Y').to_euler()
            ob.visible_glossy=False
            ob['HZ2_依据']='表现阴天的庭院反射，可整组开关。'
    return [o.name for o in col.objects]

def views(st):
    for i,(name,pt,look,lens) in enumerate(VIEWS):
        eye=st.view(name,None,pt,look,lens,master_frame=801+10*i)
        for sc,k in [(scene('24'),401+i*10),(scene('25'),41+i*10)]:
            require(all(m.frame!=k for m in sc.timeline_markers),('Gallery camera occupied',sc.name,k))
            sc.timeline_markers.new(name,frame=k).camera=eye
            sc.frame_end=max(k,sc.frame_end)

def apply(full,planes):
    previous=bpy.context.scene
    donors=gallery_fit.prepare(full)
    m=palette()
    st=Study(None,KEY,Matrix.Identity(4),full,SCOPE)
    rows=[Gallery(st,m,n,i).install() for n in (False,True) for i in range(4)]
    room_shell(st,m)
    views(st)
    bounce=lights(st)
    for c in st.groups.values():
        for k in ('24','25'):scene(k).collection.children.link(c)
    s=activate('25')
    s.name='25  仲云楼与希文楼 · 教学楼走廊'
    s.frame_set(41)
    s.camera=d.objects[st.views[0]]
    s.render.resolution_x=1440
    s.render.resolution_y=2560
    s.view_settings.exposure=1.07
    for key in ('24','25')+(('31',) if full else ()):
        scene(key)['HZ2_教学楼走廊']=SCOPE+' 走廊机位从第 '+str({'24':401,'25':41,'31':801}[key])+' 帧起，每十帧一处。'
    pots=gallery_cycads.install(full)
    cuts=gallery_fit.section(planes)
    bpy.context.window.scene=previous
    bpy.context.view_layer.update()
    return dict(source=SCOPE,rows=rows,donors=donors,cuts=cuts,bounce=bounce,pots=pots,**st.record())


def north_passage(sc):
    """Sweep 13 head-and-foot tracks through all four corridors and both stair throats."""
    from zhongyun_stair import body_tree
    ray=body_tree(sc,(-27.45,111.929,.01),(25.63,116.1,17.68))
    checks=[]
    a,b=-27.055,25.191
    count=math.ceil((b-a)/.082)
    for i in range(4):
        z=level(True,i)
        tight=10.
        for off in range(-6,7):
            y=AXIS[1]+.045*off
            for j in range(count+1):
                x=a+(b-a)*j/count
                p,o,_=ray((x,y,z+.047),(0,0,-1),.103)
                require(p is not None and -.005<p.z-z<.009 and o.startswith(KEY+tag(1,i)),
                        ('Unfinished floor',sc.name,x,y,z,p,o))
                _,o,h=ray(p+Vector((0,0,.027)),(0,0,1),4.8)
                require(h and h+.027>2.1,('Low Xiwen ceiling',sc.name,i,x,y,o,h))
                tight=min(tight,h+.027)
            for dh in (.024,.11,.28,.51,.79,.97,1.22,1.47,1.63,1.84,2.10):
                hit,o,_=ray((a,y,z+dh),(1,0,0),b-a)
                require(hit is None,('Xiwen obstruction',i,o,y,hit))
        for sg,distance in ((-1,27.252),(1,25.388)):
            p,o,_=ray((0.,AXIS[1],z+1.53),(sg,0,0),29.)
            require(p and abs(p.x*sg-distance)<.006 and o.endswith('端墙与外沿'),('Return',i,p,o))
        checks.append(dict(level=i+1,headroom=round(tight,3),width_m=.54,length_m=round(b-a,3),
            tracks=13,foot_and_head=(count+1)*13,rays=11*13))
    for u,v in ((-24.529,-21.407),(15.835,18.635)):
        for j in range(13):
            x=u+.125+(v-u-.25)*j/12
            for y,h in ((112.195,.287),(112.493,.451),(112.79,.615),(113.10,.778),(113.395,.942),
                        (113.722,1.069),(114.0,level(1,0)-.014),(114.434,level(1,0))):
                p,o,_=ray((x,y,h+.077),(0,0,-1),.18)
                require(p and abs(p.z-h)<.008,('Xiwen steps',x,y,h,p,o))
            for dh in (.067,.51,1.05,1.44,1.87,2.12):
                hit,o,_=ray((x,113.61,level(1,0)+dh),(0,1,0),1.35)
                require(hit is None,('Xiwen stair mouth',x,dh,o,hit))
    return dict(galleries=checks,step_profiles=13*2,step_samples=13*2*8,entry_rays=13*2*6)

def check_piers(sc,rows):
    """Test finished surfaces at the wrap and each stone plinth in the live scene."""
    dg=bpy.context.evaluated_depsgraph_get()
    faces=0
    for j,row in enumerate(rows):
        north=j>=4
        z=level(north,j%4)
        name=KEY+row['label']+'·白柱和砖包脚'
        for a,b,y in row['piers']:
            for x,side in ((a,-1),(b,1)):
                if not (-27.24<x<25.37 if north else -23.50<x<26.47):continue
                for q in range(-2 if j==1 and b-a>2. else -1,15):
                    dz=(.123 if q==-2 else .054) if q<0 else detail.SKIRT+.073*(q+.5)
                    label='深色磨光压边' if q<0 else '陶红面砖'
                    for p,u in (((x+side*.045,y-.018,z+dz),(-side,0,0)),
                                ((x-side*.018,y+.045,z+dz),(0,-1,0))):
                        hit,point,normal,f,obj,world=sc.ray_cast(dg,Vector(p),Vector(u),distance=.055)
                        mat=obj.data.materials[obj.data.polygons[f].material_index].name if hit else ''
                        require(hit and obj.name==name and label in mat,
                                ('Pier return',sc.name[:2],name,obj.name if obj else 'none',mat,q,p))
                        faces+=1
    require(faces==4820,('Pier coverage',sc.name,faces))
    return faces

def verify(full,rec):
    from survey_parts import check_views
    from verify import fingerprint
    active=('24','25')+(('31',)if full else ())
    saved=bpy.context.scene
    shared=[]
    gallery=scene('25')
    for name in rec['objects']:
        ob=gallery.objects[name]
        local=KEY+'室内补壳' in [c.name for c in ob.users_collection]
        require(ob.type=='MESH' and not ob.hide_render and not ob.hide_viewport,name)
        require(scene('24').objects.get(name)==ob,'Classroom mismatch '+name)
        if full:require((name in scene('31').objects)!=local,'Campus membership '+name)
        if not local:shared.append(ob)
    for n in active:
        sc=activate(n)
        for name in rec['donors']['replaced']:
            require(name not in sc.objects,('Old finish',n,name))
        for name in rec['bounce']:
            require(sc.objects[name].type=='LIGHT' and sc.objects[name].data.type=='AREA',name)
        start={'24':401,'25':41,'31':801}[n]
        check_views(sc,KEY+'视角·',[start+10*i for i in range(len(VIEWS))])
        for i,(key,eye,look,focal) in enumerate(VIEWS):
            ob=next(m.camera for m in sc.timeline_markers if m.frame==start+i*10)
            require(ob.name==KEY+'视角·'+key and (ob.matrix_world.translation-Vector(eye)).length<.0002,
                    ('Camera position',n,i))
            require(abs(ob.data.lens-focal)<.0002 and ob.data.clip_start<.03,('Lens',n,i))
        for row in rec['rows']:
            prefix=KEY+row['label']+'·'
            for tag0 in ('白柱和砖包脚','三瓣铁花与扶手','双列水磨石和嵌边','横木格栅','灯管灯脚与托片',
                         '排砖窗台和白窗','粉墙与错缝砖裙','门套与上亮','班牌和插页框'):
                require(sc.objects[prefix+tag0].visible_get(),('Hidden gallery part',prefix,tag0,n))
            require(24+row['battens']*12==len(sc.objects[prefix+'横木格栅'].data.vertices),prefix+'格条数量')
            require(2*row['fixtures']==sum(1 for p in sc.objects[prefix+'灯管灯脚与托片'].data.polygons
                                            if len(p.vertices)==16),prefix+'灯管数量')
    require(len(rec['rows'])==8,'Two teaching blocks, four floors')
    require(all(not any(o.name in s.objects for o in shared)for s in
                [scene('37')]+([scene('01')]if full else [])),'Reference changed')
    wraps={k:check_piers(activate(k),rec['rows']) for k in active}
    walking={k:north_passage(activate(k)) for k in active}
    cuts=activate('32')
    for name in rec['cuts']['objects']:
        o=cuts.objects[name]
        coords=[o.matrix_world@v.co for v in o.data.vertices]
        require(coords and o['HZ2_母件'] in gallery.objects,name)
        for normal,c in rec['cuts']['planes']:
            vec=Vector(normal)
            require(max(p.dot(vec)-c for p in coords)<.0002,('Classroom clipping',name))
    activate('25')
    sig=fingerprint(shared)
    pots=gallery_cycads.check(full,rec['pots'])
    material_names={m.name for o in shared for m in o.data.materials}
    require(not any(n.type=='TEX_IMAGE' for name in material_names for n in
                (d.materials[name].node_tree.nodes if d.materials[name].node_tree else ())), 'Unexpected texture')
    bpy.context.window.scene=saved
    bpy.context.view_layer.update()
    return dict(shared_mesh_sha256=sig,shared_meshes=len(shared),registration=registration(),materials=len(material_names),
                cycads=pots,shared_faces=sum(len(o.data.polygons)for o in shared),views_per_scene=len(VIEWS),
                totals={key:sum(row[key] for row in rec['rows']) for key in
                ('battens','fixtures','trefoils','rail_sections','doors','windows','tile_pairs')},
                cut_meshes=len(rec['cuts']['objects']),pier_checks=wraps,xiwen=walking)


def registration():
    """Photo-space consistency of the central grout line. Not a ground survey."""
    measured=[3662,3283,3038,2866,2738,2642,2565]
    result={}
    for n,phase in enumerate((-11.09,-15.495)):
        eye=d.objects[KEY+'视角·'+VIEWS[n][0]]
        inv=eye.matrix_world.inverted()
        f=4096*eye.data.lens/eye.data.sensor_width
        def project(v):
            p=inv@Vector(v)
            return 1152-p.x*f/p.z,2048+p.y*f/p.z
        grid=[project((phase+detail.PITCH*i,AXIS[n],level(n,1))) for i in range(7)]
        rows=[round(y)for x,y in grid]
        errors=[abs(y-m) for y,m in zip(rows,measured)]
        require(max(errors)<12 and max(abs(x-1084) for x,y in grid)<12,('Tile alignment',grid))
        result[tag(n,1)]=dict(reference_rows_px=measured,projected_rows_px=rows,
                                 maximum_row_error_px=max(errors),seam_x_px=[round(x) for x,y in grid])
    return result
