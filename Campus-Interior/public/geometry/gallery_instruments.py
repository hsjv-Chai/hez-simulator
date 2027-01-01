# SPDX-License-Identifier: GPL-3.0-or-later
"""The two black uprights in the entrance hall.

make_piano('open' or 'closed') returns an unplaced kit.Shape. The origin
is the projection of the centre of the front key lips onto the floor.
Local +X follows the keys from bass to treble, +Y goes towards the back
of the case and +Z is up. The high gloss cabinet with curved front legs
is the closed instrument. The open instrument has straight posts.

make_bench(kind) uses the same axes, with a separate floor pivot under
the seat centre. BENCH_OFFSETS gives approximate relative poses (x,y,a)
in metres and radians. Neither factory adds objects, cameras or lights.
"""
from math import pi, tau, sin, cos, hypot
from kit import Shape, d, material
from survey_parts import grain, require


PREFIX='J6·琴·'
# Overall width, rear edge, cap height, keyboard height, cap front.
PIANOS={'open':(1.416,.616,1.208,.781,.276),
        'closed':(1.497,.624,1.261,.758,.264)}
BENCHES={'open':(.745,.326,.493),'closed':(.792,.367,.49)}
BENCH_OFFSETS={'open':(-.145,-.406,.033),'closed':(-.027,-.396,-.011)}
PITCH=.0235
KEYS=52*PITCH
# Offsets on the white-key lattice for two- and three-key groups.
# The first white key is A at the low end of the keyboard.
SHARPS={0:.00155,2:-.00129,3:.00129,5:-.00155,6:0.}
PEDALS=(-.074,0.,.074)


def _swatch(name,rgb,rough,metal=0.,coat=0.,polish=.16,grain_args=None):
    key=PREFIX+name
    existing=d.materials.get(key)
    if existing is not None:
        return existing
    m=material(key,rgb,rough,metal)
    if grain_args:
        grain(m,*grain_args)
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Coat Weight'].default_value=coat
    bs.inputs['Coat Roughness'].default_value=polish
    return m


def _finish():
    return {
        'case':_swatch('乌木立板',(.0061,.0068,.0084),.224,.0,.437,.117,
                       (89,.000026,.163,(1.,1.,.053))),
        'cross':_swatch('漆面横纹',(.0047,.0053,.0062),.211,.0,.46,.11,
                        (91,.000031,.172,(.033,1.,1.))),
        'top':_swatch('亮漆盖板',(.0049,.0054,.0064),.186,.0,.535,.102,
                      (97,.000023,.151,(.039,1.,1.))),
        'edge':_swatch('线脚',(.011,.011,.014),.191,.02,.337,.091),
        'inside':_swatch('暗色内衬',(.0082,.0064,.0061),.612),
        'rim':_swatch('黑胡桃背板',(.041,.018,.009),.454,.0,.081,.27,
                      (32,.000196,.524,(1.,1.,.049))),
        'gold':_swatch('黄铜',(.647,.393,.112),.238,.844,.115,.173),
        'worn':_swatch('铜轮',(.299,.201,.097),.36,.713,.083,.158,
                       (199,.000109,.264)),
        'silver':_swatch('亮镍',(.63,.672,.685),.177,.89,.131,.128),
        'steel':_swatch('钢轴',(.121,.125,.129),.289,.762),
        'black':_swatch('升降键',(.005,.0055,.0065),.296,.0,.177,.207),
        'white0':_swatch('白键',(.832,.828,.799),.274,.0,.132,.172),
        'white1':_swatch('白键暖',(.801,.789,.753),.293,.0,.155,.203),
        'white2':_swatch('白键浅',(.852,.845,.812),.285,.0,.132,.179),
        'felt':_swatch('毡条',(.094,.0051,.0064),.862,grain_args=(674,.00014,.37)),
        'pad':_swatch('软垫压纹',(.014,.014,.017),.444,.0,.119,.279,
                      (591,.000227,.346)),
        'cord':_swatch('包边嵌条',(.038,.034,.032),.411,.0,.133,.337),
        'rubber':_swatch('止滑脚',(.008,.007,.006),.688)}


def _round(w,h,r,n=3):
    """Rounded rectangle in counterclockwise order."""
    r=min(r,w*.494,h*.494)
    return [(a*(w/2-r)+r*cos(t),b*(h/2-r)+r*sin(t))
            for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for i in range(n+1) for t in ((j+i/n)*pi*.5,)]


def _loft(g,rings,m,smooth=True):
    # Every part has two closed ends. Leave sharp caps flat, including
    # the two polished planes on each key and the faces of the front.
    n=len(rings[0])
    points=[pt for ring in rings for pt in ring]
    sides=[(a+i,a+(i+1)%n,a+n+(i+1)%n,a+n+i)
           for a in range(0,len(points)-n,n) for i in range(n)]
    faces=sides+[tuple(reversed(range(n))),tuple(range(len(points)-n,len(points)))]
    g.solid(points,faces,m,range(len(sides)) if smooth else ())


def _block(g,x,y,z,w,depth,h,m,r=.003,b=.0012,axis='Z'):
    # A rounded block with an eased edge on both broad faces.
    if axis=='Y':
        a,c,t=w,h,depth
    elif axis=='X':
        a,c,t=depth,h,w
    else:
        a,c,t=w,depth,h
    r=min(r,a*.494,c*.494)
    b=min(b,r*.81,t*.441)
    rings=[]
    for offset,v in ((b,-t/2),(.211*b,-t/2+.31*b),(0.,-t/2+b),
                     (0.,t/2-b),(.211*b,t/2-.31*b),(b,t/2)):
        outline=_round(a-2*offset,c-2*offset,r-offset)
        if axis=='Y':
            row=[(x+i,y+v,z-j) for i,j in outline]
        elif axis=='X':
            row=[(x+v,y+i,z+j) for i,j in outline]
        else:
            row=[(x+i,y+j,z+v) for i,j in outline]
        rings.append(row)
    _loft(g,rings,m)


def _x_profile(g,a,b,profile,m,bevel=.001):
    # Extrude a side elevation, specified as (depth,height).
    uv=list(profile)
    if sum(x*Y-X*y for (x,y),(X,Y) in zip(uv,uv[1:]+uv[:1]))<0.:
        uv.reverse()
    normals=[]
    for (u,v),(x,y) in zip(uv,uv[1:]+uv[:1]):
        q=hypot(y-v,x-u)
        normals.append(((v-y)/q,(x-u)/q))
    offset=[]
    for (ax,ay),(bx,by) in zip(normals[-1:]+normals[:-1],normals):
        q=1+ax*bx+ay*by
        offset.append(((ax+bx)/q,(ay+by)/q))
    rings=[]
    bevel=min((b-a)*.44,bevel)
    for x,r in ((a,bevel),(a+bevel*.31,bevel*.21),(a+bevel,0.),
                (b-bevel,0.),(b-.31*bevel,bevel*.21),(b,bevel)):
        rings.append([(x,y+r*dy,z+r*dz) for (y,z),(dy,dz) in zip(uv,offset)])
    _loft(g,rings,m,False)


def _sharp(i):
    if i<0 or i>=51 or i%7 not in SHARPS:
        return None
    return (i+1-26)*PITCH+SHARPS[i%7]


def _white(g,i,height,m):
    # Form the actual shoulders between the neighbouring black keys.
    # The tail occupies only the remaining slot; no keys share a volume.
    a=(i-26)*PITCH+.00039
    b=a+PITCH-.00078
    left,right=_sharp(i-1),_sharp(i)
    rings=[]
    for s,z in ((.00034,-.028),(0.,-.0274),(0.,-.001),
                (.00016,-.00035),(.00068,0.)):
        u,v=a+s,b-s
        r=.00091
        contour=[(u,s+r),(u+r,s),(v-r,s),(v,s+r)]
        if right is not None:
            contour.extend(((v,.0516-s),(right-.00681-s,.0516-s)))
            v=right-.00681-s
        contour.append((v,.155-s))
        t=u if left is None else left+.00681+s
        contour.append((t,.155-s))
        if left is not None:
            contour.extend(((t,.0516-s),(u,.0516-s)))
        rings.append([(x,y,height+z) for x,y in contour])
    _loft(g,rings,m,False)


def _black(g,x,height,m):
    rings=[]
    for z,a,w,r in ((-.005,.0529,.0123,.00076),(.0008,.0536,.0122,.00086),
                    (.0098,.0566,.0117,.00092),(.0118,.0575,.0114,.00093),
                    (.0126,.0583,.0107,.00083),(.0129,.0589,.0098,.00061)):
        end=.1529
        rings.append([(x+i,(a+end)*.5+j,height+z) for i,j in _round(w,end-a,r,2)])
    _loft(g,rings,m)


def _manual(g,p,height):
    g.box(0.,.081,height-.035,KEYS+.008,.167,.0144,p['inside'])
    for i in range(52):
        tint=1 if i%17 in (5,8) else 2 if i%9==4 else 0
        _white(g,i,height,p['white'+str(tint)])
        x=_sharp(i)
        if x is not None:
            _black(g,x,height,p['black'])
            g.box(x,.105,height-.017,.0113,.092,.026,p['inside'])
    g.box(0.,.1593,height-.011,KEYS+.003,.008,.034,p['felt'])
    _block(g,0.,.172,height+.003,KEYS+.014,.017,.022,p['cross'],.0021,.0008)


def _axle(g,x,y,z,profile,m,n=16):
    _loft(g,[[(x+a,y+r*cos(tau*i/n),z+r*sin(tau*i/n)) for i in range(n)]
             for a,r in profile],m)


def _hinge(g,p,y,z,w,r,count,metal,x=0.):
    # Long hinge barrel with narrow gaps between alternating sleeves.
    _axle(g,x,y,z,[(-.5*w,r*.61),(.5*w,r*.61)],p['steel'],10)
    pitch=w/count
    half=.5*pitch-.00038
    for k in range(count):
        _axle(g,x+(k+.5)*pitch-w*.5,y,z,
              [(-half,r*.94),(-half+.00034,r),(half-.00034,r),(half,r*.94)],
              p[metal],12)


def _dimensions(kind,case_depth):
    """Optional local rear plane for the closed instrument in the north recess."""
    dims=PIANOS[kind]
    if case_depth is None:
        return dims
    if kind!='closed' or not .40<=case_depth<=dims[1]:
        raise ValueError('Invalid upright rear plane')
    return dims[0],case_depth,*dims[2:]


def _case(g,p,kind,case_depth=None):
    w,rear,h,key,pivot=_dimensions(kind,case_depth)
    front=pivot+.021
    # Rear panel and frame, flanked by uninterrupted black end boards.
    _block(g,0.,rear-.023,h/2+.026,w-.061,.023,h-.08,p['rim'],.005,.001,'Y')
    for i in (-1,1):
        _block(g,i*(w/2-.026),(front+rear-.012)*.5,(h+.049)*.5,
               .031,rear-.012-front,h-.078,p['case'],.006,.002,'X')
        _block(g,i*(w/2-.033),rear-.01,h*.5+.023,.045,.018,h-.075,p['case'])
    for z in (.103,h-.067):
        _block(g,0.,rear-.01,z,w-.121,.016,.082,p['cross'])
    # Recessed lower frame around the door. The pedal aperture is an
    # actual gap between the bottom rails with a recessed dark backing.
    face=.239 if kind=='open' else .228
    front_w=w-.083
    _block(g,0.,face+.048,.119,front_w,.051,.132,p['inside'])
    for i in (-1,1):
        x=i*(w*.5-.057)
        _block(g,x,(face+front+.058)*.5,.416,.04,front+.058-face,.588,p['case'])
        span=front_w*.5-.124
        _block(g,i*(span*.5+.124),face+.014,.099,span,.036,.091,p['cross'])
    _block(g,0.,face+.011,.126,.258,.027,.033,p['cross'])
    _block(g,0.,face+.011,.058,.258,.026,.011,p['edge'])
    _block(g,0.,face+.015,.407,w-.155,.021,.535,p['case'],.005,.002,'Y')
    _block(g,0.,face+.006,.141,w-.15,.018,.012,p['edge'])
    _block(g,0.,face+.01,.673,w-.15,.031,.026,p['cross'])
    # The upper panel ends below the narrow top cap and above the lid.
    bottom=.814 if kind=='open' else .845
    _block(g,0.,pivot+.038,(bottom+h-.02)*.5,w-.086,.029,h-.02-bottom,
           p['case'],.004,.0017,'Y')
    for i in (-1,1):
        _block(g,i*(w*.5-.032),pivot+.032,(bottom+h-.02)*.5,
               .032,.045,h-.02-bottom,p['cross'])
    _block(g,0.,pivot+.036,bottom+.006,w-.057,.047,.016,p['edge'])
    _block(g,0.,pivot+.037,h-.024,w-.046,.042,.019,p['edge'])
    _block(g,0.,(pivot+rear)*.5,h-.008,w,rear-pivot,.016,p['top'],.007,.0019)
    for x in (-w*.336,w*.336):
        _hinge(g,p,rear-.0035,h-.017,.061,.0033,3,'worn',x)
    # Front rail and bed. The lip sits just below the fronts of the keys.
    _block(g,0.,.15,key-.071,w-.022,.346,.059,p['cross'],.005,.002)
    if kind=='open':
        _block(g,0.,-.018,key-.038,w-.027,.028,.044,p['cross'],.0032,.0011,'Y')
        _block(g,0.,-.025,key-.063,w-.025,.013,.008,p['edge'],.0015,.0006)
    else:
        _block(g,0.,-.0185,key-.039,w-.03,.014,.038,p['cross'],.0032,.0011,'Y')
        _block(g,0.,-.0225,key-.062,w-.025,.009,.008,p['edge'],.0015,.0006)
    _block(g,0.,.24,key-.0015,w-.051,.12,.084,p['cross'],.0029,.0012)
    for i in (-1,1):
        a,b=sorted((i*(KEYS/2+.002),i*(w/2-.011)))
        back=.308 if kind=='closed' else .3
        cheek=[(-.011,key-.042),(back,key-.042),(back,key+.043),
               (.192,key+.042),(.155,key+.035),(.042,key+.009),
               (-.001,key+.007),(-.007,key+.006),(-.011,key+.002)]
        if kind=='closed':
            cheek=[(y,min(z,key+.029)) for y,z in cheek]
        _x_profile(g,a,b,cheek,p['top'],.00145)
    _manual(g,p,key)


def _open(g,p):
    w=PIANOS['open'][0]
    # Raised fallboard. Shallow roll at its upper lip with a separate
    # polished facing and a bright ledge at the lower pivot.
    board=[(.198,.823),(.221,.818),(.266,1.019),(.263,1.025),
           (.254,1.029),(.243,1.029),(.24,1.025)]
    _x_profile(g,-w/2+.018,w/2-.018,board,p['top'],.00165)
    roll=[(.218,.967),(.237,.962),(.253,1.025),(.252,1.029),
          (.24,1.03),(.236,1.029),(.232,1.027),(.229,1.022),(.217,.974)]
    _x_profile(g,-w/2+.021,w/2-.021,roll,p['cross'],.0014)
    for i in (-1,1):
        _block(g,i*(w*.5-.036),.28,.916,.024,.058,.185,p['case'])
        # Two dark round fittings near each end of the inclined face.
        x=i*.657
        g.rod((x,.2042,.8488),(x,.2014,.8494),.0092,p['rubber'],16,.0084)
        g.rod((x,.2017,.8493),(x,.2009,.8495),.0037,p['steel'],12,.0033)
        x=i*.678
        g.rod((x,.2236,.9968),(x,.221,.9974),.0056,p['edge'],16,.0048)
        g.rod((x,.2212,.99735),(x,.2206,.9975),.0025,p['steel'],12)
    _block(g,0.,.201,.825,w-.046,.013,.019,p['worn'],.0017,.00068,'Y')
    _hinge(g,p,.194,.8255,w-.044,.0033,43,'gold')
    # Keep the score rest empty. Two small silver page retainers are
    # visible against the upturned black board.
    _block(g,0.,.173,.877,.742,.081,.015,p['top'],.005,.0016)
    _block(g,0.,.137,.883,.734,.008,.012,p['edge'],.0025,.0012)
    for x in (-.255,.255):
        _block(g,x,.183,.888,.037,.016,.017,p['steel'],.0025,.001,'Y')
        _block(g,x,.171,.897,.052,.013,.012,p['silver'],.004,.0016,'Y')
        g.rod((x-.019,.182,.889),(x+.019,.182,.889),.003,p['silver'],12)


def _closed(g,p):
    w=PIANOS['closed'][0]
    # Rounded waterfall edge with positive clearance over the key tops,
    # flat leaf, then a short fixed leaf rising towards the cabinet.
    lid=[(-.012,.742),(-.0015,.742),(-.0015,.781),(.003,.788),
         (.009,.793),(.016,.795),(.199,.795),(.199,.814),(.015,.814),
         (.003,.812),(-.005,.807),(-.01,.8),(-.012,.793)]
    _x_profile(g,-w/2+.027,w/2-.027,lid,p['top'],.00173)
    tail=[(.2,.795),(.299,.795),(.299,.854),(.277,.854),
          (.265,.843),(.248,.831),(.236,.823),(.221,.817),
          (.21,.814),(.2,.814)]
    _x_profile(g,-w/2+.027,w/2-.027,tail,p['top'],.00155)
    _hinge(g,p,.1995,.8135,w-.052,.00215,37,'silver')
    _block(g,0.,-.009,.744,w-.049,.009,.007,p['edge'],.002,.00075)
    end=[(-.012,.734),(.315,.734),(.315,.862),(.278,.862),(.263,.851),
         (.25,.842),(.224,.834),(.2,.831),(.016,.826),(.001,.824),
         (-.007,.819),(-.011,.813),(-.012,.806)]
    for i in (-1,1):
        a,b=sorted((i*(w/2-.0258),i*(w/2-.004)))
        _x_profile(g,a,b,end,p['cross'],.0022)


def _caster(g,p,x,y):
    # Paired low wheels, pivot bracket, hub caps and mounting plate.
    # The lowest vertex belongs to the tread and lies on the floor.
    for side in (-1,1):
        u=x+side*.0132
        _axle(g,u,y,.023,[(-.0079,.0194),(-.0064,.0221),(-.0047,.023),
                          (.0047,.023),(.0064,.0221),(.0079,.0194)],p['worn'],20)
        _axle(g,u+side*.0077,y,.023,[(-.001,.0148),(.001,.0148)],p['gold'])
        _axle(g,u+side*.0089,y,.023,[(-.001,.0072),(.001,.0072)],p['worn'])
    _axle(g,x,y,.023,[(-.0236,.004),(.0236,.004)],p['steel'],12)
    _block(g,x,y-.004,.035,.009,.025,.041,p['worn'],.006,.0015,'X')
    g.rod((x,y-.004,.045),(x,y-.004,.056),.016,p['gold'],16)
    _block(g,x,y-.004,.0551,.053,.062,.006,p['steel'],.006,.001)


def _curved(g,p,x):
    # Profiles from the two visible contours in the side views.
    # Height, front-to-back centre, width and depth.
    path=[(.128,.021,.041,.047),(.147,.022,.045,.049),(.167,.025,.045,.046),
          (.184,.029,.044,.045),(.203,.034,.042,.042),(.228,.041,.04,.04),
          (.254,.046,.039,.04),(.278,.048,.039,.04),(.306,.046,.04,.04),
          (.355,.039,.041,.041),(.402,.031,.041,.042),(.454,.024,.042,.043),
          (.5,.02,.043,.046),(.533,.019,.044,.048),(.562,.02,.046,.052),
          (.586,.022,.049,.056),(.61,.026,.053,.061),(.632,.031,.056,.065),
          (.654,.038,.059,.073),(.665,.041,.062,.075)]
    rings=[]
    for z,y,w,depth in path:
        rings.append([(x+i,y+j,z) for i,j in _round(w,depth,w*.25,4)])
    _loft(g,rings,p['top'])
    _block(g,x,.021,.142,.048,.052,.012,p['edge'],.007,.0017)
    _block(g,x,.041,.654,.065,.082,.011,p['cross'],.011,.0018)


def _legs(g,p,kind,case_depth=None):
    w,rear=_dimensions(kind,case_depth)[:2]
    front=.041 if kind=='closed' else .081
    start=-.008 if kind=='closed' else .024
    end=rear-.02
    for side in (-1,1):
        x=side*(w/2-(.041 if kind=='closed' else .05))
        _block(g,x,(start+end)*.5,.096,.069,end-start,.082,p['cross'],.007,.0026)
        _block(g,x,(start+end)*.5,.135,.072,end-start+.003,.011,p['edge'],.005,.0011)
        for y in (front,rear-.071):
            _caster(g,p,x,y)
        if kind=='closed':
            _curved(g,p,x)
        else:
            _block(g,x,.083,.407,.052,.06,.554,p['case'],.005,.0016)
            _block(g,x,.083,.142,.057,.065,.014,p['edge'],.006,.0015)
            _block(g,x,.083,.674,.064,.079,.018,p['edge'],.005,.0019)


def _pedals(g,p,kind):
    # Obscured at the front in the survey. Use a conventional three-
    # pedal group, keeping toe height well below the bottom panel.
    face=.239 if kind=='open' else .228
    for x in PEDALS:
        _block(g,x,face+.021,.085,.055,.017,.045,p['inside'],.008,.0016,'Y')
        rings=[]
        for y,z,w,t in ((.037,.056,.011,.008),(.039,.056,.026,.011),
                        (.043,.057,.036,.014),(.052,.059,.042,.015),
                        (.071,.062,.043,.016),(.091,.064,.039,.016),
                        (.11,.065,.029,.015),(.134,.067,.02,.014),
                        (.165,.07,.017,.014),(face-.029,.077,.017,.015),
                        (face+.022,.085,.018,.016)):
            rings.append([(x+i,y,z-j) for i,j in _round(w,t,.0049)])
        _loft(g,rings,p['gold'])


def _cushion(g,p,w,depth,h):
    # Thin, flat-topped pad with a soft crown and a welt on the side.
    rings=[]
    for z,a,r in ((-.032,.009,.005),(-.028,.0041,.0056),(-.024,.002,.006),
                  (-.019,.001,.0064),(-.011,.0011,.0065),(-.007,.0019,.0069),
                  (-.004,.0036,.007),(-.002,.006,.0078),(-.0007,.011,.009),
                  (0.,.029,.013)):
        rings.append([(x,y,h+z) for x,y in _round(w-a*2,depth-a*2,r,5)])
    _loft(g,rings,p['pad'])
    rings=[]
    for z,a in ((-.0254,.0038),(-.0247,.00082),(-.0234,.00028),
                (-.0225,.00082),(-.022,.003)):
        rings.append([(x,y,h+z) for x,y in _round(w-2*a,depth-2*a,.008-a,5)])
    _loft(g,rings,p['cord'])


def _bench_frame(g,p,w,depth,h):
    _block(g,0.,0.,h-.036,w,depth,.019,p['top'],.009,.0024)
    _block(g,0.,0.,h-.047,w-.012,depth-.012,.007,p['inside'],.006,.0013)
    _block(g,0.,0.,h-.085,w-.025,depth-.025,.072,p['cross'],.006,.0017)
    _block(g,0.,0.,h-.119,w-.022,depth-.022,.008,p['edge'],.004,.0012)
    for i in (-1,1):
        _hinge(g,p,depth*.5-.006,h-.047,.05,.00255,3,'worn',i*w*.32)
        for j in (-1,1):
            x=i*(w*.5-.031)
            y=j*(depth*.5-.031)
            rings=[]
            for z,a in ((.004,.031),(.007,.032),(.032,.032),
                        (h-.133,.044),(h-.112,.045),(h-.064,.045)):
                rings.append([(x+u,y+v,z) for u,v in _round(a,a,.0037)])
            _loft(g,rings,p['case'])
            _block(g,x,y,.00357,.031,.031,.00714,p['rubber'],.0038,.0012)


def make_piano(kind,*,case_depth=None):
    """Unplaced instrument, with the keyboard front at local y=0."""
    if kind not in PIANOS:
        raise ValueError('Unknown upright variant '+str(kind))
    g=Shape()
    p=_finish()
    _case(g,p,kind,case_depth)
    (_open if kind=='open' else _closed)(g,p)
    _legs(g,p,kind,case_depth)
    _pedals(g,p,kind)
    return g


def make_bench(kind):
    """Unplaced bench. Use BENCH_OFFSETS for the observed local poses."""
    if kind not in BENCHES:
        raise ValueError('Unknown bench variant '+str(kind))
    w,depth,h=BENCHES[kind]
    g=Shape()
    p=_finish()
    _bench_frame(g,p,w,depth,h)
    _cushion(g,p,w,depth,h)
    return g


def verify_shapes(kind,piano,bench,*,case_depth=None,bench_pose=None,unit=1.):
    """Probe unplaced local shapes, including the keys under the closed lid."""
    from mathutils.bvhtree import BVHTree
    body=BVHTree.FromPolygons(piano.verts,piano.faces)
    seat=BVHTree.FromPolygons(bench.verts,bench.faces)
    width,rear,top,key,_=_dimensions(kind,case_depth)
    w,depth,h=BENCHES[kind]

    def hit(tree,x,y,z,expected,label,up=False):
        point,_,face,_=tree.ray_cast((x,y,z),(0.,0.,1. if up else -1.))
        require(point is not None and abs(point.z-expected)<.00015,
                'Upright '+kind+' '+label+' height at '+str((x,y))+' '+str(point))
        return face

    keys=set()
    for i in range(52):
        x=(i-25.5)*PITCH
        face=hit(body,x,.026,key+.017,key,'natural')
        require(piano.mats[piano.indices[face]].name.startswith(PREFIX+'白键'),'Natural key finish')
        keys.add(face)
        hit(body,x,.026,top+.05,key if kind=='open' else .814,'fallboard')
    sharp=[x for i in range(52) if (x:=_sharp(i)) is not None]
    require(len(sharp)==36,'Unexpected black key count')
    for x in sharp:
        face=hit(body,x,.109,key+.018,key+.0129,'sharp')
        require(piano.mats[piano.indices[face]].name==PREFIX+'升降键','Sharp key finish')
        keys.add(face)
    require(len(keys)==88,'Overlapping key tops')
    for x in PEDALS:
        hit(body,x,.071,.12,.07,'pedal')
    for i in (-1,1):
        hit(body,i*(width/2-.02),rear-.04,top+.04,top,'cap')
        x=i*(width/2-(.041 if kind=='closed' else .05))
        for y in ((.041 if kind=='closed' else .081),rear-.071):
            for t in (-1,1):
                hit(body,x+t*.0132,y,-.01,0.,'wheel',True)
        for j in (-1,1):
            hit(seat,i*(w*.5-.031),j*(depth*.5-.031),-.01,0.,'bench leg',True)
    hit(seat,0.,0.,h+.02,h,'seat')
    _,oy,a=BENCH_OFFSETS[kind] if bench_pose is None else bench_pose
    seat_back=max(oy+sin(a)*x+cos(a)*y for x,y,z in bench.verts)
    gap=unit*(min(y for x,y,z in piano.verts)-seat_back)
    require(gap>.17,'Insufficient clearance between bench and instrument')
    return dict(keys=len(keys),pedals=len(PEDALS),wheel_contacts=8,
                bench_feet=4,bench_gap=round(gap,4))
