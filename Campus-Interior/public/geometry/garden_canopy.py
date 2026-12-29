# SPDX-License-Identifier: GPL-3.0-or-later
"""A separate measured-in-proportion detail of the fourth floor southwest loggia."""
from math import pi,tau,cos,sin
from random import Random
from mathutils import Vector,Matrix
from kit import Shape,activate,scene,bpy
from survey_parts import Study,colour,grain,cuboid,beam,ball,tree,check_views,require

KEY='J6·花园·'
FRAME=Matrix.Identity(4)
NOTE=('行政楼四楼西南角小花园，向西北仰看。门楣、木饰面、卷帘和玻璃分格依照片。'
      '周边地坪、门内进深和屋顶边线为局部示意，暂不拆整校坡屋顶。')
VIEWS=(
    ('西北仰看',1,(1.909,-2.373,1.309),(.256,-.251,2.845),21.3),
    ('门口回廊',11,(-1.912,-2.728,1.385),(.142,-.099,1.945),18.3),
    ('木柱卷帘',21,(1.417,-.984,2.209),(.718,-.114,3.225),31.),
    ('采光顶接头',31,(-.269,-2.441,2.31),(-.787,-1.72,3.691),33.),
    ('门内朝外',41,(-.697,1.201,1.425),(.568,-1.369,2.277),15.6),
    ('玻璃顶局部',51,(4.479,-6.378,5.832),(-.035,-.435,1.775),28.))
X=(-2.81,-1.64,-.47,.7,1.87,3.04)
Y=(-3.19,-1.643,-.096)

def palette():
    params={
        '石缝':((.383,.34,.292),.89),'铝白':((.708,.696,.645),.388,.26),
        '晶玻':((.643,.831,.869),.233,.117,.239),'封条':((.086,.079,.071),.489),
        '紧固':((.294,.278,.258),.273,.742),'漆梁':((.115,.042,.021),.452),
        '米墙':((.78,.767,.7),.819),'白釉':((.692,.723,.688),.29),
        '地砖':((.492,.439,.376),.579),'墨边':((.048,.044,.039),.348),
        '柜':((.444,.471,.485),.493,.289),'红漆':((.295,.021,.013),.363),
        '柜玻璃':((.141,.179,.182),.391,.29,.558),'细索':((.236,.096,.041),.579),
        '卷尾':((.488,.361,.251),.759),'陶土':((.257,.101,.053),.776),
        '鲜叶':((.071,.206,.019),.601),'浅叶':((.153,.306,.038),.651),
        '深叶':((.028,.119,.023),.746),'培土':((.064,.037,.024),.856)}
    p={k:colour(KEY+k,*v) for k,v in params.items()}
    for i,f in enumerate((.729,.846,.936,1.,1.06,1.163)):
        p[i]=colour(KEY+'陶条'+str(i),(.533*f,.182*f,.089*f),.78)
        grain(p[i],49,.00087,.153)
        p['木'+str(i)]=colour(KEY+'木'+str(i),(.219*f,.073*f,.029*f),.412)
        grain(p['木'+str(i)],23,.00087,.448,(1.153,.988,.077))
        p['帘'+str(i)]=colour(KEY+'帘'+str(i),(.348*f,.143*f,.052*f),.691)
    grain(p['漆梁'],12,.00081,.43,(.091,1.,1.319))
    grain(p['晶玻'],71,.000068,.078)
    grain(p['地砖'],69,.00123,.205)
    return p

def wall(st,p):
    g=Shape()
    # A continuous tiled apron, stopping at the edge of this study.
    cuboid(g,-2.96,-3.312,-.134,3.2,1.824,-.012,p['石缝'])
    for i in range(10):
        for j in range(8):
            g.box(-2.652+i*.616,-2.991+j*.642,-.006,.613,.639,.012,p['地砖'])
    st.add('地面','局部铺面',g)
    g=Shape()
    rng=Random(601)
    a,b=-1.207,.569
    for x,u,z in ((-2.93,a,0.),(a,b,2.266),(b,2.991,0.)):
        cuboid(g,x,.006,z,u,.257,3.454,p['石缝'])
        for j in range(round(z/.0708),49):
            t=x
            while t<u-.001:
                T=min(t+(.126 if abs(x-t)<.001 and j%2 else .253),u)
                if T-t>.005:
                    g.box((t+T)/2,.001,.0354+j*.0708,T-t-.004,.022,.0668,p[rng.randrange(6)])
                t=T
    for i in range(32):
        g.box(a+.005,.127,.0354+i*.0708,.027,.248,.067,p[rng.randrange(6)])
        g.box(b-.005,.127,.0354+i*.0708,.027,.248,.067,p[rng.randrange(6)])
    for x in (a+.041,b-.041):
        g.box(x,.216,1.12,.08,.121,2.246,p['米墙'])
    g.box((a+b)/2,.216,2.234,b-a,.122,.061,p['米墙'])
    st.add('墙体','错缝红砖及门洞',g)
    g=Shape()
    cuboid(g,-2.91,.261,2.537,2.959,1.86,2.655,p['米墙'])
    cuboid(g,-2.94,1.801,0,3.042,1.927,2.653,p['米墙'])
    for y in (.284,1.783):
        if y>1:
            g.box(.05,y,.586,5.819,.033,1.172,p['白釉'])
        for x,u in ([(-2.92,2.986)] if y>1 else [(-2.916,a),(b,2.987)]):
            g.box((x+u)/2,y,1.185,u-x,.054,.029,p['墨边'])
            g.box((x+u)/2,y,.048,u-x,.055,.096,p['墨边'])
    for x in (a,b):
        g.box(x,.239,.589,.109,.094,1.169,p['白釉'])
        g.box(x,.239,1.187,.112,.098,.031,p['墨边'])
    g.box(-1.399,1.718,1.084,.67,.116,1.076,p['柜'])
    g.box(-1.399,1.639,1.084,.581,.034,.982,p['红漆'])
    g.box(-1.399,1.609,1.084,.568,.021,.958,p['柜玻璃'])
    g.box(-1.163,1.586,1.189,.027,.037,.153,p['紧固'])
    st.add('墙体','室内短墙和嵌柜',g)
    g=Shape()
    # Only the short eave visible through the glass, with no inferred roof ridge.
    cuboid(g,-2.941,1.632,2.656,2.974,1.927,4.731,p['米墙'])
    cuboid(g,-2.938,1.281,4.592,2.993,1.975,4.713,p['铝白'])
    cuboid(g,-2.94,1.258,4.711,2.995,1.976,4.773,p['紧固'])
    cuboid(g,-2.926,.031,2.619,2.984,1.923,2.674,p['米墙'])
    st.add('墙体','透过玻璃的浅色檐边',g,note='仅标出照片透过玻璃可见的上部檐边，高度待量。')

def height(y):
    return 3.597+y*.069

def cover(st,p):
    g=Shape()
    for x in (-2.826,.781,3.043):
        g.box(x,-.117,1.673,.253,.193,3.347,p['漆梁'])
        for i in range(3):
            g.box(x+(i-1)*.086,-.227,1.674,.083,.026,3.348,p['木'+str((i*2+2)%6)])
            for z in (.186,1.383,2.766,3.155):
                g.rod((x+(i-1)*.086,-.245,z),(x+(i-1)*.086,-.237,z),.004,p['紧固'],8)
        for s in (-1,1):
            g.box(x+s*.137,-.111,1.671,.021,.202,3.342,p['木3'])
        g.box(x,-.113,.034,.314,.262,.068,p['墨边'])
    g.box(.092,-.118,3.352,6.131,.227,.217,p['漆梁'])
    for x in (-2.813,3.039):
        g.box(x,-3.191,1.663,.086,.084,3.326,p['铝白'])
    st.add('木作','木包柱与檐口',g)
    g=Shape()
    for x in X:
        beam(g,(x,Y[0]-.07,height(Y[0])),(x,.024,height(.024)),
             .065,.114,p['铝白'],(1,0,0))
        beam(g,(x,Y[0],height(Y[0])-.055),(x,.021,height(.021)-.055),
             .023,.005,p['封条'],(1,0,0))
    for y in Y:
        g.box(.117,y,height(y)-.009,5.973,.057,.095,p['铝白'])
        g.box(.117,y,height(y)+.048,5.939,.029,.018,p['封条'])
    for x in (-1.64,.7,1.87):
        for dx in (-.021,.021):
            beam(g,(x+dx,Y[0],height(Y[0])-.069),(x+dx,.021,height(.021)-.069),
                 .009,.029,p['铝白'],(1,0,0))
    st.add('采光顶','方管和密封槽',g)
    g=Shape()
    panel=Shape()
    for x,X1 in zip(X,X[1:]):
        for y,Y1 in zip(Y,Y[1:]):
            beam(panel,((x+X1)/2,y+.007,height(y+.007)+.074),
                       ((x+X1)/2,Y1-.007,height(Y1-.007)+.074),
                       (X1-x)-.013,.019,p['晶玻'],(1,0,0))
            for a,dx in ((x,1),(X1,-1)):
                for b,dy in ((y,1),(Y1,-1)):
                    u,v=a+dx*.054,b+dy*.051
                    z=height(v)+.063
                    g.rod((a,b,height(b)-.039),(u,v,z-.065),.009,p['紧固'],10)
                    g.rod((u,v,z-.066),(u,v,z),.009,p['紧固'],10)
                    for k in (-.018,-.029,.027):
                        g.rod((u,v,z+k),(u,v,z+k+.009),.024,p['紧固'],16)
                    g.rod((u,v,z-.009),(u,v,z+.003),.027,p['封条'],16)
    st.add('采光顶','十片微坡夹胶玻璃',panel,note='按照片近处板缝比例排成两进五跨，边界和总格数待核。')
    st.add('采光顶','玻璃角码与驳接件',g)

def shades(st,p):
    # Rolled bamboo blinds. A short woven curtain turns around each batten.
    rng=Random(6082)
    for id_,(a,b) in enumerate(((-2.752,-1.067),(-1.029,.707),(.756,2.951))):
        g=Shape()
        y=-.337
        z=3.202+(.027 if id_==1 else .0)
        g.rod((a,y,z),(b,y,z),.072,p['卷尾'],32)
        for j in range(33):
            q=j*tau/33
            v=y+.072*cos(q)
            h=z+.072*sin(q)
            g.rod((a+.006,v,h),(b-.006,v,h),.0066,p['帘'+str(rng.randrange(6))],6)
        for j in range(19):
            g.box((a+b)*.5,y-.072,z+.014+j*.0124,b-a,.009,.0119,p['帘'+str(rng.randrange(6))])
        for end in (a,b):
            g.box(end,-.304,z+.158,.027,.187,.049,p['铝白'])
            g.box(end,y,z+.078,.021,.031,.172,p['卷尾'])
        for j in range(20):
            u=a+(b-a)*(j+.5)/20
            g.box(u,y-.079,z+.129,.004,.003,.249,p['细索'])
        for u in (a+.162,b-.162):
            for i in range(16):
                q=tau*i/16
                Q=q+tau/16
                g.rod((u,y+.079*cos(q),z+.079*sin(q)),
                      (u,y+.079*cos(Q),z+.079*sin(Q)),.0038,p['细索'],5)
        st.add('卷帘','竹卷帘 '+str(id_+1),g)

def edge(st,p):
    # The plant is a scale reference at the edge of the crop.
    rng=Random(680)
    g=Shape()
    for x,y,r in ((-2.384,-.603,.218),(-1.928,-.488,.149),(2.543,-.741,.178)):
        g.rod((x,y,0),(x,y,1.618*r),r*.721,p['陶土'],18,r)
        g.rod((x,y,1.473*r),(x,y,1.663*r),r*1.087,p['陶土'],18)
        g.rod((x,y,1.661*r),(x,y,1.679*r),r*.965,p['培土'],18)
        for j in range(27):
            q=rng.uniform(0,tau)
            a=Vector((x,y,r*1.647))
            f=Vector((cos(q),sin(q),0))
            v=Vector((-sin(q),cos(q),.019))
            h=rng.uniform(1.04,3.71)*r
            d=rng.uniform(.61,1.59)*r
            b=a+f*d*.214+Vector((0,0,h*.421))
            c=a+f*d*.683+Vector((0,0,h))
            e=c+f*d*.538-Vector((0,0,rng.uniform(.06,.278)))
            g.rod(a,b,.0041,p['深叶'],6)
            w=r*rng.uniform(.109,.24)
            g.solid([b,b.lerp(c,.56)-v*w,c,c+v*w,e,c-v*w,b.lerp(c,.56)+v*w],
                    [(0,1,2),(0,2,6),(1,5,2),(2,5,4),(2,4,3),(2,3,6)],
                    rng.choice((p['深叶'],p['鲜叶'],p['浅叶'])))
    st.add('地面','门侧局部绿叶',g,note='照片底部可见叶尖，盆位为示意。')

def apply(full):
    st=Study('47  行政楼 · 四楼玻璃顶花园',KEY,FRAME,False,NOTE)
    p=palette()
    wall(st,p)
    cover(st,p)
    shades(st,p)
    edge(st,p)
    for label,f,eye,target,lens in VIEWS:
        st.view(label,f,eye,target,lens)
    info=st.record()
    info['checks']=verify(full)
    return info

def verify(full):
    orig=bpy.context.scene
    try:
        sc=activate('47')
        check_views(sc,KEY,[f[1] for f in VIEWS])
        if full:
            require(not any(o.name.startswith(KEY) for o in scene('31').objects),'Unlocated roof')
        panels=tree([sc.objects[KEY+'十片微坡夹胶玻璃']],FRAME)
        joints=tree([sc.objects[KEY+'玻璃角码与驳接件']],FRAME)
        count=fixings=0
        for x,u in zip(X,X[1:]):
            for y,v in zip(Y,Y[1:]):
                a,b=(x+u)*.5,(y+v)*.5
                hit=panels.ray_cast((a,b,3.),(0,0,1),.8)[0]
                require(hit and abs(hit.z-height(b)-.0645)<.001,'Glazing height')
                count+=1
                for xx in (x+.054,u-.054):
                    for yy in (y+.051,v-.051):
                        require(joints.ray_cast((xx,yy,3.),(0,0,1),.8)[0],'Missing fixing')
                        fixings+=1
        bvh=tree(sc.objects,FRAME)
        tests=0
        for i in range(39):
            y=-2.987+.115*i
            for j in range(11):
                pt=(-.846+j*.108,y,.019)
                require(bvh.ray_cast(pt,(0,0,-1),.037)[0] is not None,'Porch deck')
                require(bvh.ray_cast(pt,(0,0,1),2.084)[0] is None,'Porch opening')
                tests+=1
        return dict(panes=count,fixings=fixings,passage_probes=tests)
    finally:
        bpy.context.window.scene=orig
