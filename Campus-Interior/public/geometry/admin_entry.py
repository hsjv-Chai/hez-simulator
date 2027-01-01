# SPDX-License-Identifier: GPL-3.0-or-later
"""Local walk from the western administrative wing's entrance to study 58.

Distances across the stair door are X, distances along the hall are Y.
Z=0 is the second storey. Changing this scene must never displace or cut
the mounted source studies. There is no mapping to the campus here.
"""
from math import pi, sin, cos, tau, sqrt
from random import Random
import sys

from mathutils import Vector, Matrix
from kit import Shape, scene, activate, bpy
from survey_parts import (Study, place, colour, grain, require, cut_components,
                          transform, cuboid, check_views, tree, beam, ball, section)
import garden_furnishings as craft
import admin_hub as h
import admin_north as north
import admin_entry_hall as hall
import admin_entry_stair as flights

KEY='J6·入户·'
NAME='59  行政楼 · 门廊经一层和北梯至共享厅'
NOTE=('V13 门廊与一层斜墙、V15 走道、V16 北梯和 V17 二层共享厅。沿用 58 的坐标和上层陈设。'
      '外景按室内视线借景，未套入校园坐标。遮挡的楼梯、门后、灯光及纵向间距按可见构件估计。')
I=Matrix.Identity(4)
L=north.L
W=north.END_W
RISE=3.90
P=north.P@place(0.,0.,-h.flights.LEVEL)
BASE={1:P@place(0.,0.,-RISE),2:P}
OMIT={'56·共享厅入口走道','56·二层长廊','下探半跑和窗下平台','北窗远楼和红墙'}
CUT='56·'+h.FLOOR
SKY='56·'+h.BASE
BACKER='56·斜向墙砖与中间平台'
EXTERIOR='门外借景 · 可关闭'
CAPTION='外部只提供室内可见的明暗与视差。位置按视线估计，不作整校定位依据。'


def palette():
    p={**north.materials(h.KEY),**north.materials(north.KEY)}
    spec={
        '砂墙':((.691,.602,.497),.835),'石灰岩':((.526,.465,.396),.574),
        '淡花岗':((.462,.417,.372),.438),'水刷石':((.327,.282,.243),.615),
        '釉红':((.172,.033,.024),.249,.188),'赭漆':((.088,.016,.011),.314,.289),
        '磨银':((.665,.684,.683),.237,.779),'铁黑':((.044,.043,.048),.343,.427),
        '雾白':((.791,.782,.762),.381),'铜金':((.52,.318,.103),.266,.655),
        '布灰':((.457,.461,.49),.77),'壁白':((.842,.851,.879),.731),
        '石缝':((.226,.212,.201),.72),'暗屏':((.017,.019,.027),.119,.349),
        '镜片':((.778,.784,.783),.039,1.),'牌底':((.093,.076,.063),.317,.623),
        '竹绿':((.004,.112,.065),.394),'图青':((.006,.265,.131),.486),
        '胶片栗':((.346,.151,.052),.375,.112),'胶片墨':((.032,.026,.028),.365,.132),
        '墨蓝纸':((.137,.158,.21),.715),'风信纸':((.411,.481,.533),.736),
        '茄灰纸':((.376,.276,.231),.781),'砂黄纸':((.626,.516,.319),.686),
        '石白纸':((.733,.703,.608),.768),'苍绿纸':((.178,.266,.201),.726),
        '镜框棕':((.149,.047,.03),.271),'斜黄':((.754,.519,.019),.536),
        '藏青':((.039,.061,.109),.358),'浅光':((1.,.944,.799),.306,0.,1.,3.78),
        '青瓷':((.684,.738,.737),.123),'花瓷蓝':((.019,.053,.188),.177),
        '盆肚':((.254,.173,.118),.514),'植土':((.057,.033,.019),.952),
        '绿萝茎':((.057,.116,.018),.621),'脉绿':((.228,.331,.052),.626),
        '萝叶深':((.014,.073,.018),.477),'萝叶青':((.052,.171,.022),.423),
        '萝叶明':((.146,.298,.028),.457),'萝叶嫩':((.304,.423,.043),.484),
        '南天茎':((.105,.046,.018),.607),'朱萼':((.329,.013,.009),.553),
        '朱叶':((.456,.026,.01),.449),'橙黄':((.705,.159,.031),.515),
        '花粉':((.853,.127,.185),.567),'花心':((.711,.354,.057),.675),
        '花灰':((.564,.522,.417),.469),'红麻':((.263,.124,.076),.56),
        '林下草':((.107,.167,.071),.873,0.,1.,.204),
        '窗外石':((.414,.336,.246),.891),'步道蓝':((.043,.194,.311),.865)}
    for suffix,params in spec.items():
        p[suffix]=colour(KEY+suffix,*params)
    for key,density,depth,strength in (
            ('砂墙',83.,.00082,.17),('石灰岩',61.,.00066,.19),
            ('淡花岗',177.,.00053,.46),('水刷石',126.,.00091,.57),
            ('牌底',196.,.00017,.21),('石缝',46.,.00042,.091),
            ('盆肚',78.,.001,.47),('花灰',126.,.00063,.347),
            ('林下草',14.,.014,.68),('植土',93.,.003,.341),('窗外石',123.,.0014,.417)):
        grain(p[key],density,depth,strength)
    for key,scale in (('胶片栗',7.),('镜框棕',9.)):
        grain(p[key],scale,.00012,.131,(1.2,6.1,2.5))
    for key in ('釉红','镜框棕','青瓷','花瓷蓝','暗屏'):
        craft._finish(p[key],.371,.122)
    for key in ('萝叶青','萝叶嫩','萝叶明','萝叶深','朱叶','朱萼','橙黄'):
        mat=p[key]
        nodes=mat.node_tree.nodes
        out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
        bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        mix=nodes.new('ShaderNodeMixShader')
        tr=nodes.new('ShaderNodeBsdfTranslucent')
        tr.inputs[0].default_value=(*spec[key][0],1.)
        back=nodes.new('ShaderNodeNewGeometry')
        factor=nodes.new('ShaderNodeMapRange')
        factor.inputs['To Min'].default_value=.153
        factor.inputs['To Max'].default_value=.367
        link=mat.node_tree.links.new
        link(back.outputs['Backfacing'],factor.inputs[0])
        link(factor.outputs[0],mix.inputs[0])
        link(bs.outputs[0],mix.inputs[1])
        link(tr.outputs[0],mix.inputs[2])
        link(mix.outputs[0],out.inputs['Surface'])
    return p


def add(st,group,label,g,level=1,at=(0.,0.,0.),angle=0.,note=''):
    return st.add(group,label,transform(g,BASE[level]@place(*at,angle)),local=True,note=note)


def light(st,name,at,w,d,power,level=1,rgb=(.919,.954,1.),direction=(0.,0.,-1.)):
    key=KEY+name
    require(key not in bpy.data.objects and len(key.encode())<=63,key)
    q=bpy.data.lights.new(key,'AREA')
    q.shape='RECTANGLE'
    q.size,q.size_y=w,d
    q.color,q.energy=rgb,power
    q.specular_factor=.188
    ob=bpy.data.objects.new(key,q)
    st.group('局部预览光',local=True).objects.link(ob)
    ob.matrix_world=BASE[level]@Matrix.Translation(at)@Vector(direction).to_track_quat('-Z','Y').to_matrix().to_4x4()
    ob['HZ2_依据']='本景室内反射和照度的近似。'
    st.objects.append(key)


def adapt_floor(ob,old,p):
    """Only the transverse end band of the old isolated hall is removed."""
    ob.data=old.data.copy()
    me=ob.data
    me.name=ob.name
    basis=P.inverted()@old.matrix_world
    coords=[basis@v.co for v in me.vertices]
    edge=-L+8.24
    found=set()
    for f in me.polygons:
        q=[coords[i] for i in f.vertices]
        if all(edge-.156<t.y<edge+.001 and t.z>.00049 for t in q) and max(t.x for t in q)-min(t.x for t in q)>1.57:
            found.update(f.vertices)
    require(len(found)==8,'Broken hall edge')
    cut_components(ob,sorted(found),len(me.vertices))
    for i,m in enumerate(me.materials):
        if m.name==h.KEY+'黄石':
            me.materials[i]=p['黄石']
    ob['HZ2_接缝']='移去二层原短廊切口的横向压边，其余水磨石地坪仍沿用旧边界。'
    me.update()
    require(not me.validate(verbose=False),'Invalid vestibule edge')



def trim_upper(ob,old,label):
    """Only the downward extension of the backer and the two pieces of
    sky behind the cupboard windows need a different offset here. The
    earlier glazed openings and stairs keep their original coordinates."""
    me=ob.data=old.data.copy()
    me.name=ob.name
    w=old.matrix_world
    inv=w.inverted()
    touched=0
    for vertex in me.vertices:
        pos=w@vertex.co
        if label==SKY:
            if abs(pos.x-.77)>.0181:
                continue
            pos.x-=.344
        else:
            if abs(pos.z+2.105)>.0003 or not -.221<pos.y<-.091:
                continue
            pos.z=-1.152
        vertex.co=inv@pos
        touched+=1
    require(touched==(16 if label==SKY else 4),'Upper geometry '+label+' '+str(touched))
    me.update()
    require(not me.validate(verbose=False),label)
    ob['HZ2_接缝']=('内移原高窗天光片，保留原柜侧窗洞。' if label==SKY else
                     '首层候梯厅的上亮侵入二层楼梯向下延长的衬墙，在本景切开并补回梯侧。')


def soffit_return(st,p):
    g=Shape()
    f=h.flights
    cuboid(g,-5.397,f.NORTH,-2.105,f.BACK,f.NORTH+.128,-1.152,p['白灰'])
    st.add(VESTIBULE,'楼梯向下衬墙补段',g,local=True)



def sources(st,p):
    for old in scene('58').objects:
        if old.type not in {'MESH','LIGHT'}:
            continue
        require(old.name.startswith(north.KEY),old.name)
        label=old.name[len(north.KEY):]
        if label in OMIT:
            continue
        name=KEY+label
        require(len(name.encode())<=63 and name not in bpy.data.objects,name)
        ob=old.copy()
        ob.name=name
        tag=next((c.name[len(north.KEY):] for c in old.users_collection if c.name.startswith(north.KEY)),'构件')
        st.group(tag,local=True).objects.link(ob)
        ob['HZ2_原场景']='58'
        ob['HZ2_原物件']=old.name
        if label==CUT:
            adapt_floor(ob,old,p)
        elif label in (SKY,BACKER):
            trim_upper(ob,old,label)
        st.objects.append(name)



def turned(g,x,y,z,profile,material,count=36):
    rings=[[(x+r*cos(tau*j/count),y+r*sin(tau*j/count),z+high)
            for j in range(count)] for r,high in profile]
    craft._loft(g,rings,material)


def plant_palette(p):
    return dict(p,阴叶=p['萝叶深'],深叶=p['萝叶青'],背绿=p['萝叶明'],
                花土=p['植土'],叶脉=p['脉绿'])


def heart(g,p,base,azimuth,length,rise,width,twist,material,detail):
    """A folded blade, recessed petiole and two rounded basal lobes."""
    axis=Vector((cos(azimuth),sin(azimuth),0.))
    across=h.U.cross(axis)
    grid=[]
    for i in range(9):
        t=i/8
        w=(.027+.988*sin((.19+.81*t)*pi)**.84*(1.-.434*t))*width
        pt=base+axis*length*t+h.U*(rise*t+.751*length*t*(1.-t))
        side=across*cos(t*twist)+h.U*sin(t*twist)
        grid.append([pt+side*w*s-axis*length*(1.-t)**8*.14*abs(s)
                     -h.U*w*(.237*abs(s)+.103*s*s) for s in (-1.,-.55,0.,.55,1.)])
    craft._skin(g,grid,material,p['萝叶明'],.00065)
    for i in range(7):
        a,b=grid[i][2],grid[i+1][2]
        g.rod(a,b,.00137*(1.-i*.097),p['脉绿'],5,.00137*(1.-(i+1)*.097))
        if i%2==0 and detail:
            for s in (0,4):
                q=grid[i+1][s]
                g.rod(a,q,.00079,p['脉绿'],4,.00043)


def vine(g,p,x,y,z,height,seed):
    rng=Random(seed)
    h.disk(g,x,y,z+.017,.146,.034,p['花瓷蓝'],32)
    turned(g,x,y,z,[(.106,.028),(.121,.032),(.121,.05),(.118,.061),
                    (.145,.139),(.159,.222),(.163,.238),(.161,.256),
                    (.144,.256),(.135,.216)],p['青瓷'])
    h.disk(g,x,y,z+.221,.141,.014,p['植土'])
    for r,t,w in ((.126,.078,.009),(.144,.142,.005),(.156,.213,.009),(.163,.24,.005)):
        h.disk(g,x,y,z+t,r+.003,w,p['花瓷蓝'])
    for i in range(15):
        a=tau*i/15
        g.rod((x+.14*cos(a),y+.14*sin(a),z+.169),
              (x+.153*cos(a),y+.153*sin(a),z+.193),.009,p['花瓷蓝'],8,.012)
    g.rod((x,y,z+.214),(x,y,z+height-.177),.024,p['盆肚'],10,.012)
    count=43
    last=None
    for j in range(count):
        t=j/(count-1)
        az=j*2.392
        knot=Vector((x+.021*cos(az),y+.019*sin(az),
                     z+.254+t*(height-.364)))
        if last is not None:
            g.rod(last,knot,.0061,p['绿萝茎'],8,.0051)
        az+=rng.uniform(-.267,.267)
        up=.101*t-.033+rng.uniform(-.049,.017)
        base=knot+Vector((.079*cos(az),.079*sin(az),up))
        g.rod(knot,base,.0039,p['绿萝茎'],7,.0028)
        heart(g,p,base,az,rng.uniform(.104,.148),up-.104,
              rng.uniform(.063,.105),rng.uniform(-.715,.67),
              p[rng.choice(('萝叶青','萝叶深') if t<.56 else ('萝叶明','萝叶嫩','萝叶青'))],True)
        last=knot


def cylindrical(g,p,x,y,size,tall,seed):
    rng=Random(seed)
    r=.218 if tall else .182
    z=.004
    h.disk(g,x,y,.016,r*.93,.024,p['雾白'],32)
    turned(g,x,y,z,[(.84*r,.018),(.923*r,.039),(.96*r,.141),
                    (r,size-.043),(r,size-.008),(.987*r,size),
                    (.91*r,size),(.905*r,size-.087)],p['花灰'])
    h.disk(g,x,y,size-.062,r*.924,.048,p['植土'])
    leaf=plant_palette(p)
    if not tall:
        for j in range(64):
            u=j/64
            a=j*2.396+rng.uniform(-.138,.168)
            start=Vector((x+.121*u*cos(a),y+.121*u*sin(a),size-.044))
            end=start+Vector((.041*cos(a),.041*sin(a),.112))
            g.rod(start,end,.0029,p['绿萝茎'],5,.0021)
            craft._leaf(g,leaf,end,a,.031+.111*u,.326-.18*u+rng.uniform(-.033,.074),
                        .04,.032+rng.random()*.015,p[rng.choice(('萝叶青','萝叶深','萝叶明'))],
                        .23*cos(a),6,j%3==1)
        return
    for j in range(24):
        # Trailing greenery below the small red sprays.
        az=tau*(j+.22)/24
        start=Vector((x+.147*cos(az),y+.147*sin(az),size-.041))
        last=start
        for u in range(5):
            t=(u+1)/5
            direction=az+.101*cos(5*t+j)
            end=Vector((x+(.147+.104*t**.473)*cos(az),y+(.147+.104*t**.473)*sin(az),
                        size+.078*sin(4*t)-(.141 if j%2 else .252)*t*t))
            g.rod(last,end,.0031,p['绿萝茎'],5,.0023)
            heart(g,p,end,direction+(-1 if u%2 else 1)*.91,.074,
                  -.013-.03*t,.035,.419,p['萝叶深' if u%3 else '萝叶青'],False)
            last=end
    for j in range(26):
        a=j*2.394
        length=rng.uniform(.693,.906)
        reach=.106+.217*(j/25)**.7
        origin=Vector((x+.089*cos(a),y+.089*sin(a),size-.043))
        end=origin+Vector((reach*cos(a),reach*sin(a),length-.379*reach))
        g.rod(origin,end,.0055,p['南天茎'],6,.0018)
        for k in range(5):
            d=a+(-1 if k%2 else 1)*rng.uniform(.29,1.558)
            stem=origin.lerp(end,.246+.163*k)
            tip=stem+Vector((.086*cos(d),.086*sin(d),rng.uniform(.075,.136)))
            g.rod(stem,tip,.0024,p['南天茎'],5,.0016)
            for m in range(3):
                b=d+m*2.21
                foot=stem.lerp(tip,.259+.324*m)
                craft._leaf(g,leaf,foot,b,.041,.043,.016,.014,
                            p['朱萼' if m==0 else '朱叶'],.27,4)
                x1,y1,z1=foot
                ball(g,x1,y1,z1,.018,.014,.024,p['朱叶' if m%2 else '朱萼'],6,3)
            ball(g,*tip,.014,.014,.018,p['朱叶' if k%3 else '橙黄'],6,3)



# Portal frame. +Y points through the glass pair, +X towards the plaque
# wall. Its origin is on the inside edge of the black threshold.
V13_SCALE=1.622
MX=.991*V13_SCALE/sqrt(2)
MY=-L-2.818*V13_SCALE/sqrt(2)
MOUTH=place(MX,MY,0.,pi/4)
VESTIBULE='首层内厅与电梯'
PORCH='入户石廊'
PAVING='一楼内厅水磨石'
GLASS='木框门及两支长拉手'
LEFT=-2.235
LIFT_X=-2.484
LIFT_A,LIFT_B=3.372,4.884
A=(-MX-MY-L)/sqrt(2)
B=(MX-MY-L)/sqrt(2)
C=A+W/sqrt(2)
D=B-W/sqrt(2)
FIRE=(A-.348/sqrt(2),B-.348/sqrt(2))
CORNER=(-1.391,sum(FIRE)+1.391)
JAMB=1.951
INNER_H=3.191
ENTRY_LEVEL=.579
PORTAL_Y=-2.666
EDGE_Y=-1.187
PORTAL_L=-2.202
PORTAL_R=2.075


def at_door(st,group,label,g,note=''):
    return add(st,group,label,g,1,(MX,MY,0.),pi/4,note)


def ceiling_light(st,name,x,y,z,w,d,power,rgb=(.966,.953,.926)):
    light(st,name,tuple(MOUTH@Vector((x,y,z))),w,d,power,1,rgb)


def directory(g,p):
    q=Shape()
    craft._slab(q,0.,.014,2.026,.71,.019,.895,.018,p['深绿'])
    for sign in (-1,1):
        for j in range(13):
            q.box(sign*.152-.008,.026,1.684+j*.052,.222,.008,.047,p['翠绿'])
        for t in (-1,1):
            q.rod((sign*.328,.023,2.026+t*.413),(sign*.328,.035,2.026+t*.413),.011,p['磨银'])
    q.box(.224,.033,2.386,.012,.006,.072,p['雾白'])
    q.box(.173,.033,2.386,.011,.006,.072,p['雾白'])
    for dz in (.032,.002):
        q.box(.159,.033,2.386+dz,.028,.006,.008,p['雾白'])
    h.append(g,transform(q,place(C,.944,0.,pi/2)))


def mirror(p):
    """The freestanding polished timber base has a two-lobed cutout.
    There is no lettering or applied photographic reflection."""
    g=Shape()
    w=1.741
    frame=.102
    lo,hi=.465,1.823
    g.box(0.,.066,(lo+hi)/2,w-.004,.088,hi-lo,p['镜框棕'])
    g.box(0.,.121,(lo+hi)/2,w-.173,.029,hi-lo-.167,p['镜片'])
    for sgn in (-1,1):
        u=sgn*(w-frame)/2
        v=hi-frame/2 if sgn>0 else lo+frame/2
        g.box(u,.121,(hi+lo)/2,frame,.052,hi-lo,p['红木'])
        g.box(u-.039*sgn,.148,(hi+lo)/2,.009,.011,hi-lo-.129,p['镜框棕'])
        g.box(0.,.121,v,w-2*frame,.052,frame,p['红木'])
        g.box(0.,.148,v-.039*sgn,w-2*frame,.011,.009,p['镜框棕'])
    for i in range(3):
        d=.411-i*.087
        z=.238+.115*i
        g.box(0.,.018+d*.5,z,.943*w-.047*i,d,.116,p['红木'])
        g.box(0.,.023+d,z+.047,.943*w-.044*i,.027,.022,p['镜框棕'])
        g.rod((-w*.468+i*.023,d+.031,z+.052),(w*.468-i*.023,d+.031,z+.052),.011,p['红木'],12)
    for x in (-.726,.726):
        g.box(x,.223,.093,.143,.396,.177,p['红木'])
    for s in (-1,1):
        X=sorted(.687*s*i/28 for i in range(29))
        last=None
        for x in X:
            t=abs(x)/.687
            z=.108-.042*sin(t*tau)-.021*sin(pi*t)+.035*(1.-t)**19
            if last:
                a,b=last
                outline=[(a,b),(x,z),(x,.197),(a,.197)]
                g.shell([(u,.419,v) for u,v in outline],[(u,.352,v) for u,v in outline],p['红木'])
            last=(x,z)
    g.box(0.,.024,.431,1.618,.052,.291,p['镜框棕'])
    return transform(g,place(LEFT,1.923,.004,-pi/2))


def fire_wall(st,p):
    g=Shape()
    dist=1.174
    q=Shape()
    north.extinguisher(q,p,.0,0.,1.347)
    h.append(g,transform(q,place(-dist,-.049,0.,pi/2)))
    for t in (-1.688,-1.314):
        h.append(g,transform(north.safety_box(p),place(t,-.267,.006)))
    cab=Shape()
    craft._slab(cab,-.616,-.189,.39,.651,.332,.745,.016,p['朱红'])
    cab.box(-.616,-.358,.396,.551,.012,.548,p['赤棕'])
    cab.box(-.616,-.365,.396,.501,.011,.489,p['饮水屏'])
    for z in (.282,.446):
        cab.box(-.616,-.375,z,.461,.013,.075,p['赤棕'])
        cab.rod((-.74,-.388,z+.041),(-.496,-.388,z+.041),.013,p['磨银'],12)
    cab.box(-.616,-.384,.396,.496,.006,.483,p['暗玻'])
    cab.box(-.847,-.39,.395,.014,.023,.085,p['浅金'])
    h.append(g,transform(cab,place(-.193,.012,0.)))
    # The short return hides the right jamb of the recessed fire cabinet.
    cuboid(g,-.476,-.258,.13,-.174,-.003,INNER_H,p['白灰'])
    cuboid(g,-.478,-.26,.0,-.172,-.003,.131,p['墨石'])
    for i in range(15):
        x=-1.946+.1*i
        g.box(x,-.431,.0023,.101,.061,.003,p['警黄'])
        sec=[(x-.042,-.461),(x+.003,-.461),(x+.046,-.401),(x+.001,-.401)]
        section(g,sec,.0039,.0047,p['缎墨'])
    g.box(-1.664,-.023,1.172,.282,.022,.128,p['赤棕'])
    g.box(-1.664,-.037,1.193,.238,.008,.009,p['牙白'])
    for d,m,r in ((.008,'铝白',.057),(.024,'赤棕',.041)):
        g.rod((-2.181,-d+.008,2.574),(-2.181,-d-.009,2.574),r,p[m],20)
    x=-1.701
    g.box(x,-.013,2.712,.096,.026,.131,p['牙白'])
    path=[(x,-.014,2.718),(x,-.15,2.718),(x,-.181,2.685),(x,-.181,2.472)]
    for a,b in zip(path,path[1:]):
        g.rod(a,b,.016,p['牙白'],12)
        ball(g,*b,.016,.016,.016,p['牙白'],10,5)
    h.disk(g,x,-.181,2.462,.071,.059,p['牙白'],24)
    h.disk(g,x,-.181,2.432,.066,.031,p['扣灰'],24)
    ball(g,x,-.181,2.404,.058,.058,.061,p['暗屏'],20,10)
    g.rod((x,-.218,2.377),(x,-.24,2.369),.018,p['钛黑'],16)
    at_door(st,VESTIBULE,'斜墙嵌柜和消防箱',transform(g,place(*FIRE,0.,-pi/4)))
    g=Shape()
    # Black floor-standing display in the corner. The face is blank.
    craft._slab(g,0.,.098,1.003,.713,.196,1.947,.018,p['钛黑'])
    g.box(0.,-.004,1.023,.662,.018,1.833,p['暗屏'])
    for t in (-1,1):
        g.box(.34*t,-.013,1.028,.012,.018,1.832,p['扣灰'])
    g.box(.278,-.016,.142,.072,.006,.006,p['灰沿'])
    craft._slab(g,0.,.021,.026,.757,.347,.046,.013,p['扣灰'])
    at_door(st,VESTIBULE,'转角黑屏',transform(g,place(-1.757,5.047,.003,.161)))


def inside(st,p):
    left=(LEFT,0.)
    far=(LEFT,CORNER[1])
    poly=[left,(C,0.),(C,D),(A,B),FIRE,CORNER,far]
    q=Shape()
    h.terrazzo(q,p,poly,0.,.817,.0,.173)
    for i,(a,b) in enumerate(zip(poly,poly[1:]+poly[:1])):
        if i!=2:
            h.edge(q,p,a,b,0.,.142,'深麻')
    q.box(0.,.272,.002,JAMB+.082,.119,.003,p['深麻'])
    for x in (LEFT+.138,LEFT+.384):
        q.box(x,(LIFT_A+LIFT_B)/2,.0022,.116,LIFT_B-LIFT_A,.0031,p['深麻'])
    at_door(st,VESTIBULE,PAVING,q)
    g=Shape()
    for a,b in (((LEFT,0.),(-JAMB/2,0.)),((JAMB/2,0.),(C,0.)),
                ((C,0.),(C,D)),((A,B),FIRE),(FIRE,CORNER),(CORNER,far),
                (far,(LEFT,LIFT_B)),((LEFT,LIFT_A),left)):
        h.lined(g,p,a,b,0.,INNER_H)
    cuboid(g,-JAMB/2,-.126,2.682,JAMB/2,0.,INNER_H,p['廊白'])
    cuboid(g,LIFT_X,LIFT_A,2.719,LEFT,LIFT_B,INNER_H,p['白灰'])
    for y in (LIFT_A-.063,LIFT_B+.063):
        g.box((LEFT-.129+LIFT_X)/2,y,INNER_H/2,LEFT-LIFT_X-.129,.126,INNER_H,p['白灰'])
        g.box((LEFT-.129+LIFT_X)/2,y,.075,LEFT-LIFT_X-.129,.134,.15,p['墨石'])
    # Return the two thin backings behind the display and the service
    # opening. Do not leave a pinhole in the grazing view from the lift.
    g.box(LEFT-.058,CORNER[1]+.054,1.554,.116,.129,3.108,p['白灰'])
    g.box(LEFT-.064,LIFT_B+.132,2.154,.097,.034,1.871,p['白灰'])
    directory(g,p)
    # An interior return over the long corridor opening conceals the
    # height change between the entrance cove and the flat passage.
    q=Shape()
    cuboid(q,0.,-.066,2.908,W,.071,INNER_H,p['白灰'])
    h.append(g,transform(q,place(A,B,0.,-pi/4)))
    at_door(st,VESTIBULE,'首层入口釉砖墙与层牌',g)
    g=Shape()
    section(g,poly,INNER_H,INNER_H+.094,p['顶面'])
    for a,b in zip(poly,poly[1:]+poly[:1]):
        for high,d,m in ((INNER_H-.055,.174,'顶面'),(INNER_H-.12,.141,'白灰'),
                         (INNER_H-.142,.177,'牙白')):
            beam(g,(*a,high),(*b,high),d,.047,p[m])
    at_door(st,VESTIBULE,'门内吊顶压边',g)
    ceiling_light(st,'内厅反射',-.037,2.293,3.027,2.337,2.86,58.,(.895,.948,1.))
    at_door(st,VESTIBULE,'红木立镜和曲脚',mirror(p),
            note='镜面实时反射。省略镜上铭文、图形和来访者。')
    fire_wall(st,p)



def lift_bay(st,p):
    # In the V13 local fit the elevator centre is roughly 0.32 m from
    # its projection from level 2. The side stair is only visible at the
    # edge of frame. This branch ends at the lift doors.
    x0=-6.245
    right=5.565
    left=3.043
    c=4.546
    g=Shape()
    h.terrazzo(g,p,[(x0,left),(LIFT_X,left),(LIFT_X,LIFT_A),(LEFT,LIFT_A),
                    (LEFT,LIFT_B),(LIFT_X,LIFT_B),(LIFT_X,right),(x0,right)],
               0.,.819,-3.581,4.17)
    h.edge(g,p,(LIFT_X,right),(x0,right),0.,.146,'深麻')
    h.edge(g,p,(x0,right),(x0,left),0.,.146,'深麻')
    h.lined(g,p,(LIFT_X,left),(LIFT_X,LIFT_A),0.,3.423)
    h.lined(g,p,(LIFT_X,LIFT_B),(LIFT_X,right),0.,3.423)
    h.lined(g,p,(LIFT_X,right),(-5.362,right),0.,3.423)
    h.lined(g,p,(x0,c-.642),(x0,left),0.,3.423)
    h.lined(g,p,(x0,right),(x0,c+.642),0.,3.423)
    h.lined(g,p,(x0,left),(-4.972,left),0.,3.423)
    cuboid(g,x0-.159,c-.642,2.206,x0,c+.642,3.424,p['顶面'])
    cuboid(g,x0,left,3.425,LIFT_X,right,3.553,p['顶面'])
    g.box(-4.261,4.275,3.399,.598,.671,.051,p['牙白'])
    g.box(-4.261,4.275,3.362,.547,.621,.024,p['冷光'])
    q=Shape()
    h.portal(q,p,LIFT_B-LIFT_A,openings=(138.,146.))
    h.append(g,transform(q,place(LEFT,(LIFT_A+LIFT_B)/2,0.,-pi/2)))
    g.box((x0-5.361)/2,right+.064,1.714,-5.361-x0,.103,3.428,p['夹灰'])
    for x in (x0+.023,-5.388):
        g.box(x,right,1.332,.054,.082,2.665,p['门灰'])
    for t in (.029,.497,1.948,2.644):
        g.box((x0-5.361)/2,right,t,-5.361-x0,.086,.049,p['门灰'])
    g.box((x0-5.361)/2,right+.007,1.298,-5.409-x0,.052,2.596,p['暗玻'])
    g.box(-5.782,right-.019,2.997,.933,.127,.733,p['白灰'])
    at_door(st,VESTIBULE,'绿上亮与候梯厅',g)
    g=Shape()
    for t in (-1,1):
        g.box(x0-.068,c+t*.58,1.103,.173,.124,2.206,p['磨银'])
        g.box(x0-.152,c+t*.257,1.041,.043,.512,2.078,p['拉丝'])
        g.box(x0-.127,c+t*.505,1.039,.012,.014,2.061,p['铬'])
        g.box(x0-.124,c+t*.059,1.916,.006,.108,.084,p['赤棕'])
        g.box(x0-.121,c+t*.059,1.916,.006,.077,.067,p['灰卡'])
    g.box(x0-.18,c,1.04,.025,1.041,2.08,p['扣灰'])
    g.box(x0-.064,c,2.146,.156,1.04,.12,p['拉丝'])
    g.box(x0-.064,c,.0,.166,1.061,.012,p['深麻'])
    for j in range(3):
        g.box(x0-.109+.019*j,c,.005,.007,1.024,.006,p['铝灰'])
    g.box(x0+.019,c+.791,1.264,.034,.116,.366,p['托灰'])
    g.box(x0+.037,c+.791,1.347,.009,.067,.121,p['暗屏'])
    g.box(x0+.043,c+.791,1.347,.004,.009,.038,p['蓝光'])
    g.rod((x0+.031,c+.791,1.127),(x0+.045,c+.791,1.127),.023,p['铬'],16)
    g.box(x0+.048,c-.873,1.093,.073,.278,.169,p['铝灰'])
    g.box(x0+.111,c-.873,1.026,.149,.283,.018,p['铬'])
    g.box(x0+.022,c-.873,1.665,.024,.253,.305,p['白卡'])
    g.box(x0+.031,c-.873,1.542,.016,.243,.054,p['深绿'])
    at_door(st,VESTIBULE,'首层闭合升降门和按钮',g)
    g=Shape()
    # A glimpse beyond the return: just the visible start of the rail,
    # tile line and treads. It is not part of the connected route.
    for i in range(4):
        x=-4.972
        y=left-i*.301
        cuboid(g,x,y-.301,.157*i,LIFT_X,y,.157*(i+1),p['黄阶'])
        g.box((x+LIFT_X)/2,y-.032,.157*(i+1),LIFT_X-x,.061,.006,p['旧铜'])
        g.box(x+.886,y-.12,.157*(i+1)+.412,.028,.029,.817,p['托灰'])
    beam(g,(-4.086,left,.972),(-4.086,left-1.2,1.595),.087,.054,p['红木'])
    g.box(-5.039,left-.602,1.71,.132,1.204,3.421,p['白灰'])
    beam(g,(-4.966,left,h.TILE),(-4.966,left-1.204,h.TILE+.628),.014,.021,p['墨石'])
    g.box(-3.728,left-1.218,1.709,2.494,.061,3.416,p['白灰'])
    g.box(LIFT_X-.08,left-.606,1.708,.148,1.202,3.416,p['白灰'])
    g.box(-3.732,left-.599,3.493,2.493,1.202,.141,p['顶面'])
    at_door(st,VESTIBULE,'候梯侧口收边',g,note='V13 只拍到扶手和墙裙。遮挡后的四级为视线拟合，止在门内，不与二楼连接。')
    ceiling_light(st,'首层电梯上灯',-4.251,4.428,3.278,2.267,1.136,63.,(.895,.948,1.))


def gallery_steps(st,p):
    g=Shape()
    cuboid(g,PORTAL_L,EDGE_Y,-.145,PORTAL_R,0.,0.,p['黄石'])
    for t in (-1.394,.0,1.394):
        g.box(t,EDGE_Y*.5,.00055,.003,-EDGE_Y,.001,p['深缝'])
    g.box((PORTAL_L+PORTAL_R)/2,EDGE_Y+.016,.001,PORTAL_R-PORTAL_L,.034,.002,p['深麻'])
    # Four equal risers. The first and last corners are separately
    # observed in V13; repeated arrises carry a slightly paler nosing.
    for i in range(4):
        a=PORTAL_Y if i==0 else EDGE_Y-.311*(4-i)
        tread=EDGE_Y-.311*(3-i)-a
        z=ENTRY_LEVEL*(1-i*.25)
        cuboid(g,PORTAL_L,a,-.112,PORTAL_R,a+tread,z-.036,p['水刷石'])
        cuboid(g,PORTAL_L,a,z-.036,PORTAL_R,a+tread+.011,z,p['淡花岗'])
        for k in range(3):
            g.box((PORTAL_L+PORTAL_R)/2,a+tread-.017-.012*k,z+.0005,
                  PORTAL_R-PORTAL_L,.005,.001,p['灰沿'])
    at_door(st,PORCH,'下沉四级及石台',g,note='V13 25.74 至 35.14 秒，从门廊向室内下行。高差按台面估算。')
    g=Shape()
    # Open inward from the descending porch. Passers-by and text are absent.
    hall.glass_pair(g,p,JAMB,bar=2.124)
    at_door(st,PORCH,GLASS,transform(g,place(0.,-.012,0.,pi)))
    g=Shape()
    for sign in (-1,1):
        cylindrical(g,p,sign*1.346,-.353,.631,True,1351+sign)
        cylindrical(g,p,sign*1.817,-.353,.402,False,1354+sign)
    at_door(st,PORCH,'门口四只花器与枝叶',g,
            note='按 V13 28.54、32.74 秒的盆底和高差。红枝、垂叶及外侧矮绿叶按轮廓拟合。')



def stone_portrait(st,p):
    """The approach ends at the outer edge of the stone gallery.
    The screen, glazed display and plaques are modelled without content."""
    g=Shape()
    y=PORTAL_Y
    l,r=-6.64,6.657
    top=6.232
    base=ENTRY_LEVEL
    hi=3.387
    for x,u in ((l,PORTAL_L),(PORTAL_R,r)):
        cuboid(g,x,y,base-.159,u,y+.216,top,p['砂墙'])
        cuboid(g,x,y-.013,base-.014,u,y,base+.056,p['石灰岩'])
    cuboid(g,PORTAL_L,y,hi,PORTAL_R,y+.226,3.944,p['砂墙'])
    cuboid(g,PORTAL_L,y,5.865,PORTAL_R,y+.221,top,p['砂墙'])
    for x,u in ((PORTAL_L,-1.57),(1.57,PORTAL_R)):
        cuboid(g,x,y,3.944,u,y+.208,5.865,p['砂墙'])
    cuboid(g,-1.57,y+.077,3.944,1.57,y+.182,5.865,p['牌底'])
    g.box(0.,y+.063,4.914,3.096,.045,1.831,p['暗屏'])
    g.box(0.,y+.043,3.993,3.113,.055,.065,p['磨银'])
    for x,s in ((PORTAL_L,-1),(PORTAL_R,1)):
        g.box(x+.074*s,(y+.216)/2,hi/2,.148,-y-.216,hi,p['砂墙'])
    for x,u in ((PORTAL_L,-JAMB/2),(JAMB/2,PORTAL_R)):
        cuboid(g,x,-.178,0.,u,-.126,hi,p['砂墙'])
    cuboid(g,-JAMB/2,-.178,2.682,JAMB/2,-.126,hi,p['砂墙'])
    cuboid(g,PORTAL_L,-.138,INNER_H,PORTAL_R,.0,hi,p['砂墙'])
    for sign in (-1,1):
        g.box(sign*(JAMB/2+.004),-.093,1.344,.026,.184,2.689,p['石灰岩'])
    g.box(0.,-.091,2.688,JAMB,.176,.031,p['石灰岩'])
    cuboid(g,PORTAL_L,y+.226,hi,PORTAL_R,-.14,hi+.177,p['顶面'])
    for x in (-.884,.884):
        for u in (-.721,-1.994):
            h.disk(g,x,u,hi-.009,.079,.021,p['铝灰'])
            h.disk(g,x,u,hi-.022,.069,.011,p['牙白'])
    # Wood return on the right side of the recessed doorway.
    g.box(PORTAL_R-.017,-.326,1.523,.031,.354,3.046,p['柚木'])
    g.box(PORTAL_R-.039,-.494,1.523,.016,.021,3.046,p['枣红'])
    at_door(st,PORCH,'浅石入口和上方黑屏',g)
    ceiling_light(st,'凹廊间接光',0.,-1.291,3.246,3.421,1.57,28.)

    g=Shape()
    for j in range(6):
        x=2.963+j*.562
        for i in range(4):
            z=2.134+i*.45
            g.box(x,y-.02,z,.505,.041,.394,p['牌底'])
            for s in (-1,1):
                g.box(x+s*.244,y-.044,z,.007,.009,.384,p['旧铜'])
                g.box(x,y-.044,z+s*.189,.491,.009,.007,p['旧铜'])
                for sign in (-1,1):
                    g.rod((x+s*.224,y-.039,z+sign*.168),(x+s*.224,y-.047,z+sign*.168),
                          .005,p['磨银'],7)
    # Left cabinet, sliding glass, two latches and unprinted papers.
    x=-4.458
    g.box(x,y-.085,2.206,3.014,.171,1.061,p['石灰岩'])
    g.box(x,y-.179,2.206,2.918,.036,.978,p['深绿'])
    for j in range(2):
        u=x+(j-.5)*1.416
        g.box(u,y-.209-j*.019,2.206,1.398,.009,.876,p['玻璃'])
        for s in (-1,1):
            g.box(u+s*.711,y-.218-j*.019,2.206,.033,.043,.919,p['拉丝'])
            g.box(u,y-.218-j*.019,2.206+s*.442,1.389,.042,.033,p['拉丝'])
        g.box(x+(j-.5)*.106,y-.247,2.057,.023,.021,.129,p['铬'])
    for u,z,w,d in ((-.991,2.253,.337,.429),(-.678,1.983,.243,.242),(.47,2.312,.299,.418)):
        g.box(x+u,y-.199,z,w,.002,d,p['雾白'])
    at_door(st,PORCH,'廊下二十四牌与展窗',g,note='六列四行保留各板的高差和包边，省略字样、标志和橱窗内容。')
    g=Shape()
    cuboid(g,l,-8.846,base-.184,r,y,base,p['淡花岗'])
    cuboid(g,l,y-.296,base,r,y,base+.0022,p['墨石'])
    for i in range(16):
        x=-6.451+i*.819
        g.box(x,y-3.091,base+.0007,.004,6.18,.0014,p['石缝'])
        for j in range(4):
            u=y-.517-j*1.638
            if not i%2:
                g.box(x,u,base+.0015,.206,.208,.0028,p['红麻'])
    for i in range(8):
        g.box(0.,y-.52-i*.819,base+.0007,r-l,.004,.0014,p['石缝'])
    cuboid(g,l,-8.841,top,r,y+.041,top+.226,p['石灰岩'])
    for j in range(42):
        g.box(0.,y-.118-.142*j,top-.068,r-l,.088,.135,p['石灰岩'])
    for x in (-4.201,1.971):
        g.box(x,y-3.281,top-.147,.091,5.822,.026,p['雾白'])
    at_door(st,PORCH,'门廊石坪与条形吊顶',g,note='入口视野外止于门廊，未建相邻楼翼和前院。')



RAMP_X=.721
RAMP_TOP=1.546
RAMP_END=7.492
RAMP_DROP=.632
POST_ROWS=(6.421,9.611)
POST_X=1.901


def ramp(g,p,x0,x1,y0,y1,z):
    poly=[(y0,-.133),(y1,z-.133),(y1,z),(y0,0.)]
    g.shell([(x0,y,t) for y,t in poly],[(x1,y,t) for y,t in poly],p['路灰'])


def grille(g,p,x,low,high):
    count=3
    post=.062
    def elev(v):
        return (low-v)/(high-low)*RAMP_DROP
    for i in range(count+1):
        y=low+(high-low)*i/count
        z=elev(y)
        g.box(x,y,z+.543,post,post,1.086,p['铁黑'])
        g.box(x,y,z+.018,.11,.11,.029,p['扣灰'])
        g.box(x,y,z+1.086,.073,.073,.026,p['扣灰'])
        for t in (-1,1):
            h.disk(g,x+t*.042,y,z+.037,.007,.011,p['拉丝'],6)
    for k in range(1,count*14):
        if k%14==0:
            continue
        y=low+(high-low)*k/(count*14)
        g.box(x,y,elev(y)+.496,.019,.021,.864,p['铁黑'])
    for z,w,d,key in ((.086,.036,.042,'铁黑'),(.88,.047,.051,'铁黑'),
                      (.981,.035,.032,'托灰')):
        beam(g,(x,low,z),(x,high,z-RAMP_DROP),w,d,p[key],(1.,0.,0.))


def ramp_view(st,p):
    # Coordinates here are relative to the centre of the glass sill.
    # Only the near rail, the landing and the two visible posts are tied
    # to the V15–16 reconstruction. Distant greenery is for occlusion.
    origin=(W/2,hall.END1,0.)
    g=Shape()
    r=RAMP_X
    end=1.938
    left=-1.513
    z=-RAMP_DROP
    cuboid(g,left,0.,-.139,end,RAMP_TOP,0.,p['淡花岗'])
    for i in range(7):
        g.box(left+.026+i*.562,RAMP_TOP/2,.0009,.0035,RAMP_TOP,.0017,p['石缝'])
    for i in range(3):
        g.box((end+left)/2,.139+i*.569,.001,end-left,.0035,.0019,p['石缝'])
    ramp(g,p,r,end,RAMP_TOP,RAMP_END,z)
    ramp(g,p,left,r,RAMP_TOP,4.672,z)
    cuboid(g,left,4.672,z-.139,r,RAMP_END,z,p['路灰'])
    # Short retaining strip below the near metal rail.
    poly=[(RAMP_TOP,-.103),(RAMP_END,z-.119),(RAMP_END,z+.042),(RAMP_TOP,.034)]
    g.shell([(r-.062,y,t) for y,t in poly],[(r+.042,y,t) for y,t in poly],p['石灰岩'])
    cuboid(g,r-.062,1.56,z-.103,r+.042,RAMP_END,z+.039,p['石灰岩'])
    for x in (r,1.879):
        grille(g,p,x,RAMP_TOP,RAMP_END)
    cuboid(g,left,RAMP_END,z-.124,end,15.791,z,p['路灰'])
    for x in (left,end):
        g.box(x,10.302,z+.009,.079,10.968,.116,p['石灰岩'])
    cuboid(g,-14.,15.791,z-.139,16.,21.341,z,p['侧麻'])
    cuboid(g,-14.,16.087,z+.0007,16.,17.171,z+.0034,p['步道蓝'])
    add(st,EXTERIOR,'北门石台与坡道栏栅',g,1,origin,
        note='V15 119.9 秒至 V16 5.8 秒同门同栏。近侧四根黑立柱约降 0.63 米，中径坡折按地面点拟合。')

    g=Shape()
    for x in (POST_X,POST_X+3.422):
        for y in POST_ROWS:
            g.box(x,y,.731,.159,.161,2.754,p['红木'])
            g.box(x,y,z+.146,.198,.201,.308,p['牌底'])
            g.box(x,y,2.062,.188,.323,.132,p['枣红'])
        g.box(x,8.016,2.115,.163,3.927,.193,p['红木'])
    for y in POST_ROWS:
        g.box(POST_X+1.711,y,2.035,3.594,.117,.173,p['枣红'])
    for i in range(10):
        g.box(POST_X+1.711,6.22+i*.393,2.235,4.324,.08,.149,p['红木'])
    add(st,EXTERIOR,'木廊两道可见横架',g,1,origin,note=CAPTION)

    g=Shape()
    rng=Random(5916)
    q=Shape()
    cuboid(q,-11.,-23.,-1.011,40.,37.,-.734,p['池绿'])
    for j in range(4):
        x=2.338+j*.39
        for k in range(23):
            y=1.84+k*.483
            u=.922+rng.uniform(-.086,.154)
            ball(q,x,y,-.108,.441,.386,u*.683,p[rng.choice(('外叶一','外叶二','外叶三'))],7,4,.791)
            if j<=1:
                leaf_cloud(q,p,rng,Vector((x-.213,y,.536)),.301,.303,.269,28)
    cuboid(q,-10.,20.712,-.791,11.,21.746,1.318,p['外叶三'])
    for j in range(82):
        x=-10.+j*.257
        for y,t in ((20.546,.467),(20.724,1.23)):
            ball(q,x,y+rng.uniform(-.061,.1),t,.351,.331,.472,
                 p['外叶'+rng.choice('一二三')],7,4,.883)
            leaf_cloud(q,p,rng,Vector((x,y-.291,t)),.256,.216,.436,12)
    # Muted distant return, fitted only to the angular extent through
    # the narrow aperture. No campus footprint is inferred from it.
    cuboid(q,-3.413,28.731,-.843,4.612,32.025,15.226,p['窗外石'])
    for j in range(4):
        a=2.317+j*3.278
        q.box(.598,28.693,a,8.034,.092,.138,p['石灰岩'])
        for k in (-1,1):
            q.box(-1.437+.237*k,28.642,a+2.199,.39,.147,.811,p['窗影'])
            q.box(-1.437+.237*k,28.561,a+2.213,.398,.052,.054,p['浅框'])
    q.box(.598,28.679,1.302,8.034,.103,1.56,p['窗影'])
    for j in range(7):
        q.box(-3.331+1.304*j,28.616,1.284,.094,.062,1.528,p['浅框'])
    h.append(g,transform(q,place(*origin)))
    add(st,EXTERIOR,'窗下绿篱与对面墙',g,1,note=CAPTION)
    # Preserve the upper stair's layered skyline and its two daylight
    # backdrops. The previous raised strip of lawn would bisect the door.
    g=Shape()
    north.vista_tower(g,p,8.97,29.756,6.071,10.91,5,True)
    for j in range(4):
        north.vista_tower(g,p,-31.+j*8.2,36.+j*.76,7.523,15.037+cos(j)*2.992,6)
    q=Shape()
    for u,d,w,t in ((-18.,31.,7.791,8.18),(-10.,33.,5.98,8.141),
                    (12.275,29.,6.911,10.164),(19.17,32.,5.672,11.87)):
        north.vista_tower(q,p,u,d,w,t,7)
    north.vista_tower(q,p,11.614,21.775,9.26,4.061,7,True)
    h.append(g,transform(q,place(0.,0.,0.,-pi/2)))
    for j in range(14):
        x=-8.571+1.134*j
        ball(g,22.181,x,-6.957,1.975,1.469,rng.uniform(1.38,2.313),p['外叶三'],8,5)
    add(st,EXTERIOR,'阶下借景及楼影',g,2,(0.,0.,h.flights.LEVEL),note=CAPTION)



# Survey camera centres and directions in the stair coordinate system.
VIEWS=(
    ('门廊向下望玻门', 1, 1, (4.6753, -51.9536, 2.0483), (1.957, -50.0444, 0.768), -0.09397, 20.9050195, 'V13', 27.54),
    ('石墙及二十四牌', 5, 1, (9.3912, -50.4515, 2.3155), (5.9871, -49.659, 2.992), 0.00462, 20.9050195, 'V13', 22.34),
    ('入户凹廊', 9, 1, (6.2525, -52.0437, 2.1822), (2.8626, -50.9851, 2.4298), -0.01299, 20.9050195, 'V13', 25.74),
    ('看台阶和花器', 13, 1, (4.4899, -52.097, 2.0434), (1.4202, -51.5503, 0.3252), -0.1065, 20.9050195, 'V13', 29.94),
    ('门边四盆', 17, 1, (4.0155, -51.777, 2.0369), (1.1962, -50.254, 0.4859), -0.03346, 20.9050195, 'V13', 32.74),
    ('红框长拉手', 21, 1, (2.519, -51.314, 1.9805), (-0.1938, -49.0646, 1.4758), -0.01546, 20.9050195, 'V13', 35.14),
    ('进门看黑屏', 25, 1, (2.1256, -51.0976, 1.61), (-0.4747, -48.7801, 0.8745), -0.02174, 20.9050195, 'V13', 36.34),
    ('一楼消防柜和廊口', 29, 1, (0.925, -50.1654, 1.4618), (-1.4334, -47.5749, 0.8284), -0.03454, 20.9050195, 'V13', 38.74),
    ('红木立镜', 33, 1, (-0.5862, -48.9909, 1.3644), (-2.627, -51.6405, 0.1443), -0.01076, 20.9050195, 'V13', 45.94),
    ('首层候梯间', 37, 1, (-2.9083, -48.4211, 1.7862), (-6.0749, -49.9765, 2.2623), -0.06257, 20.9050195, 'V13', 53.94),
    ('绿墙放映机', 41, 1, (0.5878, -48.2242, 1.7027), (2.072, -45.0076, 2.055), 0.00467, 20.8579852, 'V15', 0.16667),
    ('过首樘门', 45, 1, (0.8578, -45.1409, 1.6855), (2.3015, -41.9453, 2.3001), 0.02093, 20.8579852, 'V15', 6.16667),
    ('一楼走廊灯线', 49, 1, (0.6429, -36.2655, 1.6663), (0.9242, -32.7182, 1.7734), -0.0088, 20.8579852, 'V15', 23.16667),
    ('曲面胶片近看', 53, 1, (1.1143, -27.1414, 1.6194), (3.2691, -24.4312, 2.447), -0.00703, 20.8579852, 'V15', 43.16667),
    ('向北看墨色胶片', 57, 1, (0.8513, -11.4976, 1.6763), (1.2596, -7.9791, 2.0328), -0.00911, 20.8828125, 'V15', 99.83333),
    ('远处黑栏', 61, 1, (0.798, -6.434, 1.6772), (1.9264, -3.0662, 1.9184), -0.00283, 20.8828125, 'V15', 113.83333),
    ('金色曲框和北门', 65, 1, (0.843, -4.8329, 1.6739), (1.233, -1.3048, 1.9457), 0.00836, 20.9090016, 'V15', 117.1),
    ('从双门看外侧', 69, 1, (0.6598, -2.4753, 1.6468), (0.7457, 1.0837, 1.6474), -0.00232, 20.9090016, 'V15', 121.3),
    ('廊尽处右转', 73, 1, (0.6597, -1.1917, 1.6439), (0.8711, 2.362, 1.6627), 0.00276, 20.9090016, 'V15', 124.1),
    ('一层梯门上亮', 77, 1, (0.6342, -0.7233, 1.6543), (4.0029, 0.3956, 1.9247), 0.03937, 20.9090016, 'V16', 1.1),
    ('北门和木架', 81, 1, (0.567, -0.6137, 1.5611), (1.6619, 2.6813, 0.7754), -0.02208, 20.9090016, 'V16', 4.7),
    ('过门槛向北梯', 85, 1, (0.8763, -0.4079, 1.5437), (3.2496, 2.1675, 0.9045), -0.00783, 20.9090016, 'V16', 6.7),
    ('两扇灰门内', 101, 1, (0.7737, -0.1749, 1.6573), (4.3266, 0.0476, 1.6845), -0.00591, 20.8321219, 'V16', 50.5),
    ('起步和内侧扶手', 107, 1, (0.7563, -0.2087, 1.3479), (3.9243, -0.3572, -0.2691), 0.01319, 20.8321219, 'V16', 53.3),
    ('梯下矮门', 113, 1, (1.6814, 0.0274, 1.575), (5.1889, 0.6208, 1.4369), -0.01838, 20.8321219, 'V16', 56.5),
    ('一层黑边踏步', 119, 1, (2.7382, 0.6095, 1.5925), (6.1757, 1.5308, 1.6844), -0.03237, 20.8321219, 'V16', 59.7),
    ('上行望转台', 125, 1, (3.5552, 0.9674, 1.7501), (6.8833, 0.3449, 2.85), -0.03274, 20.8321219, 'V16', 67.3),
    ('踏步和红砖柱', 131, 1, (5.6651, 0.8507, 2.8094), (8.8052, -0.4419, 3.8783), -0.02495, 20.8321219, 'V16', 73.9),
    ('窗下横栏', 137, 1, (7.123, 0.445, 3.3552), (10.2709, -0.8454, 2.3069), -0.00132, 20.8321219, 'V16', 79.7),
    ('左侧短边窗', 143, 1, (7.5014, 0.3924, 3.3504), (8.8364, 3.4224, 2.0426), -0.01801, 20.8321219, 'V16', 83.7),
    ('转台回看高窗', 149, 1, (7.4018, -1.0355, 3.7208), (10.628, -0.0636, 4.87), 0.02676, 20.8321219, 'V16', 88.7),
    ('转身看上跑', 161, 2, (8.1841, -0.6364, -0.1433), (4.7859, -0.6461, 0.9176), -0.01158, 20.8274648, 'V16', 108.3),
    ('走向二楼', 167, 2, (6.8608, -0.7434, -0.137), (3.4958, -0.7007, 1.0241), -0.01078, 20.8274648, 'V16', 111.9),
    ('二层管线和画框', 173, 2, (5.5186, -0.9736, 0.5013), (2.1617, -0.4987, 1.5872), 0.00371, 20.8274648, 'V16', 115.1),
    ('二层门楣', 179, 2, (5.0859, -1.0646, 0.7743), (1.7515, -0.4042, 1.8323), -0.00748, 20.8274648, 'V16', 116.5),
    ('二层平台和红箱', 185, 2, (4.48, -1.0823, 0.8968), (1.165, 0.2106, 1.0085), 0.01609, 20.8274648, 'V16', 118.3),
    ('由楼梯望端窗', 191, 2, (2.9915, -0.5942, 1.4562), (1.8088, 2.6754, 0.6915), -0.03184, 20.8274648, 'V16', 122.3),
    ('饮水机与青花盆', 197, 2, (1.251, -0.184, 1.469), (0.9506, 3.3018, 0.8116), -0.04262, 20.8274648, 'V16', 126.7),
    ('二层回廊起点', 211, 2, (0.843, -0.0555, 1.579), (1.6352, -3.4885, 1.0679), -0.02438, 20.8645031, 'V16', 140.625),
    ('相邻两门', 219, 2, (0.7988, -1.4408, 1.6151), (0.7612, -5.0005, 1.5925), -0.01718, 20.8645031, 'V16', 147.625),
    ('二层洗手台', 227, 2, (0.836, -3.896, 1.5562), (0.6727, -7.4401, 1.263), 0.002, 20.8645031, 'V16', 151.375),
    ('望对开门', 235, 2, (0.6518, -6.5727, 1.5983), (0.791, -10.1273, 1.4603), -0.01874, 20.8645031, 'V16', 156.375),
    ('二楼装裱', 243, 2, (0.7653, -7.5479, 1.5955), (0.8881, -11.1045, 1.5005), -0.01964, 20.8645031, 'V16', 157.625),
    ('经过横幅', 251, 2, (0.7933, -11.9593, 1.5562), (0.807, -15.5089, 1.2849), -0.01932, 20.8645031, 'V16', 163.625),
    ('走道灯槽', 259, 2, (0.8121, -14.6753, 1.5414), (0.8619, -18.2263, 1.2935), -0.02846, 20.8645031, 'V16', 167.125),
    ('长廊宽画框', 267, 2, (0.8326, -17.3501, 1.5447), (0.8047, -20.8956, 1.2257), -0.0181, 20.8645031, 'V16', 170.375),
    ('顺廊回厅', 275, 2, (0.7625, -25.0145, 1.5076), (0.8016, -28.557, 1.1572), -0.03165, 20.8645031, 'V16', 179.375),
    ('望前方共享厅', 283, 2, (0.8671, -30.3169, 1.4745), (0.9239, -33.8488, 1.0314), -0.01636, 20.8645031, 'V16', 185.375),
)
# End survey cameras


def views(st):
    for label,frame,level,eye,aim,roll,lens,clip,t in VIEWS:
        ob=st.view(label,frame,eye,aim,lens)
        ob.matrix_world=BASE[level]@ob.matrix_world@Matrix.Rotation(roll,4,'Z')
        ob['HZ2_画幅']='16:9'
        ob['HZ2_参考编号']=clip
        ob['HZ2_参考秒']=t
    for code in ('56','58'):
        for marker in scene(code).timeline_markers:
            if code=='56' and marker.frame!=11:
                continue
            old=marker.camera
            label=old.name.split('视角·',1)[-1]
            frame=291 if code=='56' else marker.frame+300
            ob=old.copy()
            name=KEY+'视角·'+label
            require(name not in bpy.data.objects and len(name.encode())<=63,name)
            ob.name=name
            ob['HZ2_原场景']=code
            ob['HZ2_原物件']=old.name
            if code=='56':
                ob['HZ2_画幅']='16:9'
                ob['HZ2_参考编号']='V17'
                ob['HZ2_参考秒']=12.7167
            st.group('机位',local=True).objects.link(ob)
            st.s.timeline_markers.new(label,frame=frame).camera=ob
            st.s.frame_end=max(frame,st.s.frame_end)
            st.views.append(name)


def apply(full):
    initial=bpy.context.scene
    try:
        activate('56')
        activate('58')
        st=Study(NAME,KEY,I,False,NOTE)
        p=palette()
        sources(st,p)
        soffit_return(st,p)
        stone_portrait(st,p)
        gallery_steps(st,p)
        inside(st,p)
        lift_bay(st,p)
        module=sys.modules[__name__]
        hall.install(st,p,module)
        flights.install(st,p,module)
        ramp_view(st,p)
        garden_view(st,p)
        views(st)
        st.s.render.resolution_x,st.s.render.resolution_y=1920,1080
        result=st.record()
        result['checks']=verify(full)
        return result
    finally:
        bpy.context.window.scene=initial


def inherited(sc):
    omitted=set()
    shared=private=0
    for old in scene('58').objects:
        if old.type not in {'MESH','LIGHT'}:
            continue
        label=old.name[len(north.KEY):]
        new=KEY+label
        if label in OMIT:
            require(new not in sc.objects,'Dropped bay '+label)
            omitted.add(label)
            continue
        ob=sc.objects.get(new)
        require(ob and ob!=old and ob.get('HZ2_原物件')==old.name,new)
        require(not north.changed(old.matrix_world,ob.matrix_world),new+' datum')
        if label==CUT:
            require(ob.data!=old.data and len(ob.data.vertices)+8==len(old.data.vertices),'Private floor')
            private+=1
        elif label in (SKY,BACKER):
            require(ob.data!=old.data and len(ob.data.vertices)==len(old.data.vertices),label+' copy')
            private+=1
        else:
            require(ob.data==old.data,new+' link')
            shared+=1
    require(omitted==OMIT and private==3 and shared>260,'Reuse count '+str(omitted))
    return dict(shared=shared,private=private,omitted=len(omitted))


def shots(sc):
    targets=[r[1] for r in VIEWS]+[291]+[m.frame+300 for m in scene('58').timeline_markers]
    check_views(sc,KEY,targets)
    require(len(sc.timeline_markers)==len(set(targets)) and sc.frame_end==max(targets),'Walk cameras')
    for label,frame,level,eye,aim,roll,lens,clip,t in VIEWS:
        cam=next(m.camera for m in sc.timeline_markers if m.frame==frame)
        q=BASE[level].inverted()@cam.matrix_world
        require((q.translation-Vector(eye)).length<.00015,label+' position')
        d=(Vector(aim)-Vector(eye)).normalized()
        require(d.dot(-(q.to_3x3()@h.U))>.99999 and abs(cam.data.lens-lens)<.0001,label+' aim')
        require(cam.get('HZ2_参考编号')==clip and abs(cam.get('HZ2_参考秒')-t)<.0001,label+' source')
    return len(targets)


def verify(full):
    orig=bpy.context.scene
    try:
        activate('56')
        activate('58')
        sc=activate('59')
        require(all(ob.name.startswith(KEY) for ob in sc.objects),'Entrance isolation')
        if full:
            require(not any(ob.name.startswith(KEY) for ob in scene('31').objects),'Unplaced entrance')
        return dict(views=shots(sc),sources=inherited(sc),treads=stairs(sc),walk=supporting(sc),
                    sight=observations(sc),passages=openings(sc),
                    lights=sum(o.type=='LIGHT' for o in sc.objects))
    finally:
        bpy.context.window.scene=orig



def walk59(return_trip=False):
    points=[]
    slopes=set()
    def go(label,x,y,z,slope=False):
        if slope:
            slopes.add(len(points)-1)
        points.append((label,(x,y,z)))
    def door(label,x,y,z=.0,slope=False):
        go(label,*(MOUTH@Vector((x,y,z-RISE))),slope)
    door('石坪近门',0.,-4.012,ENTRY_LEVEL)
    door('凹廊踏步前',0.,-2.496,ENTRY_LEVEL)
    door('下行第一阶',0.,EDGE_Y-3*.311,ENTRY_LEVEL*.875,True)
    door('下行第四阶',0.,EDGE_Y,ENTRY_LEVEL*.125,True)
    door('花器之间',0.,-.653,.0,True)
    door('过门厅玻门',0.,.336)
    door('镜台前',0.,1.944)
    door('候梯厅门外',-.767,3.807)
    door('通过绿上亮',-2.881,4.127)
    door('首层升降门前',-5.426,4.533)
    door('回到绿门内',-2.881,4.127)
    door('回到门厅',-.767,3.807)
    door('转向银套',.357,2.183)
    go('展廊前',.856,-L-.414,-RISE)
    go('放映机下',.856,-L+1.953,-RISE)
    go('胶片廊中央',.856,-L+22.121,-RISE)
    go('北梯门外',.856,-.063,-RISE)
    go('北门石台',.856,hall.END1+.972,-RISE)
    go('回到北梯',.856,-.063,-RISE)
    go('入首层灰门',2.611,-.063,-RISE)
    for level,z,ceil in ((1,-RISE,RISE),(2,0.,h.flights.LEVEL)):
        name=str(level)+'层'
        mid=ceil-flights.H/2
        start,turn,r=flights.START,flights.TURN,flights.R
        go(name+'下跑前',3.118,.707,z)
        go(name+'起步',start,.707,z+mid/24,True)
        go(name+'下跑末级',turn,.707,z+mid*23/24,True)
        go(name+'窗前',7.626,.707,z+mid,True)
        go(name+'转身',7.626,-.899,z+mid)
        go(name+'上跑首级',turn,-.899,z+mid+r/2,True)
        go(name+'上跑末级',start,-.899,z+ceil-r/2,True)
        go(name+'到站',3.021,-.857,z+ceil,True)
        go(name+'门前',2.638,-.071,z+ceil)
        if level==1:
            pivot=len(points)-1
    go('穿三层灰门',.858,-.071,h.flights.LEVEL)
    if return_trip:
        for i in range(len(points)-2,pivot-1,-1):
            name,pt=points[i]
            go(name+'回程',*pt,i in slopes)
    else:
        # A second test leg is checked independently from the same platform.
        return points,slopes,pivot
    go('出二楼灰门',.858,-.071,0.)
    go('二层近对开门',.858,-L+35.902,0.)
    go('二层廊内',.858,-L+16.003,0.)
    go('续上原走廊',.858,-L+8.117,0.)
    return points,slopes,pivot


def supporting(sc):
    transfer={CUT,BACKER,SKY,'三层梯口平台','三层灰门和上亮','上行分格栏杆与回头','三楼北廊水磨石',
              '两列白釉砖和黑线','十四樘榉木门','斜墙砖与上层红管','十二格窗与短边亮窗'}
    parts=[ob for ob in sc.objects if ob.type=='MESH'
           and (not ob.get('HZ2_原场景') or ob.name[len(KEY):] in transfer)]
    bvh=tree(parts,P)
    route,stairs,pivot=walk59(True)
    samples=0
    # Avoid testing the exact same surface twice on the return branch.
    skip=len(route)-5
    for j,((_,a),(name,b)) in enumerate(zip(route,route[1:])):
        if pivot+10<=j<skip:
            continue
        a,b=Vector(a),Vector(b)
        error=.177 if j in stairs else .016
        side=h.U.cross(b-a).normalized()
        count=1+int((b-a).length/.086)
        for i in range(count+1):
            pt=a.lerp(b,i/count)
            for s in (-.3,-.15,0.,.15,.3):
                q=pt+s*side
                foot=h.hit(bvh,q+h.U*error,-h.U,error*2,name)
                require(not bvh.ray_cast(foot+.023*h.U,h.U,1.962)[0],name+' head '+str(q))
                samples+=1
            for z in ((.347 if j in stairs else .056),.744,1.089,1.394,1.848):
                for d in (h.X,-h.X,h.Y,-h.Y):
                    require(not bvh.ray_cast(pt+h.U*z,d,.3)[0],name+' body '+str(pt))
    return samples


def stairs(sc):
    probes=0
    for level in (1,2):
        g=tree([sc.objects[KEY+flights.TREADS[level-1]]],BASE[level])
        rise=RISE if level==1 else h.flights.LEVEL
        for j in range(12):
            x=flights.START+j*flights.G
            for sign in (-1,1):
                y=flights.MID+.824*sign
                z=(rise-flights.H/2)*(j+1)/12 if sign==1 else rise-flights.R*j
                p=h.hit(g,(x+.156*sign,y,z+.102),-h.U,.141,'Level')
                q=h.hit(g,(x-.055*sign,y,z-.006),sign*h.X,.09,'Nosing')
                require(abs(p.z-z)<.001 and abs(q.x-x+.0165*sign)<.001,'Tread '+str(j))
                probes+=1
    g=tree([sc.objects[KEY+'下沉四级及石台']],BASE[1]@MOUTH)
    for j in range(4):
        t=h.hit(g,(0.,EDGE_Y-.311*j-.12,ENTRY_LEVEL+.02),-h.U,.677,'Outer tread')
        require(abs(t.z-ENTRY_LEVEL*(j+1)/4)<.001,'Entry fall')
    return dict(flights=4,treads=probes,outside=4,upper_half=round(flights.UPPER,3))



def leaf_cloud(g,p,rng,base,width,depth,height,count):
    """Clusters only for the exterior. A raised arch makes the front and
    underside catch light at different inclinations through the glass."""
    colours=('外叶一','外叶二','外叶三','外叶三','外叶四')
    for i in range(count):
        a=i*2.392
        f=sin(i*8.781+rng.random()*.643)
        b=width*(1.-f*f)**.5
        q=base+Vector((b*cos(a),depth*b/width*sin(a),height*f))*rng.uniform(.478,1.061)
        ax=tau*rng.random()
        scale=rng.uniform(.084,.167)
        direction=Vector((cos(ax),sin(ax),rng.uniform(-.828,.88))).normalized()
        side=h.U.cross(direction).normalized()
        side=(side+direction.cross(side)*rng.uniform(-1.294,1.504)).normalized()
        up=direction.cross(side)
        pts=[q+(direction*x+side*y+up*.159*(1.-abs(x)))*scale
             for x,y in ((-.89,-.05),(-.211,-.448),(.463,-.346),(1.,.0),
                         (.311,.391),(-.308,.457))]
        # Triangulate both surfaces on matching diagonals to keep the
        # thin blade closed, including where the tips turn downward.
        faces=[(k,(k+1)%6,(k+1)%6+6,k+6) for k in range(6)]
        for a,b,c in ((0,1,5),(1,2,4),(1,4,5),(2,3,4)):
            faces.extend(((a,c,b),(a+6,b+6,c+6)))
        g.solid([tuple(v-up*.004) for v in pts]+[tuple(v) for v in pts],faces,p[rng.choice(colours)])


def garden_view(st,p):
    # The leaves behind the glass cross the sight line below the crowns
    # already present at the third floor. Keep the branches above the
    # ground and behind the corner returns of the full-height window.
    g=Shape()
    rng=Random(16928)
    for i,(x,y,top) in enumerate(((11.86,-2.54,5.53),(11.473,.769,5.612),
                         (14.735,-5.602,6.055),(14.871,-1.723,5.562),
                         (15.316,2.534,5.903),(10.75,4.944,5.37))):
        base=Vector((x,y,-.726))
        node=base+Vector((.175*cos(i),.219*sin(i),2.246))
        collar=base.lerp(node,.348)
        g.rod(base,collar,.086,p['砂墙'],8,.076)
        g.rod(collar,node,.076,p['枝褐'],8,.056)
        for j in range(6):
            u=(.112*i+j/6)*tau
            y1=(top-1.781)*rng.uniform(.496,.735)
            mid=node+Vector((.658*cos(u),.687*sin(u),y1))
            g.rod(node,mid,.039,p['枝褐'],7,.022)
            for k in range(3):
                a=u-(k-1)*1.177
                at=node.lerp(mid,.876 if k!=1 else .628)
                tip=mid+Vector((.686*cos(a),.821*sin(a),rng.uniform(-.286,1.206)))
                g.rod(at,tip,.023,p['枝褐'],6,.008)
                leaf_cloud(g,p,rng,tip,.551,.554,.59,43)
                if (k+j)%2:
                    foot=at.lerp(tip,.631)
                    tip2=foot+Vector((.394*cos(a+2.),.508*sin(a+2.),.251))
                    g.rod(foot,tip2,.011,p['枝褐'],5,.004)
                    leaf_cloud(g,p,rng,tip2,.39,.43,.419,18)

    # Liriope-like verge visible through the lower rail. Solid tapered
    # blades share a tip drift within each tuft. The receding ground is a
    # softly mottled material; height stays below the pale trunk collars.
    cuboid(g,9.225,-8.01,-.739,20.85,5.535,-.534,p['林下草'])
    for a in range(37):
        for b in range(38):
            x=9.52+.282*a+rng.uniform(-.114,.114)
            y=-7.371+.317*b+rng.uniform(-.117,.117)
            phase=tau*rng.random()
            t=rng.uniform(.099,.238)
            for j in range(4):
                u=phase+j*1.469
                axis=Vector((cos(u),sin(u),0.))
                across=Vector((-sin(u),cos(u),0.))
                root=Vector((x,y,-.545))+.046*axis
                mid=root+.066*axis+t*h.U
                tip=root+rng.uniform(.089,.217)*axis+t*rng.uniform(.572,1.26)*h.U
                outline=[root-.014*across,mid-.028*across,tip,mid+.029*across,root+.014*across]
                normal=(mid-root).cross(across).normalized()*.002
                shapes=[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)]
                for r,s,q in ((0,1,4),(1,2,3),(1,3,4)):
                    shapes.extend(((r,q,s),(r+5,s+5,q+5)))
                g.solid([tuple(v-normal) for v in outline]+[tuple(v) for v in outline],
                        shapes,p[rng.choice(('外叶一','外叶三','外叶二','林下草'))])

    add(st,EXTERIOR,'窗外近枝与林下小灌木',g,note=CAPTION)



def openings(sc):
    counts=[]
    widths=[]
    for level,layout in ((1,hall.OPEN1),(2,hall.OPEN2)):
        wall=tree([sc.objects[KEY+hall.WALLS[level]]],BASE[level])
        door=tree([sc.objects[KEY+hall.DOORS[level]]],BASE[level])
        count=0
        for side,sequence in enumerate(layout):
            axis=h.X if side else -h.X
            for s,w,style in sequence:
                y=s-L
                for delta in (0.,-.43*w,.43*w):
                    origin=(W/2,y+delta,1.179)
                    require(wall.ray_cast(origin,axis,1.076)[0] is None,'Closed wall '+str(origin))
                    h.hit(door,origin,axis,1.936,'Missing door')
                for j in (-1,1):
                    at=(W/2,y+j*(w/2+.046),.943)
                    h.hit(wall,at,axis,W/2+.02,'Jamb return')
                count+=1
        for s in (8.443,26.619,38.401,45.644):
            at=(W/2,s-L,.932)
            a=h.hit(wall,at,-h.X,W/2+.01,'West lining')
            b=h.hit(wall,at,h.X,W/2+.01,'East lining')
            widths.append(b.x-a.x)
        counts.append(count)
    require(counts==[14,13] and all(1.691<d<1.724 for d in widths),'Entry corridor dimensions')
    return dict(doors=counts,clear_at_tiles=round(min(widths),3))


def observations(sc):
    """Observed image corners at their source decode widths. Probes land
    on the evaluated solid, not the input centreline of the stairs."""
    refs=[]
    T=BASE[1]@MOUTH
    g=tree([sc.objects[KEY+'下沉四级及石台']],T)
    for j,uv in enumerate(((278,258),(242,258),(201,258),(149,259))):
        a=h.hit(g,(PORTAL_L+.002,EDGE_Y-.311*j+.009,ENTRY_LEVEL+.053),-h.U,.71,'Porch lip')
        refs.append((13,922,T@a,uv,8.1))
    t=tree([sc.objects[KEY+flights.TREADS[0]]],BASE[1])
    for f,points in (
            (113,((1,184,371),(3,224,294),(5,252,242),(7,271,201),(9,285,171),(11,298,146))),
            (119,((4,298,340),(6,324,265),(8,344,215),(10,358,181),(11,361,164)))):
        for j,x,y in points:
            z=flights.R*(j+1)
            a=flights.START+j*flights.G
            q=h.hit(t,(a-.055,flights.NORTH-.16,z-.006),h.X,.095,'Step lip')
            refs.append((f,679,BASE[1]@q,(x,y),8.1))
    t=tree([sc.objects[KEY+flights.GATES[1]]],BASE[2])
    for frame,targets in ((173,((314,95),(453,105))),(179,((308,92),(461,106)))):
        for sign,uv in zip((-1,1),targets):
            q=h.hit(t,(2.039,sign*.76,2.698),-h.X,.264,'Second storey head')
            refs.append((frame,679,BASE[2]@q,uv,7.1))
    t=tree([sc.objects[KEY+'北端双扇玻门及上亮']],BASE[1])
    for x,uv,mid in ((.012,(260,63),(260,146)),(W-.012,(511,68),(511,149))):
        for z,u in ((2.683,uv),(2.139,mid)):
            q=h.hit(t,(x,hall.END1-.048,z),h.Y,.183,'North door')
            refs.append((73,768,BASE[1]@q,u,6.1))
    t=tree([sc.objects[KEY+'北门石台与坡道栏栅']],BASE[1])
    for a,b,uv in ((RAMP_TOP,0.,(352,167)),(RAMP_END,-RAMP_DROP,(286,172))):
        q=h.hit(t,(RAMP_X+W/2,a+hall.END1,b+1.2),-h.U,.24,'Near rail')
        refs.append((81,768,BASE[1]@q,uv,7.1))
    return h.pixels(sc,refs)
