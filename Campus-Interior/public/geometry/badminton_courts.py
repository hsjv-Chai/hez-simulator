# SPDX-License-Identifier: GPL-3.0-or-later
"""The green surface, cover fasteners, slotted channel and movable net systems."""
from mathutils import Matrix
from kit import Shape
from hall_current import CORNERS, LANES, ROWS, DECK, MAT, _block

GUTTER=85.224
POST=3.071


def bevel(obj,amount=.003,segments=2):
    m=obj.modifiers.new('倒圆 · 可调半径','BEVEL')
    m.width=amount
    m.segments=segments
    m.limit_method='ANGLE'
    m.harden_normals=True


def strand(a,points,r,m):
    for p,q in zip(points,points[1:]):
        a.rod(p,q,r,m,6)


def _floor(b):
    k=b.col
    a=Shape()
    x,y,X,Y=CORNERS
    lo,hi=GUTTER-.15,GUTTER+.15
    _block(a,57.958,58.02,191.01,195.26,.130,DECK,k['石面'])
    # Actual recessed trough rather than a decal on a continuous floor.
    _block(a,58.02,lo,181.69,239.74,.130,DECK,k['石面'])
    _block(a,hi,89.60,181.69,239.74,.130,DECK,k['石面'])
    for v,w in ((181.69,y),(Y,239.74)):
        _block(a,lo,hi,v,w,.130,DECK,k['石面'])
    _block(a,lo,hi,y,Y,.130,DECK-.041,k['卡槽'])
    # Adjacent rolls have different colour in the observed view.
    for l,r,material in ((x,70.84,'草绿'),(70.84,78.118,'草绿'),(78.118,X,'面胶')):
        _block(a,l,r,y,206.73,DECK,MAT,k[material])
        _block(a,l,r,206.73,Y,DECK,MAT,k['松绿'])
    _block(a,58.116,x,207.36,237.09,DECK,MAT,k['草绿'])
    _block(a,x,X,Y,238.18,DECK,MAT,k['松绿'])
    _block(a,hi+.20,89.27,203.78,220.7,DECK,MAT,k['松绿'])
    for col in (62.57,65.175,67.50,70.84,73.08,75.69,78.118,80.18,82.64):
        a.box(col,(Y+y)*.5,MAT+.00036,.0041,Y-y,.00072,k['拼缝'])
    a.box((x+X)*.5,206.73,MAT+.00032,X-x,.007,.00064,k['拼缝'])
    b.add('地坪','石面步道与孔雀绿地胶',a)
    a=Shape()
    for u,v in ((58.08,x),(X,lo),(hi,89.54)):
        for j in range(73):
            p=181.875+.796*j
            if p<239.7 and not (u==hi and 203.78<p<220.7 or u<59. and 207.36<p<237.09):
                a.box((u+v)*.5,p,DECK+.00034,v-u,.003,.00068,k['灰缝'])
        i=u+.614
        while i<v:
            a.box(i,210.68,DECK+.00028,.003,57.92,.00056,k['灰缝'])
            i+=.798
    for j in range(27):
        x0=85.622
        y0=185.17+1.85*j
        a.rod((x0,y0,DECK),(x0,y0,DECK+.0012),.014,k['灰缝'],12)
        a.rod((x0,y0,DECK+.0012),(x0,y0,DECK+.0018),.008,k['孔隙'],10)
    b.add('地坪','条石分缝与排水孔',a,(85.57,209.,DECK))
    a=Shape()
    # Three runs of deep slots. Longitudinal shoulders and transverse bridges
    # stop at the shoulder, so all of the gaps actually pass through the grate.
    for rail in (lo-.009,hi+.009):
        a.box(rail,(y+Y)*.5,DECK-.001,.018,Y-y,.006,k['灰缝'])
    pitch=.5/29
    for j in range(100):
        mid=y+(j+.5)*.5
        for offset in (-.143,-.048,.048,.143):
            a.box(GUTTER+offset,mid,DECK-.002,.012,.497,.014,k['格栅'])
        for i in range(29):
            a.box(GUTTER,mid-.25+(i+.5)*pitch,DECK-.00222,.274,.010,.01356,k['格栅'])
    for j in range(148):
        cy=y+.15+.338*j
        # Black hold-down grommets inset along the eastern mat edge.
        a.rod((X-.113,cy,MAT),(X-.113,cy,MAT+.0018),.013,k['机脚'],12,.011)
        a.rod((X-.113,cy,MAT+.0018),(X-.113,cy,MAT+.0023),.0065,k['灰框'],12)
    a.box(X-.009,(y+Y)*.5,MAT+.00052,.016,Y-y,.00104,k['拼缝'])
    b.add('地坪','东侧黄色格栅与压条',a,(GUTTER,209.,DECK),
          note='近侧沿旧池边可见三排长狭槽及地胶固定孔。未外推到另外三侧。')
    a=Shape()
    for row,cy in enumerate(ROWS):
        for lane,cx in enumerate(LANES):
            ink=k['界线' if lane==2 and row==0 else '远线']
            # Measured from the outer edge of each 40 mm stripe. Stop the
            # longitudinal pieces at intersections to avoid doubled paint.
            for s in (-1,1):
                for t in (2.,5.92,6.68):
                    a.box(cx,cy+s*t,MAT+.0013,6.10,.04,.0026,ink)
                for i,j in ((2.02,5.90),(5.94,6.66)):
                    for dx in (-3.03,-2.57,0.,2.57,3.03):
                        a.box(cx+dx,cy+s*(i+j)/2,MAT+.0013,.04,j-i,.0026,ink)
            for dx in (-3.03,-2.57,2.57,3.03):
                a.box(cx+dx,cy,MAT+.0013,.04,3.96,.0026,ink)
    for p in (86.27,86.73):
        a.box(p,211.6,MAT+.0013,.04,13.32,.0026,k['远线'])
    for v in (204.92,218.28):
        a.box(87.67,v,MAT+.0013,2.84,.04,.0026,k['远线'])
    b.add('场线','双打边线和单打发球区',a)
    # A short run of worn tape along the edge of the nearest roll.
    wear=Shape()
    for t in (193.24,193.43,193.54,204.78):
        wear.box(80.56,t,MAT+.00026,.005,.074,.00052,k['拼缝'])
    # Small abrasion beside the nearer service line, just above the roll.
    path=[(-.081,-.010),(-.044,-.015),(-.027,-.011),(.014,-.017),
          (.062,-.009),(.079,.004),(.018,.013),(-.051,.012)]
    for factor,z,ma in ((1.,.00008,'拼缝'),(.72,.00020,'磨痕')):
        def edge(dz):
            return [(82.208+u*factor,195.929+(v-.078*u)*factor,MAT+z+dz)
                    for u,v in path]
        wear.shell(edge(0.),edge(.00012),k[ma])
    b.add('地坪','场地卷材短接缝',wear,(80.56,193.24,MAT),
          note='保留照片近处一小段磨痕与拼缝，不据此推定地板结构。')


def _post(b,x,y,sign,key):
    """Square mast, channel foot, removable plates, paired casters and ties."""
    k=b.col
    p=x+sign*POST
    # The eastern trolley straddles the mat edge. Its wheels are on stone.
    outer=p>84.72
    low=DECK+.00456 if outer else MAT
    mast=Shape()
    mast.box(p,y,MAT+.793,.042,.044,1.514,k['网柱'])
    mast.box(p,y,MAT+.216,.056,.056,.367,k['网柱'])
    mast.box(p+sign*.026,y,MAT+.202,.009,.049,.333,k['配重'])
    mast.box(p+sign*.019,y,MAT+.0261,.124,.088,.047,k['白漆'])
    mast.box(p+sign*.207,y,MAT+.047,.413,.069,.046,k['网柱'])
    mast.box(p,y,MAT+1.551,.045,.048,.010,k['配重'])
    mast.box(p,y-.023,MAT+1.429,.036,.002,.128,k['底牌'])
    for dz in (1.495,1.534,.333):
        mast.rod((p,y-.027,MAT+dz),(p,y+.027,MAT+dz),.0054,k['接口'],10)
    # Profile of the two side gussets at the base.
    for side in (-1,1):
        yy=y+side*.028
        tri=[(p+sign*t,yy,MAT+h) for t,h in ((.024,.072),(.142,.072),(.024,.185))]
        if sign==1:
            tri=tri[::-1]
        mast.shell(tri,[(a,c+.0035,e) for a,c,e in tri],k['网柱'])
    cx=p+sign*.295
    # Continuous load path under the removable ballast; inner shoe on the roll.
    mast.box(p+sign*.124,y,MAT+.0118,.062,.069,.0236,k['机脚'])
    mast.box(cx,y,(MAT+.07+low+.089)/2,.238,.182,low+.089-(MAT+.07),k['灰框'])
    if outer:
        mast.box(p+sign*.133,y,DECK+.004,.048,.067,.008,k['机脚'])
    lx=p+sign*.399
    for side in (-1,1):
        t=y+.063*side
        for delta,radius,ma in ((.027,.043,'机脚'),(.0285,.021,'灰框'),(.030,.009,'护栏')):
            mast.rod((lx,t-delta,low+.043),(lx,t+delta,low+.043),radius,k[ma],16)
        mast.box(lx,t+side*.032,low+.070,.040,.004,.060,k['灰框'])
    # Recessed handle spaces are cut into both courses of the ballast.
    for j in range(2):
        z=low+.093+.058*j
        mast.box(cx,y,z+.010,.244,.218,.020,k['配重'])
        mast.box(cx,y,z+.043,.244,.218,.020,k['配重'])
        for t in (-1,1):
            mast.box(cx+.083*t,y,z+.0265,.078,.218,.013,k['配重'])
        mast.box(cx,y,z+.0265,.088,.174,.013,k['卡槽'])
        mast.box(cx,y,z-.002,.228,.205,.004,k['灰框'])
    mast.box(cx,y,low+.206,.161,.134,.002,k['白漆'])
    mast.box(cx,y,low+.2074,.117,.003,.0007,k['灰框'])
    label=key+(' 东' if sign>0 else ' 西')
    pole=b.add('移动网架','黄柱轮座 '+label,mast,(p,y,low),
               note='侧向脚轮、两层搬运孔配重和缠带可见。网柱中心按边线和透视拟合。')
    bevel(pole,.0018)
    tie=Shape()
    for dz in (.804,1.057,1.357,1.515):
        z=MAT+dz
        tie.rod((p,y,z-.006),(p,y,z+.006),.032,k['绳带'],12)
        strand(tie,[(p-sign*.018,y-.012,z),(p-sign*.113,y-.019,z+.013),
                    (p-sign*.156,y-.012,z+.055),(p-sign*.173,y-.002,z+.059)],.0029,k['包边'])
    strand(tie,[(p-.015*sign,y,MAT+1.548),(p-.284*sign,y-.003,MAT+1.541)],.003,k['绳带'])
    strand(tie,[(p,y-.031,MAT+1.34),(p+.036*sign,y-.051,MAT+1.292),
                (p+.044*sign,y-.068,MAT+1.242),(p+.033*sign,y-.041,MAT+1.146)],.0035,k['包边'])
    o=b.add('移动网架','扎带和拉索 '+label,tie,(p,y,low))
    return pole,o


def _net(b,x,y,key):
    k=b.col
    # Curved mesh follows the tape. Actual apertures, with a separate thin
    # return thread, let the background read through the nearest net.
    a=Shape()
    def h(t):
        return MAT+1.524+.026*t*t
    def px(t):
        return x+t*2.942
    def py(t):
        return y+.026*(1-t*t)
    for j in range(345):
        t=2*j/344-1
        z=h(t)
        a.box(px(t),py(t),z-.397,.00158,.00160,.723,k['球网'])
    for j in range(24):
        p,q=j/12-1,(j+1)/12-1
        for n in range(1,43):
            z=.0375+.01698*n
            a.rod((px(p),py(p)+.001,h(p)-z),(px(q),py(q)+.001,h(q)-z),.00084,k['球网'],4)
        for top,height,width,ma in ((0.,.0375,.005,'包边'),(-.75,.009,.002,'球网')):
            def side(t):
                return [(px(t),py(t)+yy,h(t)+top+zz) for yy,zz in
                        ((-width,-height),(width,-height),(width,0),(-width,0))]
            a.shell(side(p),side(q),k[ma])
    for sign in (-1,1):
        a.box(px(sign),y,h(sign)-.399,.008,.004,.721,k['球网'])
        a.box(px(sign)+.009*sign,y,h(sign)-.018,.028,.009,.036,k['包边'])
        for z in (.798,1.507):
            a.rod((px(sign),y,MAT+z),(x+sign*POST,y,MAT+z+.006),.0025,k['绳带'],6)
        a.rod((px(sign)-sign*.01,y-.005,MAT+1.517),
              (px(sign)-sign*.01,y-.0058,MAT+1.517),.009,k['红漆'],10)
    if key=='1-3':
        xx=x+.342
        strand(a,[(xx,y+.023,MAT+.77),(xx+.006,y-.01,MAT+.67),
                  (xx+.01,y-.007,MAT+.647),(xx+.023,y+.004,MAT+.647),
                  (xx+.024,y+.023,MAT+.751)],.0017,k['绳带'])
    net=b.add('移动网架','白包边和下垂网 '+key,a,(x,y,MAT))
    net['对应场区']=key
    net['网高示意']='柱端 1.55 米，中央 1.524 米。'
    net['取舍']='照片右侧只显示西柱和部分包边，另一端按相邻规格补齐。' if key=='2-3' else '依据白包边和黄柱定位。'
    for s in (-1,1):
        for obj in _post(b,x,y,s,key):
            obj.parent=net
            obj.matrix_parent_inverse=Matrix.Translation((-x,-y,-MAT))
            obj['对应场区']=key
    return net


def _back(b):
    k=b.col
    a=Shape()
    # Only the two dark stands at the far end are distinct. Keep the older
    # approximation separate from the six yellow badminton assemblies.
    for s in (-1,1):
        x=64.96+3.32*s
        y=233.50
        a.box(x+s*.31,y,MAT+.061,.76,.31,.122,k['蓝架'])
        a.box(x+s*.28,y,MAT+.143,.70,.29,.042,k['机脚'])
        a.rod((x,y,MAT+.126),(x,y,MAT+2.18),.032,k['蓝架'],12)
        a.rod((x+s*.47,y,MAT+.156),(x,y,MAT+.83),.017,k['钢架'])
        a.rod((x,y,MAT+2.12),(x,y,MAT+2.19),.034,k['灰框'],12)
    a.box(64.96,y,MAT+2.141,6.64,.014,.042,k['灰框'])
    for i in range(1,83):
        a.box(61.64+6.64*i/83,y,MAT+1.64,.002,.002,.934,k['球网'])
    for i in range(12):
        a.box(64.96,y+.002,MAT+1.17+.08*i,6.64,.0014,.002,k['球网'])
    b.add('移动网架','远端蓝架和高网',a,(64.96,y,MAT),
          note='沿用上版对远端蓝色器材的估计，不作为另一片羽毛球场。')


def build(b):
    _floor(b)
    nets=[]
    for j,y in enumerate(ROWS,1):
        for i,x in enumerate(LANES,1):
            nets.append(_net(b,x,y,f'{j}-{i}').name)
    _back(b)
    return dict(nets=nets,observed='近排三组，远排两组及最右侧局部。',mat_bounds=CORNERS,
                drain_x=GUTTER,drain_width=.30,fasteners=148,
                post_spacing=2*POST,width=6.10,length=13.40)
