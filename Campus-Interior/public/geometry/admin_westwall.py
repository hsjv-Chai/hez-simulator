# SPDX-License-Identifier: GPL-3.0-or-later
"""West wing below the administrative stair. Dimensions and positions in metres.

The 124 obliques constrain the north elevation and the west returns. Only
the visible eaves, opening positions and roof breaks are surveyed. Hidden
levels, back pitches and equipment depths are fitted. No change to 01.
"""
from mathutils import Vector
from kit import Shape, bpy, scene
from survey_parts import (clone, on_master, cut_components, cuboid, place,
                          beam, require, tree, transform, grain, colour)

KEY='J6·圆窗·'
AXIS=-115.50
FACE=62.10
BASE=10.19
FRAME=place(AXIS,FACE,BASE)
HALF=2.01
REVEAL=1.495
TOWER='圆窗楼梯间'
WING='行政西翼'
ROOF='西翼坡屋面及设备层'
WINDOW='铝合金窗组.224'
FORK=((TOWER,450,'北墙留洞'),(WING,712,'西翼留洞'),(ROOF,8994,'塔内剪裁坡檐'))
WEST=-117.44
BACK=52.13
NORTH_WALL=59.79710
POCKET=.220
LIGHTS=tuple((x,X,z,z+2.27) for x,X in ((-113.13,-111.47),(-107.54,-105.88))
             for z in (1.49,5.28,9.07))
SIDE=(-1.114,-.570)
REAR=(52.984,54.608)
SILL=.17
HEAD=3.26
# x and y in the stair basis for each height of the two north openings.
# The lower two flights are only visible outside in 31.
LOWER=((220,2.70,5.95),(222,6.53,9.78))
SIDE_SASH=((221,7.555),(223,11.355),(225,15.155))
SOURCES={220:208,221:128,222:208,223:120,225:112}
NOTE='124 西翼近景多视定位。西侧亮窗和北窗下层按外部可见分格，窗后为暗部，未开放下层。'


def window_no(i):
    return '铝合金窗组.'+str(i)


def finish(p):
    for k,s in {
            '窗边石':((.365,.339,.301),.527),
            '暗墙':((.034,.034,.031),.891),
            '阴影':((.064,.077,.069),.797),
            '半明':((.186,.196,.166),.517),
            '透影':((.159,.214,.217),.177,.186,.386),
            '浅铝':((.529,.533,.502),.254,.338),
            '密封':((.041,.04,.036),.423,.145),
            '铜扣':((.146,.125,.095),.443,.416),
            '石缝':((.226,.201,.167),.793),
            '檐板':((.511,.484,.431),.593),
            '灰顶':((.197,.177,.146),.73),
            '瓦0':((.101,.085,.068),.646),
            '瓦1':((.118,.101,.08),.675),
            '瓦2':((.132,.113,.093),.622),
            '瓦3':((.094,.08,.065),.723),
            '底瓦':((.085,.071,.057),.792),
            '脊灰':((.122,.118,.101),.524,.133),
            '盖灰':((.251,.224,.197),.612,.127),
            '护板':((.342,.309,.273),.595,.156),
            '机壳':((.465,.446,.421),.504,.125),
            '风管':((.279,.253,.237),.681,.382),
            '檐灰':((.368,.356,.329),.651),
            '防水':((.159,.151,.133),.797)}.items():
        p[k]=colour(KEY+k,*s)
    for k,d,z in (('窗边石',98.,.0014),('檐板',46.,.0013),('檐灰',29.,.0015),
                  ('防水',29.,.0016),('护板',58.,.00072),('灰顶',27.,.0034)):
        grain(p[k],d,z,.24)
    p['陶砖外']=bpy.data.materials.get('面砖·暖陶') or brick_fallback()
    return p


def brick_fallback():
    # The separate room library may not carry the campus brick textures.
    # Its return wall uses the same metre grid and a procedural bond.
    m=colour(KEY+'北墙面砖',(.405,.178,.104),.752)
    nodes=m.node_tree.nodes
    links=m.node_tree.links
    tex=nodes.new('ShaderNodeTexCoord')
    tile=nodes.new('ShaderNodeTexBrick')
    tile.offset=.5
    tile.offset_frequency=2
    for key,value in (('Color1',(.329,.156,.088,1.)),('Color2',(.501,.245,.16,1.)),
                      ('Mortar',(.329,.258,.217,1.)),('Scale',1.),('Mortar Size',.0024),
                      ('Mortar Smooth',.0009),('Brick Width',.235),('Row Height',.071)):
        tile.inputs[key].default_value=value
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.243
    bump.inputs['Distance'].default_value=.0012
    shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    links.new(tex.outputs['UV'],tile.inputs['Vector'])
    links.new(tile.outputs['Color'],shader.inputs['Base Color'])
    links.new(tile.outputs['Fac'],bump.inputs['Height'])
    links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    return m


def cladding_uv(ob,west=None):
    """The original masonry uses one metre of UV per metre of wall.

    Reproject only the moved components, leaving the eastern shell intact.
    The joint at the top opening uses this same world-space brick grid.
    """
    data=ob.data
    uv=data.uv_layers.active or data.uv_layers.new(name='UVMap')
    matrix=ob.matrix_world
    orientation=matrix.to_3x3().inverted().transposed()
    v=[matrix@r.co for r in data.vertices]
    for face in data.polygons:
        if west is not None and min(v[j].x for j in face.vertices)>west:
            continue
        normal=orientation@face.normal
        i=max(range(3),key=lambda j:abs(normal[j]))
        sign=1 if normal[i]>0 else -1
        for k,t in zip(face.loop_indices,face.vertices):
            x,y,z=v[t]
            uv.data[k].uv=((sign*y,z),(-sign*x,z),(x,sign*y))[i]
    data.update()
    return ob


def change(ob,move):
    mat=ob.matrix_world
    inv=mat.inverted()
    for k in ob.data.vertices:
        p=move(k.index,*(mat@k.co))
        if p is not None:
            k.co=inv@Vector(p)
    ob.data.update()


def tower_vertex(j,x,y,z):
    # Top of the old mesh also contains a detached eastern roof, 324..395.
    if j>=120:
        return None
    mid=-107.81088
    if j<8:
        x=AXIS+(HALF if x>mid else -HALF)
        y=FACE if y>56 else BACK
        z=15.81 if z>10 else .747
    else:
        # Keep gutter widths, flashing and coping reveals at their old size.
        x+=AXIS-mid+(1 if x>mid else -1)*(HALF-2.93735)
        y+=FACE-61.74915 if y>56 else BACK-52.12794
        if j<16:
            # Keep the membrane above the old brick lid and entirely
            # inside its parapet. No dark sliver below the stone cap.
            x=AXIS+(1.962 if x>AXIS else -1.962)
            y=FACE-.079 if y>56 else BACK+.077
            z-=.023
        elif j<80:
            # The actual parapet is almost a metre high.
            z=15.802+(.974/.471)*(z-15.837)
        else:
            z-=.038
    return x,y,z


def wing_vertex(j,x,y,z):
    if 8<=j<16 and x<-111.7:
        return WEST,y,z
    if 16<=j<24 and x<-113.1:
        return -117.60,y,z


def eave_vertex(j,x,y,z):
    # Keep the main roof and the lightwell. Only its western equipment
    # wall and gutter must sit under the now continuous west pitch.
    if ((6752<=j<6776 or 6792<=j<6848 or 6936<=j<6944) and x<-104.8):
        return x+1.888,y,z
    if 7096<=j<7216:
        # The west return of the three-storey stone band ends flush
        # with the tower, while the upper tile edge is recessed.
        i=(0 if j<7128 else 1 if j<7160 else 2 if j<7192 else
           3 if j<7200 else 4 if j<7208 else 5)
        if x<-110.:
            x+=(-5.496,-5.337,-5.29,-5.242,-5.228,-5.214)[i]
        if y>58.:
            y+=(.006,-.121,-.14,-.384,-.39,-.396)[i]
        if z>13.14:
            z=13.14+(z-13.14)*.69
        return x,y,z


def north_frame(g,p,a,b,back=False):
    """Four bays with two lower tracks, transoms and inset sliding leaves."""
    dx=REVEAL
    rail=b-.523
    low=a+1.079
    bars=(-dx,-dx/2,0.,dx/2,dx)
    q=('透影' if back else '透玻')
    def face(x0,x1,z0,z1,y,depth,m):
        cuboid(g,x0,y-depth/2,z0,x1,y+depth/2,z1,p[m])
    if back:
        face(-dx,dx,a-.002,b+.002,-.479,.018,'暗墙')
        # Recessed interior silhouettes are behind the glass.
        for s in (-1,1):
            face(dx*s-.052,dx*s+.052,a,b,-.30,.365,'半明')
        for j in range(8):
            x=-1.094+j*.275
            face(x,x+.014,a+.062,a+.883,-.341,.025,'护窗栏')
        for t in (.213,.433,.653,.883):
            face(-dx,dx,a+t,a+t+.023,-.345,.022,'护窗栏')
        face(-dx,dx,a-.02,a+.001,-.227,.459,'窗边石')
        face(-dx,dx,b-.001,b+.018,-.227,.459,'窗边石')
    for s in (-1,1):
        x=dx*s
        face(x-.017,x+.017,a,b,-.05,.101,'窗边石')
        face(x-.024,x+.024,a,b,-.116,.092,'浅铝')
    for z,d in ((a+.038,.076),(low,.149),(rail,.124),(b-.041,.082)):
        face(-dx,dx,z-d*.5,z+d*.5,-.102,.111,'浅铝')
        face(-dx,dx,z-d*.5+.008,z-d*.5+.018,-.043,.012,'密封')
    for j,x in enumerate(bars):
        w=.087 if j==2 else .026
        y=-.1 if j==2 else -.111
        xx=x if 0<j<4 else x+(.026 if j==0 else -.026)
        for c,d in ((a+.076,low-.0745),(low+.0745,rail-.062),(rail+.062,b-.082)):
            face(xx-w,xx+w,c,d,y,.117,'浅铝')
        if j==2:
            face(x-.009,x+.009,a+.048,b-.05,-.037,.014,'浅铝')
            face(x-.012,x+.012,a+.053,b-.058,-.162,.022,'密封')
    for j in range(4):
        l,r=bars[j],bars[j+1]
        lo=l+(.087 if j==2 else .052 if j==0 else .026)
        hi=r-(.087 if j==1 else .052 if j==3 else .026)
        for index,(c,d) in enumerate(((a+.076,low-.0745),(low+.0745,rail-.062),
                                      (rail+.062,b-.082))):
            slide=index==1
            y=(-.147 if j in (0,2) else -.093) if slide else -.109
            face(lo,hi,c,d,y,.009,q)
            for x in (lo+.004,hi-.004):
                face(x-.004,x+.004,c,d,y,.021,'密封')
            for z in (c+.004,d-.004):
                face(lo,hi,z-.004,z+.004,y,.021,'密封')
            if slide:
                side=1 if j%2 else -1
                x=(lo+hi)/2+side*.047
                face(x-.032,x+.032,c,d,y,.066,'浅铝')
                face(x-.003,x+.003,c,d,y-.039,.017,'密封')
                if not back:
                    face(x-.023,x+.023,c+.331,c+.482,y-.052,.019,'护窗栏')
                    g.rod((x,y-.059,c+.406),(x+.051*side,y-.095,c+.406),.011,p['铜扣'],12)
    for z in (low,rail):
        face(-dx+.015,dx-.015,z-.01,z+.012,-.182,.064,'窗框')
    face(-dx-.011,dx+.011,a-.042,a+.003,-.076,.279,'窗边石')
    face(-dx-.017,dx+.017,a-.052,a-.031,.042,.051,'盖灰')


def west_light(g,p,a,b,back=False):
    """The narrow window beyond the ceramic return is visible on two floors."""
    u,v=SIDE
    x=-HALF
    def pane(y,Y,z,Z,t,d,key):
        cuboid(g,x+t,y,z,x+t+d,Y,Z,p[key])
    if back:
        pane(u,v,a,b,.418,.02,'暗墙')
        for y in (u,v):
            pane(y-.018,y+.018,a,b,.051,.377,'半明')
    for y in (u,v):
        pane(y-.012,y+.012,a,b,-.002,.106,'窗边石')
    for y in (u+.019,v-.019):
        pane(y-.023,y+.023,a,b,.074,.098,'浅铝')
    for z in (a+.041,a+1.043,b-.523,b-.042):
        pane(u,v,z-.041,z+.041,.075,.098,'浅铝')
    for c,d in ((a+.082,a+1.002),(a+1.084,b-.564),(b-.482,b-.083)):
        pane(u+.043,v-.043,c,d,.132,.009,'透影' if back else '透玻')
        for y in (u+.048,v-.048):
            pane(y-.005,y+.005,c,d,.127,.022,'窗胶')
    for z in (a-.031,b+.018):
        pane(u-.014,v+.014,z-.025,z+.025,-.035,.303,'窗边石')
    # Projecting panels at the floor slabs, including cap and side seams.
    for c,d,t,w,m in ((b,b+.57,-.202,.207,'护板'),(b+.57,b+.602,-.215,.225,'檐灰')):
        pane(u-.073,v+.073,c,d,t,w,m)
    for y in (u+.051,v-.051):
        g.rod((x-.208,y,b+.404),(x-.191,y,b+.404),.014,p['铜扣'],10)


def lower(p,i,a,b):
    g=Shape()
    a-=BASE
    b-=BASE
    north_frame(g,p,a,b,True)
    west_light(g,p,a,b,True)
    # The panel between two openings has a recessed seam and a metal sill.
    for c,d in ((-REVEAL,-.78),(-.776,REVEAL)):
        cuboid(g,c,-.181,b,d,-.029,b+.578,p['护板'])
    cuboid(g,-REVEAL,-.041,b+.546,REVEAL,-.013,b+.586,p['檐灰'])
    cuboid(g,-.803,-.038,b,-.755,-.017,b+.546,p['盖灰'])
    if i==222:
        g.rod((-1.139,-.076,b+.323),(-1.139,.062,b+.323),.027,p['盖灰'],14)
    return g


def west_sash(p,i,head):
    """Separate vent above the sliding pair facing west."""
    g=Shape()
    top=head-BASE
    x=-HALF
    a,b=(q-FACE for q in REAR)
    def panel(Y,Z,y,z,t,d,m):
        cuboid(g,x+t,Y,Z,x+t+d,y,z,p[m])
    for c,d in ((top-2.066,top-.812),(top-.451,top)):
        panel(a,c,b,d,.466,.015,'阴影' if i==225 else '暗墙')
        for y in (a,b):
            panel(y-.016,c,y+.016,d,-.005,.49,'窗边石')
        for z in (c,d):
            panel(a,z-.017,b,z+.017,.008,.477,'窗边石')
        for z in (c+.024,d-.024):
            panel(a,z-.024,b,z+.024,.082,.098,'浅铝')
        panel(a-.022,c-.041,b+.022,c+.004,-.038,.192,'檐灰')
        for y in (a+.028,b-.028):
            panel(y-.028,c,y+.028,d,.082,.098,'浅铝')
        panel(a+.054,c+.05,b-.054,d-.05,.143,.009,'透影')
        if d==top:
            continue
        for y in (a+.223,(a+b)*.5-.066,(a+b)*.5+.032,b-.223):
            panel(y-.028,c+.048,y+.028,d-.048,.083,.101,'浅铝')
            panel(y-.031,c+.048,y-.028,d-.048,.084,.017,'窗胶')
        panel(a+.06,c+.061,a+.239,d-.061,.354,.023,'半明')
        panel(a+.157,c+.582,a+.173,c+.711,.077,.028,'护窗栏')
    panel(a,top-2.872,b,top-2.097,-.005,.024,'檐板')
    return g


def new_sash(ob,g):
    # Frame pattern, recess and height changed. Rebuild the private mesh
    # in the local space of its parent without altering 01's datablock.
    me=ob.data
    mat=ob.matrix_world.inverted()@FRAME
    me.clear_geometry()
    me.materials.clear()
    me.from_pydata([tuple(mat@Vector(v)) for v in g.verts],[],g.faces)
    for m in g.mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index',g.indices)
    me.polygons.foreach_set('use_smooth',g.smooth)
    require(not me.validate(verbose=False),'West window '+ob.name)
    me.update()
    ob['HZ2_依据']=NOTE


def fork(p,notch):
    changes={WINDOW:None}
    for name,count,label in FORK:
        ob=clone(name,KEY+label)
        require(len(ob.data.vertices)==count,'Source changed '+name)
        if name==TOWER:
            change(ob,tower_vertex)
            # Keeper 324..395 belongs to a different building volume.
            # The old frame, vertical pipe and isolated mast are absent
            # on the visible elevation and cap of this tower.
            cut_components(ob,(*range(120,324),*range(396,450)),count)
            notch(ob,(-REVEAL,-.121,2.70-BASE),(REVEAL,.142,5.603))
            notch(ob,(-2.13,SIDE[0],2.70-BASE),(-1.939,SIDE[1],HEAD))
            for _,head in SIDE_SASH:
                for c,d in ((head-2.066,head-.812),(head-.451,head)):
                    notch(ob,(-2.13,REAR[0]-FACE,c-BASE),(-1.935,REAR[1]-FACE,d-BASE))
        else:
            if name==WING:
                change(ob,wing_vertex)
            else:
                change(ob,eave_vertex)
                cut_components(ob,(*range(3206,3224),*range(3440,3458),
                                   *range(7216,count)),count)
            # Through-cut all western fascia layers, never the eastern
            # 4-storey block. The shared plinth stays continuous.
            notch(ob,(-2.71,BACK-FACE,.884-BASE),(HALF,.08,6.02))
            if name==WING:
                for x,X,z,Z in LIGHTS:
                    notch(ob,(x-AXIS,NORTH_WALL-FACE-.068,z-BASE),
                          (X-AXIS,NORTH_WALL-FACE+.068,Z-BASE))
        cladding_uv(ob,-106.32)
        changes[name]=ob
    for i,count in SOURCES.items():
        name=window_no(i)
        ob=clone(name,KEY+'塔窗·'+str(i))
        require(len(ob.data.vertices)==count,'West sash source '+name)
        if i%2:
            g=west_sash(p,i,dict(SIDE_SASH)[i])
        else:
            a,b=next((a,b)for j,a,b in LOWER if j==i)
            g=lower(p,i,a,b)
        new_sash(ob,g)
        changes[name]=ob
    return on_master(changes)


def pitch(g,p,point,length,sign,taper=False):
    """An eight-course pitch and rounded cover tiles.

    Across seven metres of the front eave there are 47-48 tile intervals
    in each of four independent projections. The side returns are fitted.
    """
    slope=1.795
    n=round(length/.147)
    step=length/n
    def solid(poly,skin,mat):
        if sign<0:
            poly=poly[::-1]
        g.shell([point(s,t,z-skin) for s,t,z in poly],[point(s,t,z) for s,t,z in poly],mat)
    solid([(0.,0.,-.003),(length,0.,-.003),(length,slope,slope-.003),
           (slope if taper else 0.,slope,slope-.003)],.083,p['底瓦'])
    for row in range(8):
        a=row*slope/8
        b=(row+1)*slope/8
        for j in range(n):
            s=j*step
            u=s+step
            if taper and u<=a+.012:
                continue
            t=min(b,u-.006) if taper else b
            s0=max(s,a) if taper else s
            s1=max(s,t) if taper else s
            # Thin raised tails cast separate shadows on the lower course.
            sol=[(s0+.001,a,a+.018),(u-.001,a,a+.018),
                 (u-.001,t,t+.003),(s1+.001,t,t+.003)]
            solid(sol,.019,p['瓦'+str((j*7+row+j//8)%4)])
            if not taper or s>b+.017:
                g.rod(point(s+.007,a,a+.021),point(s+.007,b,b+.012),
                      .016,p['脊灰'],8,.013)
    for t,r in ((0.,.033),(slope,.053)):
        g.rod(point(t if taper else 0.,t,t),point(length,t,t),r,p['脊灰'],12)
    if taper:
        g.rod(point(0.,0.,.021),point(slope,slope,slope+.021),.053,p['脊灰'],12)


def upper_pitch(add,p):
    # The 01 roof ends on two triangular west facets separated by an
    # exposed equipment wall. 124 shows a single continuous tile slope.
    # Interpolate the two surviving hip edges, maintaining pitch and UV.
    x,X=-105.763031,-103.862473
    a,b=48.69273,56.23636
    z,Z=17.731159,19.666739
    h=X-x
    q=Shape()
    top=[(x,b,z),(x,a,z),(X,a-h,Z),(X,b+h,Z)]
    mat=bpy.data.materials.get('挂瓦·青灰') or p['底瓦']
    q.shell([(u,v,w-.079)for u,v,w in top],top,mat)
    ob=add('四层西坡合瓦',q,'西向连续瓦坡有航拍可复核。沿现有两端瓦顶及山墙合拢，中庭设备面仅收回西缘。')
    uv=ob.data.uv_layers.new(name='UVMap')
    for k,loop in enumerate(ob.data.loops):
        u,v,w=ob.matrix_world@ob.data.vertices[loop.vertex_index].co
        uv.data[k].uv=(-v,.70062268*u+.71353209*w)
    g=Shape()
    for j in range(-8,43):
        y=a+(j+.5)*.2242
        dx=max(0.,a-y,y-b)
        if dx<h-.025:
            beam(g,(x+dx,y,z+dx*(Z-z)/h+.008),(X,y,Z+.008),
                 .029,.036,p['脊灰'],(0,1,0))
    cuboid(g,x,a-.02,17.586,X,b+.02,17.734,p['脊灰'])
    cuboid(g,X-.094,a,17.711,X+.075,b,Z-.067,p['盖灰'])
    g.rod((X,a-h,Z),(X,b+h,Z),.065,p['脊灰'],16)
    add('四层西缘瓦脊和滴水',g,'檐口间隙及转折按存留的两片瓦面拟合。')


def weather(st,p):
    # 31 only. Work in survey coordinates until the study is attached.
    if not st.full:
        return
    def add(label,g,note=NOTE):
        return st.add('西翼修订',label,transform(g,FRAME.inverted()),master=True,note=note)
    upper_pitch(add,p)
    g=Shape()
    # Maintain a full clear opening. admin_glazing supplies the infill.
    y,Y=NORTH_WALL-POCKET,NORTH_WALL-.0007
    for x,X,z,Z in LIGHTS:
        for t in (x-.016,X):
            cuboid(g,t,y,z,t+.016,Y,Z,p['窗边石'])
        for t in (z-.016,Z):
            cuboid(g,x-.016,y,t,X+.016,Y,t+.016,p['窗边石'])
    add('低翼六樘窗洞侧壁',g,'窗洞净宽 1.66 m，高 2.27 m，按可见外框位置配空。凹入 0.22 m 为拟合。')
    g=Shape()
    east=-105.538
    west=-117.285
    south=45.451
    north=59.565
    near=AXIS+HALF
    r=1.795
    h=13.655
    deck=15.397
    pitch(g,p,lambda s,t,z:(near+s,north-t,h+z),east-near,-1)
    pitch(g,p,lambda s,t,z:(west+s,south+t,h+z),east-west,1,True)
    pitch(g,p,lambda s,t,z:(west+t,south+s,h+z),BACK-south,-1,True)
    for x,y,X,Y in ((near,south+r,east,north-r),(west+r,south+r,near,BACK)):
        cuboid(g,x,y,13.599,X,Y,deck-.024,p['灰顶'])
        cuboid(g,x,y,deck-.024,X,Y,deck,p['防水'])
    # Opaque closing surfaces below the slopes meet the fascia behind the gutter.
    for x,y,X,Y in ((near,north-r+.035,east,north),(west,south,east,south+r-.035),
                    (west,south+r-.035,west+r-.035,BACK)):
        cuboid(g,x,y,13.603,X,Y,13.648,p['底瓦'])
    cuboid(g,near,59.495,h-.211,east,59.581,h-.002,p['脊灰'])
    cuboid(g,west,south-.016,h-.211,east,south+.026,h-.002,p['脊灰'])
    cuboid(g,west-.017,south,h-.211,west+.026,BACK,h-.002,p['脊灰'])
    add('三层北坡筒瓦和平台',g,
        '北坡瓦距与轮廓据四角复观，南坡及西侧回折仅按可见屋面和旧外沿补齐。')
    g=Shape()
    # Two long low units on a raised rack. Only the exposed edges are fitted.
    for j in range(2):
        x=-108.65-j*1.154
        for y in (53.126,55.754):
            cuboid(g,x-.481,y-.058,deck,x+.481,y+.058,deck+.187,p['盖灰'])
        cuboid(g,x-.529,52.923,deck+.169,x+.529,55.981,deck+.242,p['脊灰'])
        for u in range(3):
            y=53.022+u*.969
            cuboid(g,x-.497,y,deck+.242,x+.497,y+.958,deck+.269,p['盖灰'])
            g.rod((x,y+.48,deck+.269),(x,y+.48,deck+.28),.387,p['风管'],36)
            for dx in (-.421,.421):
                g.box(x+dx,y+.48,deck+.272,.014,.947,.014,p['机壳'])
    x,y=-105.931,57.311
    g.rod((x,y,deck),(x,y,16.382),.094,p['风管'],20)
    g.rod((x,y,16.307),(x,y,16.411),.109,p['盖灰'],20)
    g.rod((x,y,16.41),(x+.135,y,16.411),.065,p['风管'],20)
    g.rod((x+.135,y,16.411),(east,y,16.411),.041,p['风管'],16)
    for x,t in ((-106.563,.135),(-109.577,.156),(-110.197,.13)):
        g.rod((x,57.663,deck),(x,57.663,deck+t),.04,p['机壳'],12)
        g.rod((x,57.663,deck+t),(x,57.663,deck+t+.045),.048,p['檐灰'],12)
    add('三层檐后设备和通气管',g,
        '通气管和近侧低矮设备据露出轮廓，台架高度及背面为估计。')
    # The tiled fascia masks only the return's narrow joints. The newly
    # exposed brick wall east of the tower remains available for openings.
    g=Shape()
    for j in range(8):
        x=near+(east-near)*j/8.
        X=near+(east-near)*(j+1)/8.
        for a,b in ((12.722,12.944),(12.953,13.028)):
            cuboid(g,x+.004,59.809,a,X-.004,59.914,b,p['檐板'])
    # Stone plinth below the projecting tower. The courtyard is farther south.
    cuboid(g,AXIS-HALF-.031,60.192,.012,near+.031,FACE+.031,.804,p['檐灰'])
    cuboid(g,AXIS-HALF-.041,60.222,.788,near+.041,FACE+.041,.866,p['护板'])
    add('北墙低翼腰板和塔基',g)


def coping(st,p):
    # Tile joints follow two horizontal seams observable on both elevations.
    g=Shape()
    side=HALF+.053
    foot=BACK-FACE-.073
    for i in range(4):
        x=-side+i*side*.5
        X=x+side*.5
        for z,Z in ((5.622,5.865),(5.873,6.348)):
            cuboid(g,x+.004,.068,z,X-.004,.091,Z,p['檐板'])
    for s in (-1,1):
        for j in range(10):
            y=foot+j*(.074-foot)/10
            Y=y+(.074-foot)/10
            for z,Z in ((5.622,5.865),(5.873,6.348)):
                g.box(s*(side+.005),(y+Y)/2,(z+Z)/2,.026,Y-y-.008,Z-z,p['檐板'])
    # The existing coping is kept as backing in the full walk-through.
    cap=side+.058
    cuboid(g,-cap,-.168,6.351,cap,.129,6.619,p['盖灰'])
    cuboid(g,-cap,foot-.054,6.351,cap,foot+.149,6.619,p['盖灰'])
    for s in (-1,1):
        g.box(s*(cap-.141),(foot-.019)*.5,6.485,.282,-foot-.317,.268,p['盖灰'])
        g.box(s*(cap-.141),(foot+.063)*.5,6.619,.266,.108-foot,.003,p['灰顶'])
    st.add('围合','塔顶分缝檐板',g)
    # An independent study carries only the coping backing visible from its
    # exterior camera. The main walk retains the original weathering layers.
    g=Shape()
    cuboid(g,-side,foot,5.566,side,.07,5.621,p['防水'])
    for s in (-1,1):
        g.box(s*(side-.119),(foot+.07)/2,6.017,.235,.07-foot,.842,p['檐灰'])
    cuboid(g,-side,-.161,5.619,side,.069,6.413,p['檐灰'])
    cuboid(g,-side,foot,5.619,side,foot+.166,6.413,p['檐灰'])
    st.add('局部封边','圆窗塔局部顶板',g,local=True)


def verify(sc):
    original=scene('01')
    ref=[(n,m,KEY+k) for n,m,k in FORK]
    ref.extend((window_no(i),size,KEY+'塔窗·'+str(i))for i,size in SOURCES.items())
    require(WINDOW in original.objects and WINDOW not in sc.objects,'Superseded upper window')
    for n,m,target in ref:
        require(n in original.objects and n not in sc.objects and target in sc.objects,n+' branch')
        a=original.objects[n]
        b=sc.objects[target]
        require(len(a.data.vertices)==m and a.data!=b.data and b.get('HZ2_基准')==n,n+' source')
    # Probe only the edited return so installed window backs remain legal.
    cut=tree([sc.objects[KEY+'西翼留洞']],FRAME)
    walls=tree([sc.objects[KEY+'低翼六樘窗洞侧壁']],FRAME)
    y=NORTH_WALL-FACE
    for x,X,z,Z in LIGHTS:
        a,b=x-AXIS,X-AXIS
        low,high=z-BASE,Z-BASE
        mid=(a+b)/2
        h=(low+high)/2
        for t in (a+.007,mid,b-.007):
            for w in (low+.007,h,high-.007):
                require(cut.ray_cast((t,y+.07,w),(0,-1,0),.355)[0] is None,'Wing reveal')
        for t,w in ((a-.03,h),(b+.03,h),(mid,low-.03),(mid,high+.03)):
            f=cut.ray_cast((t,y+.07,w),(0,-1,0),.1)[0]
            require(f is not None and abs(f.y-y)<.0003,'Wing pier')
        for t in (.011,POCKET-.011):
            for axis,dist in (((1,0,0),.83),((-1,0,0),.83),((0,0,1),1.135),((0,0,-1),1.135)):
                f=walls.ray_cast((mid,y-t,h),axis,1.21)
                require(f[0] is not None and abs(f[3]-dist)<.0003,'Wing clear opening')
    shell=tree([sc.objects[KEY+'北墙留洞']],FRAME)
    for sign in (-1,1):
        r=shell.ray_cast((sign*2.35,-1.81,2.2),(-sign,0,0),.5)[0]
        require(r is not None and abs(r.x-sign*HALF)<.0003,'Tower position')
    for side in (-1,1):
        r=shell.ray_cast((side*1.806,.16,4.38),(0,-1,0),.4)[0]
        require(r is not None and abs(r.y)<.0003,'North brick position')
    for i,_,z in LOWER:
        ob=sc.objects[KEY+'塔窗·'+str(i)]
        front=tree([ob],FRAME)
        r=front.ray_cast((.356,.11,z-BASE-.06),(0,-1,0),.45)[0]
        require(r is not None and -.24<r.y<.018,'Lower window head')
    return dict(wing_openings=len(LIGHTS),wing_reveal_m=POCKET,tower_width_m=2*HALF)
