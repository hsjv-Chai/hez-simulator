# SPDX-License-Identifier: GPL-3.0-or-later
"""Return from the summit across the fourth-floor lounge and along the high windows."""
from math import pi, sin, cos, tau
from random import Random
from mathutils import Vector
from kit import Shape
from survey_parts import (place, transform, beam, cuboid, colour, grain, ball)
from summit_parts import F4, NX, BASE, fastener, pipe
import summit_lounge as lounge

LEFT, RIGHT = -33.966, 7.375
BAY=3.0618
WALL, BACK = -.43, 2.876
TURN=4.968
CEIL=F4+3.592
GROUP='四层临窗走廊'
BASIS=('V26 起始段及回看、V27 反看，取日常状态。五组主梁跟随原立面十跨排布，'
       '窗下柜、踢脚、展牌、门序及转弯处皆按近似。没有放入个人物品、姓名或肖像。')

def _paint(src):
    p=src.copy()
    for key,rgb,rough,scale,stretch in (
            ('oak',(.555,.213,.078),.344,4.3,(11.,12.,.45)),
            ('maple',(.512,.187,.067),.371,4.6,(10.,11.,.44)),
            ('frame',(.413,.141,.05),.328,6.1,(9.,1.,.66)),
            ('back',(.131,.051,.022),.51,3.3,(12.,1.,.65)),
            ('placard',(.404,.623,.462),.227,26.,(1.,1.,1.)),
            ('apricot',(.651,.407,.261),.328,30.,(1.,1.,1.)),
            ('soft',(.696,.576,.459),.42,30.,(1.,1.,1.)),
            ('sable',(.119,.169,.168),.41,71.,(1.,1.,1.)),
            ('green',(.042,.169,.097),.24,52.,(1.,1.,1.)),
            ('brass',(.417,.271,.137),.269,211.,(1.,1.,1.))):
        p[key]=m=colour('J5·四楼·'+key,rgb,rough,.55 if key=='brass' else 0.)
        grain(m,scale,.00029,.21 if scale>22 else .348,stretch)
    return p

def _bay(st,p,j,x,w,y):
    # Cabinet faces stand proud of a narrow continuous plinth. The sill
    # projects under the handles. Separate glazed fanlights above four lights.
    frame,door,trim=Shape(),Shape(),Shape()
    z=F4
    left=x-w/2
    sill=F4+1.3
    top=F4+3.48
    stop=y+.432
    cuboid(frame,left,y-.115,z,x+w/2,stop-.038,sill-.017,p['plaster'])
    cuboid(frame,left-.04,y-.14,sill-.019,x+w/2+.04,stop+.057,sill+.005,p['porcelain'])
    cuboid(door,left+.027,stop-.061,z,x+w/2-.027,stop-.008,z+.105,p['plinth'])
    for i in range(4):
        a=x+(i-1.5)*w*.25
        door.box(a,stop-.011,z+.494,w*.25-.005,.028,.787,p['maple' if (i+j)%3 else 'oak'])
        door.box(a,stop-.006,z+.893,w*.25-.002,.02,.012,p['back'])
        # Small rectangular number strips, without guessed cabinet numbers.
        door.box(a,stop+.006,z+.84,.133,.008,.045,p['sable'])
        for u in (-.031,0,.033):
            door.box(a+u,stop+.0108,z+.84,.016,.0021,.024,p['putty'])
        key=a+(-1 if i%2 else 1)*w*.104
        door.rod((key,stop,z+.792),(key,stop+.014,z+.792),.012,p['brass'],12)
        door.box(key,stop+.014,z+.791,.002,.002,.012,p['ash'])
        for k in range(3):
            frame.box(a+(k-1)*w/12,stop+.013,z+1.087,w/12-.0017,.046,.38,p['porcelain'])
    # Sliding leaves alternate in depth.
    y+=.35
    trans=F4+2.85
    for k in range(4):
        a=left+(k+.5)*w*.25
        t=y+.026*(k%2)
        for h,H in ((sill+.027,trans-.016),(trans+.016,top)):
            if h>=trans:
                if k%2:
                    continue
                b=a+w/8
                frame.box(b,y,(h+H)/2,w/2-.047,.011,H-h-.032,p['glass'])
                for s in (-1,1):
                    frame.box(b+s*(w/4-.014),y,(h+H)/2,.028,.066,H-h,p['topcoat'])
                continue
            frame.box(a,t,(h+H)/2,w/4-.049,.011,H-h-.032,p['glass'])
            for u in (-1,1):
                b=a+u*(w/8-.014)
                frame.box(b,t,(h+H)/2,.028,.064,H-h,p['topcoat'])
                trim.box(b-u*.015,t+.011,(h+H)/2,.004,.023,H-h,p['edge'])
            for s in (h,H):
                frame.box(a,t,s,w/4,.067,.041,p['topcoat'])
            if h<trans and k in (1,2):
                b=a+(-1 if k%2 else 1)*(w/8-.013)
                trim.box(b,t+.042,z+1.725,.027,.026,.111,p['alum'])
                trim.rod((b,t+.047,z+1.75),(b,t+.083,z+1.75),.009,p['cap'],10)
                trim.rod((b,t+.083,z+1.75),(b,t+.083,z+1.66),.008,p['alum'],10)
    for zz in (sill+.039,trans,top):
        frame.box(x,y+.025,zz,w+.06,.149,.057,p['topcoat'])
        trim.box(x,y+.101,zz-.026,w,.009,.005,p['putty'])
    frame.box(x,y+.028,(top+CEIL+.19)/2,w+.04,.161,CEIL+.19-top,p['plaster'])
    for label,g in (('分格与瓷沿',frame),('四扇木柜',door),('胶条与窗扣',trim)):
        st.add(GROUP,'廊窗 %02d · '%(j+1)+label,g,note=BASIS)

def _wainscot(shell,tiling,p,a,b,z,axis=0):
    # a and b run along the visible wall from left to right.
    delta=Vector((*b,0))-Vector((*a,0))
    u=delta.normalized()
    n=u.cross(Vector((0,0,1)))
    start=Vector((*a,z))
    def rect(g,x0,x1,d0,d1,h,H,m):
        v=n*((d0+d1)*.5)+Vector((0,0,(h+H)*.5))
        beam(g,start+v+u*x0,start+v+u*x1,d1-d0,H-h,p[m],across=n)
    length=delta.length
    rect(shell,0,length,-.093,-.005,0,CEIL-z+.11,'plaster')
    rect(shell,0,length,-.008,.022,0,.144,'plinth')
    rect(shell,0,length,-.007,.011,1.306,1.325,'plinth')
    # Glazed tile, four courses with a slight joint.
    count=max(1,round(length/.209))
    for j in range(count):
        for i in range(4):
            rect(tiling,length*j/count+.00076,length*(j+1)/count-.00076,-.006,.004,
                 .144+.2905*i,.4331+.2905*i,'porcelain')

def _door(g,p,x,w):
    y=BACK
    z=F4
    start=len(g.verts)
    h=2.112
    g.box(x,y-.007,z+h/2,w,.036,h,p['back'])
    g.box(x,y-.035,z+h/2,w-.061,.03,h-.033,p['oak'])
    g.box(x,y-.055,z+h*.491,w-.214,.011,h-.236,p['maple'])
    for d in (-1,1):
        g.box(x+d*(w-.196)/2,y-.057,z+h*.491,.009,.009,h-.211,p['back'])
        g.box(x+d*(w+.026)/2,y-.073,z+h/2,.089,.161,h+.08,p['frame'])
    for s in (z+.089,z+h-.124):
        g.box(x,y-.055,s,w-.196,.014,.01,p['back'])
    g.box(x,y-.066,z+h+.023,w+.112,.167,.091,p['frame'])
    for s in (z+1.625,z+h+.022):
        g.box(x,y-.067 if s<z+h else y-.154,s,.307,.012,.081 if s<z+h else .05,p['green'])
    a=x+w*.373
    g.box(a,y-.073,z+1.004,.051,.051,.135,p['brass'])
    g.rod((a,y-.097,z+1.039),(a,y-.15,z+1.039),.019,p['brass'],12)
    g.rod((a,y-.15,z+1.039),(a-.131,y-.15,z+1.039),.014,p['brass'],12)
    # Return the jamb into the shallow recess behind the column.
    g.verts[start:]=[(u,y+(v-y)*.338,w)for u,v,w in g.verts[start:]]

def _board(g,p,x,y,h,i=0,turn=False):
    # The original exhibition has portraits and captions. Leave a restrained
    # two-tone field and groups of relief strokes instead.
    u=Vector((0,1,0)) if turn else Vector((1,0,0))
    n=u.cross(Vector((0,0,1)))
    q=Vector((x,y,F4+h))
    def patch(x,z,w,h,offset,depth,m):
        if not turn and i in (0,1,3,4):
            x,w,z,h=x*1.436,w*1.436,z*1.219,h*1.219
        c=q+Vector((0,0,z))+n*offset+u*x
        beam(g,c-u*w*.5,c+u*w*.5,depth,h,p[m],across=n)
    patch(0,0,.833,.393,.024,.048,'frame')
    patch(0,0,.829,.386,.049,.005,'apricot')
    patch(-.252,0,.317,.388,.054,.006,('putty','sable','soft')[i%3])
    patch(.102,.124,.107,.026,.052,.002,'oat')
    for j in range(6):
        l=.406-.055*sin(j*2+i)**2-.07*(j==5)
        patch(l*.5-.053,.057-.033*j,l,.008,.052,.002,'back')

def _ends(st,p,g,signs,walls,tiles):
    a=F4
    major=lounge._palette()
    # Far wall, two horizontal boards, green transom and three pots.
    _wainscot(walls,tiles,p,(LEFT,WALL),(LEFT,BACK),a)
    for j in range(2):
        _board(signs,p,LEFT,.361+j*1.04,1.775,2-j,True)
    g.box(LEFT+.031,.043,a+.518,.049,.391,.146,p['green'])
    for j,(x,y,size) in enumerate(((.388,.934,1.04),(.456,1.538,.856),(.844,1.205,.673))):
        pot=lounge._plant(major,7081+j,j==0)
        pot.verts=[(u*.814,v*.82,z*size)for u,v,z in pot.verts]
        st.add(GROUP,'长廊端景 · 白盆 '+str(j+1),transform(pot,place(LEFT+x,y,a,1.13*j)),note=BASIS)
    # The floor beyond the distant green transom belongs to a separate hall.
    l,r=LEFT+.071,LEFT+1.996
    for x in (l,(l+r)/2,r):
        g.box(x,BACK-.02,a+2.507,.054,.11,.698,p['sable'])
    for z in (a+2.166,a+2.821):
        g.box((l+r)/2,BACK-.025,z,r-l,.125,.055,p['sable'])
    for x in (l+(r-l)/4,l+(r-l)*.75):
        g.box(x,BACK-.02,a+2.495,(r-l)/2-.046,.022,.607,p['green'])
    g.box((l+r)/2,BACK+.012,(CEIL+a+2.85)*.5,r-l,.071,CEIL-a-2.85,p['plaster'])
    # Shallow threshold. Return is bounded, no extra room layout inferred.
    cuboid(g,LEFT-.08,BACK,a-.118,r,3.788,a,p['wax'])
    cuboid(g,LEFT-.12,BACK,a,LEFT+.012,3.811,CEIL,p['plaster'])
    cuboid(g,LEFT,3.788,a,r,3.899,CEIL,p['plaster'])
    cuboid(g,r-.012,BACK,a,r+.129,3.788,CEIL,p['plaster'])
    cuboid(g,LEFT,BACK,CEIL,r,3.788,CEIL+.089,p['plaster'])
    for z in (.068,1.302):
        g.box((LEFT+r)/2,3.774,a+z,r-LEFT,.038,.123 if z<1 else .019,p['plinth'])
    # Mint boards opposite the lounge. No transcribed contents.
    for j,x in enumerate((-1.617,-.589,.438,3.72,4.55)):
        board=lounge._plaque(major,.503,.639,j%2)
        st.add(GROUP,'薄荷立牌 '+str(j+1),transform(board,place(x,BACK-.018,a+1.441,-pi/2)),note=BASIS)
    # Timber slat ceiling is seen from the side of the steps.
    _wainscot(walls,tiles,p,(RIGHT,4.155),(RIGHT,WALL),a)
    for i in range(29):
        x=TURN+.062+.082*i
        g.box(x,1.843,CEIL-.304,.063,4.568,.074,p['maple' if i%4 else 'frame'])
    g.box((RIGHT+TURN)/2,1.843,CEIL-.258,RIGHT-TURN,4.57,.041,p['back'])
    for k in range(2):
        g.box(TURN+.68+k*.987,1.112,CEIL-.351,.111,1.104,.032,p['lamp'])
    # Frame on the turn wall. A graphic rhythm replaces the calligraphic text.
    g.box(RIGHT-.046,.974,a+1.869,.078,2.127,.964,p['back'])
    g.box(RIGHT-.087,.974,a+1.869,.006,2.012,.851,p['soft'])
    rng=Random(348)
    for j in range(21):
        y=.048+.09*j
        for k in range(5):
            t=a+1.56+k*.154
            for _ in range(3):
                g.box(RIGHT-.091,y+rng.uniform(-.023,.023),t+rng.uniform(-.041,.04),
                      .0028,rng.uniform(.005,.028),rng.uniform(.007,.047),p['ash'])

def hall(st,src):
    p=_paint(src)
    shell,tiles,g,doors,signs,decks=[Shape()for _ in range(6)]
    a=F4
    # Two exits. Preserve open space over the first stair and lounge.
    for x,X,Y in ((LEFT,-NX,WALL),(NX,RIGHT,WALL)):
        cuboid(decks,x,Y,a-.167,X,BACK,a-.003,p['bed'])
        pitch=.722
        for i in range(-48,12):
            l=max(x,i*pitch-.079)
            r=min(X,(i+1)*pitch-.079)
            if r-l<=.006:
                continue
            for j in range(-1,4):
                y=max(Y,pitch*j-.014)
                end=min(pitch*(j+1)-.014,BACK)
                if end-y>.005:
                    cuboid(decks,l+.00125,y+.00125,a-.016,r-.00125,end-.00125,a,p['wax' if (i+j)%4 else 'wax2'])
        for y in (WALL+.365,BACK-.089):
            g.box((x+X)/2,y,a-.004,X-x,.178,.011,p['inlay'])
        cuboid(shell,x,WALL,CEIL,X,BACK,16.632,p['plaster'])
    # Carry the polished border up to the turn. Keep it flush with
    # the stone on either side and follow the short column returns.
    g.box(-NX-.17,.964,a-.003,.339,.164,.012,p['inlay'])
    g.box(-NX-.264,.484,a-.003,.152,.908,.012,p['inlay'])
    for x in (-NX,NX):
        g.box(x,1.816,CEIL-.062,.33,2.081,.236,p['plaster'])
    # Match the ten recessed exterior bays already present on the master.
    for j in range(10):
        x=LEFT+BAY*(j+.5)
        _bay(st,p,j,x,2.578,WALL)
    for j in range(11):
        x=LEFT+BAY*j
        cuboid(shell,x-.247,WALL-.091,a,x+.247,WALL+.489,CEIL+.034,p['plaster'])
        g.box(x,WALL+.497,a+.067,.493,.069,.134,p['plinth'])
    for side in (-1,1):
        l,r=sorted((side*NX,side*3.432))
        end=.902 if side<0 else .788
        cuboid(shell,l,WALL-.061,a,r,end,CEIL+.14,p['plaster'])
        g.box((l+r)/2,end+.006,a+.067,r-l,.043,.135,p['plinth'])
        g.box((l+r)/2,end+.001,a+1.36,r-l,.019,.022,p['plinth'])
    # A single return bay on the way to the wood ceiling.
    _bay(st,p,10,4.568,2.174,WALL)
    cuboid(shell,5.655,WALL-.137,a,RIGHT,WALL+.027,CEIL+.04,p['plaster'])
    cuboid(shell,-NX,1.097,BASE-.381,NX,BACK,BASE-.144,p['plaster'])
    _wainscot(shell,tiles,p,(LEFT+1.99,BACK),(TURN,BACK),a)
    for j in range(5):
        x=LEFT+(2*j+1)*BAY
        u=x-.684
        g.rod((u,1.696,CEIL-.043),(u,1.696,CEIL+.014),.201,p['putty'],28)
        g.rod((u,1.696,CEIL-.065),(u,1.696,CEIL-.041),.177,p['lime'],28)
        ball(g,u,1.696,CEIL-.061,.144,.144,.098,p['lamp'],24,8)
        x+=BAY
        g.box(x,1.221,CEIL-.162,.244,3.368,.344,p['plaster'])
        _wainscot(shell,tiles,p,(x-.184,BACK-.277),(x+.184,BACK-.277),a)
        cuboid(shell,x-.177,BACK-.271,a,x+.177,BACK,CEIL,p['plaster'])
        if j in (2,3,4):
            g.box(x-2.061,1.412,CEIL-.164,.184,2.973,.351,p['plaster'])
        g.box(x,BACK-.194,a-.004,.636,.411,.012,p['inlay'])
        for sign in (-1,1):
            g.box(x+.181*sign,BACK-.134,a+.071,.014,.264,.141,p['plinth'])
            g.box(x+.181*sign,BACK-.134,a+1.315,.014,.264,.019,p['plinth'])
    g.rod((-.441,1.474,BASE-.438),(-.441,1.474,BASE-.368),.193,p['plaster'],32)
    ball(g,-.441,1.474,BASE-.438,.149,.149,.084,p['lamp'],24,10)
    # Four groups of exhibition boards along the inner wall.
    near=LEFT+10*BAY
    for j,positions in enumerate(((2.20,4.03),(2.535,4.231),(1.851,3.045,4.311),(1.324,2.487))):
        for k,dist in enumerate(positions):
            _board(signs,p,near-2*BAY*j-dist,BACK,1.90,3*j+k)
    for j,(x,w) in enumerate(((-4.331,1.022),(near-2*BAY-1.086,1.612),
                              (near-6*BAY-4.414,1.651),(2.201,1.12))):
        if w>1.42:
            for side in (-1,1):
                _door(doors,p,x+side*w/4,w/2)
        else:
            _door(doors,p,x,w)
        g.box(x,BACK-.18,a-.003,w+.217,.32,.011,p['inlay'])
    # A low recessed plate, visible below the first pair of boards. The
    # contents are unreadable. Model the frame and inset, no guessed text.
    g.box(-6.706,BACK-.011,a+.585,.536,.017,.204,p['oat'])
    g.box(-6.706,BACK-.022,a+.585,.465,.007,.164,p['brass'])
    g.box(-6.706,BACK-.026,a+.585,.433,.004,.153,p['sable'])
    for k in (-1,1):
        fastener(g,(-6.706+k*.235,BACK-.026,a+.585),(0,-1,0),p,.003)
    _wainscot(shell,tiles,p,(-3.74,2.609),(-3.333,2.609),a)
    cuboid(shell,-3.726,2.612,a,-3.348,BACK,CEIL,p['plaster'])
    # The bright fascia hides the brick course over the cabinets.
    cuboid(shell,LEFT,WALL-.109,a+3.428,-3.327,WALL+.473,CEIL+.314,p['plaster'])
    # Surface-mounted conduit at the head of the glazing and its wall clips.
    pipe(g,[(-1.146,.968,BASE-.513),(-3.224,.968,BASE-.513),
            (-3.259,.929,BASE-.513),(-3.259,.14,CEIL-.132),(-3.308,.09,CEIL-.132),
            (LEFT,.09,CEIL-.132)],.013,p['putty'],10)
    for j in range(31):
        x=-3.537-j*.99
        g.box(x,.071,CEIL-.128,.029,.067,.064,p['topcoat'])
    _ends(st,p,g,signs,shell,tiles)
    for label,part in (('四层廊面',decks),('白墙和梁下顶',shell),('接缝釉砖',tiles),
                       ('柱头与窗间墙',g),('暖橙门套',doors),('廊展橙色版面',signs)):
        st.add(GROUP,label,part,note=BASIS)
