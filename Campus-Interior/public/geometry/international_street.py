# SPDX-License-Identifier: GPL-3.0-or-later
"""The staggered classroom fronts and translucent stair lantern facing the blue lane."""
from kit import Shape
from survey_parts import cuboid
from international_parts import Face, E, frame, doors, partition, gallery_wall, mat, masonry, glazing
from international_wings import END, ELBOW, LEVELS, glazed_bay, coping, rainpipe

OUTER='东沿·教室与楼梯'
BAY='东沿·白框玻璃厅'
CORNER=-142.632
LINE=-155.84
FRONT=50.156
INNER=68.54
REAR=92.468
FAR=110.87
TIP=-141.01
HALL_BACK=-164.937
ROOF=14.69


def vents(g,f,m,u,holes,zs=(5.278,9.176,13.075),w=.407):
    for z in zs:
        for x in (u-.292,u+.292):
            for h in (z,z+.51):
                rec=(x-w*.5,x+w*.5,h,h+.379)
                holes.append(rec)
                frame(g,f,m,rec,1,d=-.179,rim=.029)
                f.slab(g,rec[0],rec[1],-.296,-.326,h,h+.379,m.shadow)


def bars(g,f,m,x,w,holes,*,z=1.17,Z=2.788,wide=False,cols=2):
    base=mat('米黄多色砖',(.612,.455,.289),.69)
    tile=masonry('米黄金砂踢面',(.738,.574,.356),(.293,.174,.102),(.692,.594,.446),.204,.066)
    left=x-w/2
    right=x+w/2
    ext=.37 if wide else .018
    holes.append((left-ext,right+ext,.12,Z+.044))
    f.slab(g,left-ext,right+ext,-.018,-.272,.12,z,tile)
    f.slab(g,left-ext,right+ext,-.024,-.263,Z,Z+.049,base)
    if wide:
        for sign in (-1,1):
            f.box(g,x+sign*(w+ext)*.5,-.14,(z+Z)/2,ext,.24,Z-z,tile)
    partition(g,f,m,(left,right,z,Z),cols,(),grille=True,opaque=True)


def squares(g,f,m,holes,centres,w=1.732,*,first=4.294,pitch=3.878,H=1.764,high=3):
    for j,centre in enumerate(centres):
        for i in range(high):
            z=first+pitch*i
            rec=centre-w/2,centre+w/2,z,z+H
            holes.append(rec)
            # Ash green mullions, low opening transom, grey blinds at different heights.
            blind=(0,.86,.945,.54,0,.312,0)[(3*j+i+i*j)%7]
            partition(g,f,m,rec,2,(z+H*.305,),blind=blind,opaque=True)
            f.box(g,centre,-.127,z+.011,w+.064,.299,.042,m.silver)


def return_lights(g,f,m,holes,x,w=1.87):
    for h in (1.525,5.253,8.994,12.753):
        a,b=x-w/2,x+w/2
        holes.append((a,b,h,h+2.861))
        f.slab(g,a,b,-.021,-.28,h,h+.696,m.cream)
        rect=a,b,h+.677,h+2.906
        frame(g,f,m,rect,2,(h+1.339,h+2.432),rim=.036)
        f.slab(g,a,b,-.369,-.511,h+.677,h+2.908,m.back)
        f.box(g,x,-.041,h+.71,w+.029,.215,.052,m.band)


def east_portico(st,m,a,b,side):
    """Proud white bay, open underside and a set-back double door. side is the mirrored end."""
    g,s,k=Shape(),Shape(),Shape()
    f=Face('E',TIP)
    pocket=CORNER-1.49
    door=Face('E',pocket)
    x=(a+b)*.5
    holes=[(x-.909,x+.909,.159,2.56)]
    door.infill(g,a,b,.044,3.284,holes,m.cream)
    doors(s,door,m,*holes[0],style='panel',metal=m.teal)
    door.slab(g,x-.909,x+.909,-.205,-.241,.151,2.592,m.iron)
    for sign in (-1,1):
        u=x+sign*.419
        door.box(g,u,-.076,.453,.679,.035,.472,m.teal)
    cuboid(g,pocket,a,.056,TIP+.469,b,.166,m.ground)
    for u in (a+.092,b-.099):
        f.box(g,u,(pocket-TIP)*.5,1.649,.212,TIP-pocket,3.093,m.dark)
    # The west side is part of the stair tower. Side returns overhang the granite plinth.
    for i,z in enumerate((3.185,7.103,11.021)):
        lo=z+.779
        hi=z+3.821
        if i==2:
            hi=14.856
        f.slab(g,a,b,.061,-(TIP-pocket+.243),z-.039,lo,m.cream)
        u=b-2.289 if side<0 else a+2.289
        f.slab(g,u-.243,u+.239,.057,-.374,z+.121,hi,m.cream)
        for p,q in ((a,u-.235),(u+.235,b)):
            glazed_bay(s,f,m,p,q,lo,hi,max(2,round((q-p)/1.38)))
            f.box(s,(p+q)*.5,-.041,lo+1.069,q-p,.071,.045,m.green)
        for face in (Face('S',a),Face('N',b)):
            face.slab(g,CORNER,TIP,.056,-.26,z-.036,lo+.341,m.cream)
            glazed_bay(s,face,m,CORNER,TIP,lo+.341,hi,2)
    f.slab(g,a-.031,b+.043,.067,-(TIP-pocket+.168),14.809,15.485,m.cream)
    f.slab(g,a-.058,b+.073,.112,-(TIP-pocket+.211),15.483,15.539,m.band)
    f.slab(g,a,b,pocket-TIP,pocket-TIP-.219,3.284,14.867,m.back)
    f.slab(k,a,b,-.338,-.344,14.474,14.829,m.blind)
    rainpipe(k,Face('E',CORNER),m,a-.126,.102,15.225)
    key='南' if side<0 else '北'
    st.add(BAY,key+'厅悬挑白梁及门洞',g)
    st.add(BAY,key+'厅三面玻璃与绿框门',s)
    st.add(BAY,key+'厅遮光帘和落水',k)


def south_end(st,m):
    g,k,s=Shape(),Shape(),Shape()
    f=Face('S',FRONT)
    holes=[]
    centres=(-153.89,-150.79,-147.682,-144.581)
    for u in centres:
        bars(k,f,m,u,1.833,holes)
    squares(k,f,m,holes,centres,1.84,first=4.365,H=1.833)
    gallery_wall(g,f,m,ELBOW,CORNER,.046,ROOF,holes)
    coping(g,m,f,ELBOW,CORNER,14.633,15.567)
    # Little four-light groups are present on both sides, at a different level from the broad windows.
    for face,x,stop in ((Face('W',ELBOW),51.226,55.959),(Face('E',CORNER),51.291,56.203)):
        holes=[]
        vents(k,face,m,x,holes)
        if face.sign>0:
            bars(k,face,m,53.462,3.695,holes,cols=3)
        gallery_wall(g,face,m,FRONT+.282,stop,.051,ROOF,holes)
        coping(g,m,face,FRONT+.245,stop)
    f=Face('E',CORNER)
    holes=[]
    for z in (1.941,3.785,5.641,7.494,9.352,11.206,13.059):
        rect=(66.174,66.742,z,z+1.226)
        holes.append(rect)
        partition(k,f,m,rect,1,(z+.561,),opaque=True)
    gallery_wall(g,f,m,65.122,INNER,.035,ROOF,holes)
    coping(g,m,f,65.127,INNER)
    f=Face('N',INNER)
    holes=[]
    for x in (-153.911,-148.506):
        bars(k,f,m,x,3.296,holes,wide=True,cols=4)
    squares(k,f,m,holes,(-154.225,-151.522,-148.792,-146.075),1.593,
            first=4.168,H=1.657,pitch=3.761)
    return_lights(k,f,m,holes,-143.904,1.892)
    gallery_wall(g,f,m,LINE,CORNER-.278,.04,ROOF,holes)
    coping(g,m,f,LINE,CORNER-.233)
    # Preserve roof plant. Support it at the recorded level and retain a short stair head behind the front.
    for z in (3.314,7.18,11.071,14.669):
        cuboid(s,ELBOW+.065,FRONT+.048,z-.187,CORNER-.043,INNER-.042,z,m.back if z<14 else m.asphalt)
    cuboid(s,ELBOW+.319,56.16,3.25,ELBOW+.51,60.477,14.624,m.back)
    for u in (-154.076,-150.916):
        cuboid(s,u-.43,67.784,14.646,u+.408,68.904,14.686,m.silver)
    cuboid(s,-153.452,52.948,14.646,-149.178,56.932,16.12,m.brick)
    cuboid(s,-153.534,52.88,16.098,-149.106,57.004,16.237,m.band)
    for x,y in ((-149.17,51.196),(-152.241,56.932)):
        cuboid(s,x,y,14.623,x+1.173,y+1.127,14.68,m.silver)
    st.add(OUTER,'南端四开间主体与压顶',g)
    st.add(OUTER,'南端三排窗及底部防护格',k)
    st.add(OUTER,'南端屋面设备基座与层板',s,
           note='保留既有机组，楼梯间按新立面向内退，屋顶不可见部分近似。')
    east_portico(st,m,56.203,65.125,-1)


def glass_bricks(k,f,m,a,b,short=False):
    block=glazing('玻璃砖·灰白',(.318,.341,.331),.29,.185)
    frost=mat('玻璃砖·边缝',(.632,.644,.615),.627)
    n=round((b-a)/.196)
    w=(b-a)/n
    levels=((.367,2.753),(3.342,6.451),(7.061,10.151),(10.761,13.918))
    for z,Z in (levels[:1] if short else levels):
        count=round((Z-z)/.195)
        h=(Z-z)/count
        f.slab(k,a,b,-.131,-.196,z,Z,m.iron)
        for j in range(n+1):
            f.box(k,a+j*w,-.065,(z+Z)*.5,.012,.143,Z-z,frost)
        for i in range(count+1):
            f.box(k,(a+b)/2,-.068,z+i*h,b-a,.142,.011,frost)
            if i==count:
                break
            for j in range(n):
                u=a+(j+.5)*w
                c=z+(i+.5)*h
                f.box(k,u,-.052,c,w-.01,.091,h-.01,block)
                f.box(k,u,-.022,c,w-.046,.048,h-.046,m.glass)
        if Z<13:
            f.slab(k,a,b,.029,-.232,Z,Z+.614,m.cream)


def stair(st,m):
    g,k,s=Shape(),Shape(),Shape()
    X=-149.222
    a,b=77.885,81.947
    for face in (Face('S',a),Face('N',b)):
        holes=[]
        for i in range(7):
            h=1.326+i*1.83
            rec=(X-1.719,X-1.201,h,h+1.29)
            holes.append(rec)
            frame(k,face,m,rec,1,(h+.802,))
        gallery_wall(g,face,m,LINE,X-.282,.039,ROOF,holes)
        coping(g,m,face,LINE,X-.225,14.593,15.619)
    f=Face('E',X)
    holes=[]
    for i in range(3):
        z=2.498+3.58*i
        Z=z+2.464
        rec=a+.302,b-.307,z,Z
        holes.append(rec)
        frame(k,f,m,rec,4,(Z-.785,),d=-.061,rim=.043)
        for level in (z-.065,Z+.051):
            f.box(k,(a+b)/2,.003,level,b-a-.458,.293,.125,m.band)
    gallery_wall(g,f,m,a,b,.043,ROOF,holes)
    coping(g,m,f,a,b,14.569,15.619)
    f.box(g,(a+b)/2,.018,13.807,b-a-.372,.153,.066,m.band)
    cuboid(g,LINE,a+.102,14.584,X-.18,b-.108,14.734,m.asphalt)
    # Only the visible zigzag behind the landing windows. No inferred access through the interior.
    for j in range(3):
        z=2.31+j*3.581
        cuboid(s,X-1.676,a+.26,z-.161,X-.184,b-.22,z,m.cream)
        for i in range(12):
            x=X-1.615-i*.26
            h=i*1.7905/12
            cuboid(s,x-.26,a+.21,z+h-.221,x,a+1.935,z+h,m.cream)
            cuboid(s,x-.26,b-1.939,z-h-.204,x,b-.245,z-h,m.cream)
    st.add(OUTER,'东院外凸梯间侧墙与收顶',g)
    st.add(OUTER,'梯间三层白眉落地窗与侧窗',k)
    st.add(OUTER,'梯间透窗可见折线',s,note='玻璃后可见斜梯，踏步、宽度和深度暂按立面推定，未接入室内动线。')


def lightwell(st,m):
    g,k,s=Shape(),Shape(),Shape()
    f=Face('E',LINE)
    for start,end,A,B,x in ((INNER,77.885,74.359,77.884,71.839),
                            (81.947,REAR,82.003,85.219,88.003)):
        holes=[(A,B,.363,13.922)]
        glass_bricks(s,f,m,A,B)
        for i in range(3):
            z=4.211+3.722*i
            rect=(x-.812,x+.812,z,z+2.238)
            holes.append(rect)
            partition(k,f,m,rect,2,(z+1.607,),blind=.251,opaque=True)
            f.box(k,x,-.036,z,1.829,.264,.09,m.band)
        if start==INNER:
            bars(k,f,m,71.325,2.741,holes,cols=3)
        else:
            holes.append((86.648,89.63,.158,2.832))
            f.slab(g,86.646,89.635,-.026,-.345,.159,2.838,m.brick)
            doors(k,f,m,87.342,88.915,.217,2.453,style='panel',d=.022)
            f.slab(g,87.14,89.046,.296,-.217,.103,.218,m.step)
            rainpipe(k,f,m,92.165,.145,14.806)
        gallery_wall(g,f,m,start,end,.036,ROOF,holes)
        coping(g,m,f,start,end)
    st.add(OUTER,'东院凹口砖墙及灰麻腰线',g)
    st.add(OUTER,'东院双扇侧门及开扇',k)
    st.add(OUTER,'梯间两侧四层透光玻璃砖',s)
    stair(st,m)


def rear_end(st,m):
    g,k,s=Shape(),Shape(),Shape()
    f=Face('S',REAR)
    holes=[]
    for x in (-153.082,-147.335):
        bars(k,f,m,x,3.31,holes,wide=True,cols=4)
    squares(k,f,m,holes,(-154.408,-151.577,-148.742,-145.914),1.698,
            first=4.273,pitch=3.706,H=1.629)
    return_lights(k,f,m,holes,-142.83,1.977)
    gallery_wall(g,f,m,LINE,CORNER+1.17,.04,ROOF,holes)
    coping(g,m,f,LINE,CORNER+1.17,14.603,15.485)
    # A shallow change of face under the protruding glass bay.
    f=Face('E',CORNER+1.17)
    holes=[]
    for i in range(7):
        z=1.947+i*1.844
        rec=(93.362,93.878,z,z+1.182)
        holes.append(rec)
        partition(k,f,m,rec,1,(z+.477,),opaque=True)
    gallery_wall(g,f,m,REAR+.281,96.209,.044,ROOF,holes)
    coping(g,m,f,REAR+.204,96.212,14.586,15.503)
    f=Face('E',CORNER)
    holes=[]
    vents(k,f,m,106.047,holes)
    for x in (106.572,109.142):
        bars(k,f,m,x,1.889,holes)
    gallery_wall(g,f,m,105.091,FAR,.035,ROOF,holes)
    coping(g,m,f,105.091,FAR)
    # Closures to the sports court and the two bridge faces.
    f=Face('N',FAR)
    holes=[]
    for x in (-154.602,-151.487,-148.472,-145.478):
        bars(k,f,m,x,1.764,holes)
        squares(k,f,m,holes,(x,),1.769)
    wing=-159.028
    inset=105.414
    gallery_wall(g,f,m,wing+.282,CORNER-.282,.058,ROOF,holes)
    coping(g,m,f,wing+.27,CORNER-.218)
    # The shelter-side wall returns behind the tree. Two perspectives locate it well south
    # of the taller block. Leave the open strip clear from the bridge to the twin tree beds.
    f=Face('W',wing)
    holes=[(106.194,109.226,1.151,2.674)]
    partition(k,f,m,holes[0],4,grille=True,opaque=True)
    f.infill(g,inset,FAR,.05,3.199,holes,m.cream,.278)
    glass=(105.687,110.61,3.189,6.565)
    frame(k,f,m,glass,5,(4.355,5.871),metal=m.green)
    f.infill(g,inset,FAR,3.198,ROOF,[glass],m.brick,.281)
    coping(g,m,f,inset,FAR)
    f=Face('N',inset)
    rec=(-161.449,-159.517,1.123,2.662)
    f.infill(g,HALL_BACK,wing,.046,3.161,[rec],m.cream,.316)
    partition(k,f,m,rec,3,grille=True,opaque=True)
    f.slab(g,HALL_BACK,-162.144,.018,-.032,.041,2.671,m.cream)
    f.slab(g,HALL_BACK,wing,.067,-.13,2.688,3.212,m.cream)
    for z in (3.207,7.097,10.986):
        top=min(z+3.29,14.497)
        f.slab(g,HALL_BACK,wing,-.369,-.633,z,top,m.back)
        frame(k,f,m,(HALL_BACK+.038,wing-.017,z,top),6,(z+1.15,z+2.68),d=.055)
        f.slab(g,HALL_BACK,wing,.169,-.615,top,z+3.895,m.cream)
        for i in range(8):
            f.rod(k,(-162.034,.151,z+.089+i*.117),(-159.076,.151,z+.089+i*.117),.018,m.steel)
    coping(g,m,f,HALL_BACK,wing,14.67,15.481)
    f=Face('W',HALL_BACK)
    holes=[]
    holes.append((101.082,105.018,.368,2.755))
    glass_bricks(k,f,m,101.082,105.018,short=True)
    f.infill(g,END,inset-.18,.127,3.39,holes,m.cream,.083,.049)
    for x in (102.176,104.148):
        squares(k,f,m,holes,(x,),1.751)
    gallery_wall(g,f,m,END,inset-.285,.054,ROOF,holes)
    coping(g,m,f,END,inset-.235)
    f=Face('N',END)
    holes=[]
    for z in LEVELS:
        for x in (-169.568,-168.487):
            rec=x-.354,x+.354,z+1.543,z+2.374
            holes.append(rec)
            partition(k,f,m,rec,2,opaque=True)
    rect=(-168.822,-166.006,1.032,2.731)
    holes.append((-169.805,HALL_BACK,.129,2.746))
    tile=masonry('米黄金砂踢面',(.738,.574,.356),(.293,.174,.102),(.692,.594,.446),.204,.066)
    f.infill(g,-169.805,HALL_BACK,.129,2.746,[rect],tile,.296,-.014)
    partition(k,f,m,rect,4,grille=True,opaque=True)
    for x in (-170.542,-170.061):
        f.box(k,x,.065,.967,.466,.144,1.516,m.iron)
    gallery_wall(g,f,m,E+.282,HALL_BACK-.006,.04,ROOF,holes)
    for h in (.78,1.679,2.581):
        f.slab(g,E-.009,E+.282,.009,-.014,h,h+.126,m.silver)
    coping(g,m,f,E+.237,HALL_BACK)
    for z in (3.317,7.237,11.152,14.717):
        cuboid(s,LINE+.082,REAR+.121,z-.234,CORNER-.043,FAR-.067,z,
               m.back if z<14 else m.asphalt)
        cuboid(s,HALL_BACK+.074,END-.27,z-.23,LINE+.112,inset-.088,z-.006,
               m.back if z<14 else m.asphalt)
        cuboid(s,wing+.084,inset-.145,z-.217,LINE+.11,FAR-.103,z-.009,
               m.back if z<14 else m.asphalt)
    cuboid(s,CORNER-.28,REAR+.144,14.484,CORNER+1.112,96.216,14.716,m.asphalt)
    cuboid(s,-154.62,106.637,14.701,-153.361,107.856,14.826,m.silver)
    # Flat roofs meet, with no duplicate skin over the courtyard wing.
    for x in (-160.132,-156.907):
        cuboid(s,x-.488,67.86,14.493,x+.474,68.912,14.692,m.silver)
    cuboid(s,ELBOW,INNER,14.359,LINE+.002,REAR,14.567,m.asphalt)
    cuboid(s,ELBOW,REAR,14.325,LINE+.117,END+.029,14.598,m.asphalt)
    st.add(OUTER,'东院北栋与球场转角',g)
    st.add(OUTER,'北栋三列及竖向梯窗',k)
    st.add(OUTER,'东院北栋楼板与屋面接缝',s)
    east_portico(st,m,96.206,105.096,1)


def install(st,m):
    south_end(st,m)
    lightwell(st,m)
    rear_end(st,m)
