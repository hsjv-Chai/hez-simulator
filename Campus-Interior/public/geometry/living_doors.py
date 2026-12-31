"""Two facing entries. Keep their reconstructed spacing in study 51 only."""
from math import pi, cos, sin, ceil
from random import Random
from mathutils import Vector
from kit import Shape
from survey_parts import beam, section, radial, ball, transform, place, cuboid
from living_parts import LANE_Z, drain, front, lamp
from gallery_cycads import growing

# Local x across a doorway, +y into the building. World +y is north.
WEST = (-84.16, 210.10, 0., pi/2)
EAST = (-67.46, 209.70, 0., -pi/2)
FLOOR = LANE_Z + .32
GOING, RISE, COUNT = .286, .165, 12
START = 1.12
END = START+GOING*COUNT
HALF = FLOOR+RISE*COUNT
UPPER = HALF+RISE*COUNT
RUNS = ((-1.057,START,1,FLOOR), (.831,END,-1,HALF))
DOOR_STEPS = 7
DOOR_Z = LANE_Z+.15*DOOR_STEPS


def blocks(g, m, a, b, bottom, top, face, pale=False):
    """Short bonded facing returns. Keep the mortar visible at the edges."""
    mats = [m.lightblock] if pale else m.brick
    dz,dx = (.314,.648) if pale else (.076,.248)
    n = max(1,round((top-bottom)/dz))
    h = (top-bottom)/n
    rng = Random(round(a*97+top*31))
    cuboid(g,a,face+.012,bottom,b,face+.189,top,m.granite if pale else m.mortar)
    for j in range(n):
        l = a-(dx*.5 if j%2 else 0)
        while l<b:
            x,X = max(a,l),min(b,l+dx)
            if X-x>.016:
                g.box((X+x)*.5,face+.007,bottom+(j+.5)*h,X-x-.006,.017,h-.005,rng.choice(mats))
            l+=dx


def round_steps(m):
    g = Shape()
    g.box(0,-.18,LANE_Z+.077,9.13,.43,.154,m.edge)
    g.box(0,-.18,LANE_Z+.152,9.17,.446,.016,m.stone)
    for i,r in enumerate((2.57,2.166)):
        base = LANE_Z+.16*i
        # Half-disc foundation, eased edge, flush stone cap.
        xi = [(r*cos(j*pi/64), -r*sin(j*pi/64)) for j in range(65)]
        section(g,xi,base-.006,base+.142,m.edge)
        section(g,xi,base+.14,base+.16,m.stone)
        radial(g,0,0,pi,2*pi,r-.064,r+.012,base+.118,base+.157,m.stone,64)
        for s in (-1,1):
            x=s*.943
            a=(r*r-x*x)**.5
            b=(2.166**2-x*x)**.5 if not i else 0.
            g.box(x,-(a+b)/2,base+.1604,.006,a-b,.0015,m.granite)
    # The dark sill wraps around the cream lobby tiles.
    cuboid(g,-4.14,0,-.06,4.14,6.25,FLOOR-.012,m.granite)
    cuboid(g,-3.98,.002,FLOOR-.016,3.98,.151,FLOOR+.003,m.black)
    for x in (-3.921,3.921):
        g.box(x,3.164,FLOOR-.006,.244,6.022,.018,m.black)
    for i in range(8):
        for j in range(7):
            g.box((i-3.5)*.95,.153+(j+.5)*.857,FLOOR-.01,.946,.853,.02,m.tile)
    return g


def terrace(m):
    g = Shape()
    rng = Random(88)
    r = 2.166
    halfdisc = [(r*cos(i*pi/64),-r*sin(i*pi/64)) for i in range(65)]
    section(g,halfdisc,UPPER-.242,UPPER,m.chalk)
    radial(g,0,0,pi,2*pi,r-.184,r,UPPER-.172,UPPER+1.085,m.mortar,64)
    for i in range(4):
        a = UPPER-.173+i*.311
        for j in range(82):
            radial(g,0,0,pi+j*pi/82+.001, pi+(j+1)*pi/82-.001,
                   r-.007,r+.016,a+.005,a+.305,rng.choice(m.brick),2)
    for h,mat in ((UPPER-.241,m.stone),(UPPER+1.077,m.edge)):
        radial(g,0,0,pi,2*pi,r-.176,r+.024,h-.008,h+.053,mat,64)
    for z,rad,mat in ((UPPER-.264,.232,m.zinc),(UPPER-.287,.214,m.opal)):
        g.rod((0,-1.064,z),(0,-1.064,z+.027),rad,mat,32)
    return g


def body(m):
    g = Shape()
    for s in (-1,1):
        x = s*4.355
        g.box(x,.325,.341,.823,.738,.65,m.granite)
        g.box(x,.325,.708,.861,.78,.106,m.stone)
        g.box(x,.448,3.644,.786,.568,5.798,m.mortar)
        blocks(g,m,x-.397,x+.397,.761,6.532,-.007)
        blocks(g,m,x-.377,x+.377,6.532,6.608,-.01)
        # The south return has an open bay between the corner pier and masonry.
        # The guard height and the width of the opening are inferred.
        g.box(s*4.06,3.444,.435,.166,5.74,.149,m.black)
        if s>0:
            cuboid(g,3.977,.574,.364,4.143,6.314,6.576,m.chalk)
        else:
            cuboid(g,-4.143,.574,.364,-3.977,6.314,UPPER+.741,m.chalk)
            cuboid(g,-4.143,2.749,UPPER+.737,-3.977,6.314,6.572,m.chalk)
            cuboid(g,-4.166,.571,UPPER+.716,-3.963,2.839,UPPER+.817,m.stone)
            for z in (UPPER+.951,UPPER+1.137):
                g.rod((-4.061,.573,z),(-4.061,2.773,z),.022,m.steel,10)
            for y in (.629,1.69,2.74):
                g.rod((-4.061,y,UPPER+.81),(-4.061,y,UPPER+1.155),.021,m.steel,10)
        cuboid(g,s*3.873-.057,1.13,FLOOR,s*3.873+.057,5.593,FLOOR+.104,m.black)
        # White wall spheres on short black bent arms.
        g.box(s*3.973,1.518,2.466,.043,.123,.198,m.iron)
        g.rod((s*3.973,1.518,2.426),(s*3.785,1.518,2.426),.022,m.iron)
        ball(g,s*3.794,1.518,2.509,.089,.089,.091,m.opal)
    # Thin red-brick lintel and a true opening over the first flight.
    blocks(g,m,-3.961,3.961,3.61,UPPER-.018,-.009)
    for a,b in ((-3.961,-2.081),(2.081,3.961)):
        blocks(g,m,a,b,UPPER-.018,UPPER+.229,-.009)
    cuboid(g,-3.961,.151,3.615,3.961,.543,UPPER,m.mortar)
    cuboid(g,-3.968,0,UPPER-.204,3.968,START,UPPER,m.chalk)
    for a,b in ((-3.971,-1.98),(1.75,3.973)):
        cuboid(g,a,START,UPPER-.197,b,6.203,UPPER,m.chalk)
    for s in (-1,1):
        g.box(3.049*s,.115,UPPER+.581,1.832,.179,.755,m.chalk)
        g.box(3.049*s,.115,UPPER+.99,1.856,.208,.079,m.edge)
    # The stair head is open above the half landing, including the return.
    cuboid(g,-3.987,6.16,FLOOR,3.987,6.33,6.554,m.chalk)
    cuboid(g,-2.053,END,FLOOR,1.798,6.17,HALF,m.chalk)
    cuboid(g,-2.055,END,HALF-.064,1.8,6.165,HALF+.001,m.sand)
    cuboid(g,-4.09,-.062,6.56,4.09,6.324,6.745,m.chalk)
    return g


def flight(m, x, start, direction, z):
    g = Shape()
    def y(i):
        return start+direction*GOING*i
    # A closed sloping soffit, independent steps and contrast strips.
    # Make both ends vertical so that the stringer meets each landing flush.
    run = COUNT*RISE
    pts = [(y(0),z-.205),(y(COUNT),z+run-.205),(y(COUNT),z+run),(y(0),z)]
    if direction<0:
        pts.reverse()
    g.shell([(x-.905,b,h) for b,h in pts],[(x+.905,b,h) for b,h in pts],m.chalk)
    for j in range(COUNT):
        h = z+RISE*(j+1)
        g.box(x,y(j+.5),h-.093,1.79,GOING,.18,m.sand)
        g.box(x,y(j+.485),h-.014,1.804,GOING+.008,.028,m.sand)
        g.box(x,y(j+.022),h-.007,1.812,.037,.018,m.black)
        for s in (-1,1):
            g.box(x+s*.83,y(j+.485),h-.013,.149,GOING+.008,.03,m.granite)
    return g


def rails(m, x, start, direction, z):
    g = Shape()
    for s in (-1,1):
        u = x+s*.86
        def p(t,h):
            return (u,start+direction*t*GOING,z+t*RISE+h)
        for j in (0,3,6,9,12):
            k = min(j+.364,COUNT-.044)
            a = (u,p(k,0)[1],z+min(j+1,COUNT)*RISE)
            g.rod(a,p(k,1.036),.022,m.steel,12)
            g.rod(a,Vector(a)+Vector((0,0,.035)),.065,m.steel,12,.037)
        # Polished round cap and continuous sloping edge to the glass.
        g.rod(p(.077,1.050),p(COUNT+.126,1.050),.036,m.steel,16)
        g.rod(p(.077,.247),p(COUNT-.044,.247),.013,m.zinc,8)
        for j in (0,3,6,9):
            a,b = j+.412,min(j+3.31,COUNT-.12)
            beam(g,p(a,.641),p(b,.641),.013,.634,m.glass,(1,0,0))
        if direction==1:
            a,b = p(.077,1.05), (u,start-.271,z+1.043)
            g.rod(a,b,.036,m.steel,16)
            g.rod((u,b[1],z),(u,b[1],b[2]),.036,m.steel,16)
            ball(g,*b,.038,.038,.038,m.steel)
            g.rod((u,b[1],z),(u,b[1],z+.027),.072,m.steel,16)
            g.rod(p(COUNT+.126,1.05), (u,END+.216,HALF+1.071),.036,m.steel,16)
    if direction==1:
        g.rod((-.198,END+.216,HALF+1.071),(-.029,END+.216,HALF+1.071),.036,m.steel)
        g.rod((-.029,END+.216,HALF+1.071),(-.029,END-.026,HALF+1.065),.036,m.steel)
    else:
        for u in (-1.953,-1.011,-.027):
            g.rod((u,START-.057,UPPER),(u,START-.057,UPPER+1.067),.027,m.steel)
        for h in (.236,.55,.834,1.067):
            g.rod((-1.953,START-.057,UPPER+h),(-.027,START-.057,UPPER+h),
                  .032 if h>1 else .015,m.steel,10)
        for u in (-1.951,1.76):
            for j in range(6):
                v=START+j*1.004
                g.rod((u,v,UPPER),(u,v,UPPER+1.059),.024,m.steel)
            for h in (.233,.612,.891,1.064):
                g.rod((u,START,UPPER+h),(u,6.155,UPPER+h),.029 if h>1 else .014,m.steel)
    return g


def fascia(m):
    g = Shape()
    # Three hand-drawn strokesets, sized to fit the small sign. No system font.
    g.box(-2.973,1.972,2.64,1.76,.067,.529,m.green)
    paths = [
        [[(4.62,9.68),(5.53,8.48)],[(.72,7.86),(9.2,7.86)],
         [(4.19,7.66),(1.92,5.33),(8.09,5.72)],[(6.69,7.23),(8.91,4.89)],
         [(3.91,5.41),(3.48,2.68),(2.27,1.24),(.64,.39)],
         [(6.18,5.46),(6.05,1.16),(6.51,.63),(8.67,.63),(9.19,2.18)]],
        [[(2.94,9.37),(1.97,7.11),(.33,5.1)],[(1.97,7.04),(1.97,.35)],
         [(3.24,8.22),(9.38,8.22)],[(6.27,9.71),(5.92,6.8)],
         [(4.1,.84),(4.1,6.8),(8.39,6.8),(8.39,.84)],
         [(4.29,5.32),(8.17,5.32)],[(4.29,3.84),(8.17,3.84)],
         [(4.29,2.32),(8.17,2.32)],[(2.75,.73),(9.56,.73)]],
        [[(2.69,9.41),(1.75,6.28),(.39,4.27)],
         [(2.37,7.52),(4.81,7.52),(4.32,4.58),(3.27,2.58),(1.72,1.15),(.47,.41)],
         [(1.74,5.66),(2.76,3.23),(4.55,1.44),(6.62,.72),(9.72,.67)],
         [(6.52,9.4),(6.52,1.03)],[(6.54,6.39),(8.01,5.33),(9.29,3.78)]]
    ]
    for j,letter in enumerate(paths):
        for line in letter:
            pts = [(-3.38+.401*j+(x-5)*.0306,1.921,2.631+(z-5)*.032) for x,z in line]
            for a,b in zip(pts,pts[1:]):
                g.rod(a,b,.0128,m.ivory,8)
            for p in pts:
                ball(g,*p,.0129,.0129,.0129,m.ivory,6,4)
    return g


def windows(m):
    g = Shape()
    cuboid(g,-3.986,2.079,FLOOR,-2.015,6.14,UPPER-.195,m.chalk)
    g.box(-3.,2.061,.437,1.976,.043,.147,m.black)
    g.box(-2.978,2.064,2.033,1.881,.063,1.90,m.ivory)
    for i in (-1,1):
        x=-2.979+.443*i
        g.box(x,2.019,1.738,.823,.036,1.152,m.dark)
        if i<0:
            g.box(x,1.984,1.95,.326,.006,.247,m.paper)
            g.box(x,1.979,1.616,.21,.007,.297,m.paper)
    g.box(-2.97,2.007,1.104,1.922,.137,.058,m.stone)
    for j in range(3):
        g.box(2.804,3.63+j*.217,FLOOR+.067*(j+1),1.596,.22,.134*(j+1),m.granite)
    g.box(2.793,4.232,2.42,1.59,.109,3.39,m.ivory)
    for s in (-1,1):
        for z,h in ((1.871,2.099),(3.546,1.115)):
            g.box(2.793+s*.378,4.166,z,.691,.034,h,m.dark)
    g.box(2.711,4.119,1.846,.043,.071,.173,m.steel)
    g.box(2.806,4.38,2.134,2.343,.169,3.821,m.chalk)
    # Dark recess below the return flight, and small blue kiosk to its left.
    g.box(1.104,4.423,FLOOR+.871,.893,.191,1.741,m.felt)
    g.box(1.104,4.316,FLOOR+.82,.773,.029,1.645,m.slat)
    g.box(.267,3.497,FLOOR+.882,.631,.596,1.765,m.blue)
    g.box(.267,3.191,FLOOR+.961,.574,.022,1.556,m.blue)
    g.box(.267,3.163,FLOOR+1.382,.413,.047,.329,m.ivory)
    g.box(.267,3.132,FLOOR+1.382,.372,.027,.285,m.dark)
    g.box(.267,3.157,FLOOR+1.032,.36,.053,.056,m.felt)
    g.box(.267,3.471,FLOOR+1.77,.651,.632,.067,m.blue)
    g.box(3.959,2.877,1.879,.06,1.958,3.023,m.felt)
    g.box(3.92,2.877,.667,.033,1.96,.576,m.zinc)
    for i in range(3):
        g.box(3.918,2.877+.645*i-.645,1.957,.035,.025,2.032,m.iron)
    g.box(-.105,6.12,3.778,2.735,.104,1.349,m.edge)
    g.box(-.105,6.059,3.778,2.635,.028,1.251,m.paper)
    for j in range(8):
        for k in range(5):
            g.box(-1.171+j*.304,6.039,3.362+k*.206,.197,.019,.11,
                  m.red if (k+j)%3==0 else m.amber)
    return g


def opposite(m):
    g = Shape()
    # Short widening flight. White stone side blocks, single lintel, twin leaves.
    for i in range(DOOR_STEPS):
        h = LANE_Z+.15*(i+1)
        y = -.698-(DOOR_STEPS-i-.5)*.295
        w = 3.64-.104*i
        g.box(0,y,(h+LANE_Z)/2,w,.295,h-LANE_Z,m.edge)
        g.box(0,y-.017,h-.019,w+.047,.332,.038,m.stone)
        g.box(0,y-.165,h-.051,w,.021,.029,m.granite)
    cuboid(g,-1.8,-.698,.006,1.8,.055,DOOR_Z,m.stone)
    for s in (-1,1):
        for i in range(3):
            h = DOOR_Z+.38-i*.254
            g.box(s*1.676,-.537-i*.653,h/2,.50,.654,h,m.granite)
            g.box(s*1.676,-.537-i*.653,h,.555,.693,.099,m.stone)
        a,b = (1.,8.63) if s>0 else (-8.63,-1.)
        blocks(g,m,a,b,.068,3.788,.024,True)
        g.box(s*.964,.154,DOOR_Z+1.29,.092,.32,2.61,m.slat)
        g.box(s*.469,.169,DOOR_Z+1.069,.914,.103,2.138,m.post)
        g.box(s*.459,.105,DOOR_Z+1.116,.699,.024,1.571,m.dark)
        g.box(s*.459,.087,DOOR_Z+1.084,.69,.009,.094,m.green)
        for j in range(6):
            g.box(s*.459+.063*(j-2.5),.081,DOOR_Z+1.084,.042,.006,.021,m.ivory)
        g.rod((s*.107,.054,DOOR_Z+.906),(s*.107,.054,DOOR_Z+1.206),.017,m.brass)
        for z in (.906,1.206):
            g.rod((s*.107,.05,DOOR_Z+z),(s*.107,.14,DOOR_Z+z),.013,m.brass)
    g.box(0,.122,.024,17.27,.256,.117,m.granite)
    g.box(0,.246,DOOR_Z+1.325,2.01,.122,2.662,m.felt)
    for i in range(6):
        g.box(0,.131,DOOR_Z+2.174+i*.077,1.867,.124,.046,m.slat)
    blocks(g,m,-8.63,8.63,3.79,5.334,.013)
    cuboid(g,-1.965,-1.06,3.686,1.965,.104,4.092,m.mortar)
    blocks(g,m,-1.986,1.986,3.761,4.514,-1.127)
    g.box(0,-.522,4.511,4.01,1.27,.083,m.stone)
    return g


def apron(m):
    g = Shape()
    # Side support in the study only. The master retains its own pavements.
    for x in (-81.96,-70.843):
        g.box(x,211.93,-.125,7.24,31.1,.287,m.soil)
    for x,y,dx,dy in ((-82.033,210.10,4.536,9.701),(-70.86,209.70,7.1,4.07)):
        g.box(x,y,LANE_Z-.067,dx,dy,.128,m.paving)
    drain(g,m,-80.81,211.181,LANE_Z)
    for x,start,end,w in ((-81.77,197.24,205.27,3.62),(-81.732,214.96,226.83,3.42),
                            (-71.7,197.28,207.662,4.685),(-71.655,211.738,226.81,4.66)):
        g.box(x,(start+end)/2,.029,w,end-start,.09,m.leaves[0])
        edge = x+w/2 if x<-77 else x-w/2
        g.box(edge,(start+end)/2,.071,.14,end-start,.071,m.edge)
        for y in (start,end):
            g.box(x,y,.071,w,.127,.071,m.edge)
    return g




def plantings(st,m):
    """Reduced canopy silhouettes for the two entries. No changes to the campus trees."""
    def crown(g,rng,x,y,z,r):
        ball(g,x,y,z,.79*r,.76*r,.72*r,rng.choice(m.leaves[:2]),9,5)
        for j in range(51):
            a = j*2.399
            t = rng.uniform(-.916,.933)
            c,s = cos(a),sin(a)
            R = r*(1-t*t)**.5*rng.uniform(.651,.936)
            u,v,h = x+R*c,y+R*s,z+t*.812*r
            w = rng.uniform(.095,.191)*r
            dx,dy = -s*w, c*w
            # Creased sprays around a small shaded core.
            p=(u-.24*r*c,v-.24*r*s,h-.142*r)
            q=(u+1.04*w*c,v+1.04*w*s,h-.106*r)
            vs=[p,(u-dx,v-dy,h),q,(u+dx,v+dy,h),(u,v,h+.126*r),(u,v,h-.087*r)]
            mat=m.leaves[rng.randrange(1,5) if t>.15 else rng.randrange(0,3)]
            g.solid(vs,[(k,(k+1)%4,4) for k in range(4)]+
                    [((k+1)%4,k,5) for k in range(4)],mat)

    for i,(x,y) in enumerate(((-82.32,200.69),(-81.81,219.58),(-81.541,224.43),
                              (-71.816,199.014),(-71.974,205.53),(-71.85,213.247),
                              (-72.19,218.698),(-71.834,225.529))):
        g=Shape()
        rng=Random(5493+i)
        g.rod((x,y,.04),(x,y,1.04),.178,m.ivory,10,.128)
        g.rod((x,y,1.04),(x+.067,y,3.83),.132,m.slat,10,.058)
        for j in range(9):
            a = j*2.398+i
            u = x+cos(a)*rng.uniform(.65,1.596)
            v = y+sin(a)*rng.uniform(.78,1.729)
            h = 3.935+.203*j+rng.uniform(-.324,.375)
            t = Vector((u,v,h))
            p = Vector((x+.039,y,2.084+.149*j))
            q = p.lerp(t,.535)+Vector((.132*cos(a),.137*sin(a),-.29))
            g.rod(p,q,.072,m.slat,7,.054)
            g.rod(q,t,.054,m.slat,7,.023)
            crown(g,rng,u,v,h,rng.uniform(.926,1.371))
        st.add('夹道绿化','树冠'+str(i+1),g,local=True)
    g = Shape()
    for i,(x,y,n) in enumerate(((-82.161,214.937,10),(-81.193,203.848,3),
                                (-70.624,212.874,7),(-71.611,202.226,6),
                                (-70.966,218.453,11),(-82.762,219.186,7))):
        rng=Random(380+i)
        for j in range(n):
            r = rng.uniform(.432,.774)
            u = x+rng.uniform(-.296,.287)
            v = y+j*.573
            crown(g,rng,u,v,.057+.613*r,r)
    st.add('夹道绿化','绿篱',g,local=True)


def install(st, m):
    plantings(st,m)
    def west(label,g):
        return st.add('充值处',label,transform(g,place(*WEST)),local=True)
    st.add('两侧门前','边带与出入口',apron(m),local=True)
    st.add('两侧门前','北口灯箱',transform(lamp(m),place(-80.79,222.33,.074,.918)),local=True)
    st.add('两侧门前','对面红砖侧门',transform(opposite(m),place(*EAST)),local=True)
    west('圆阶和门厅',round_steps(m))
    west('挑台和底灯',terrace(m))
    west('砖门框与梯厅',body(m))
    west('窗口与门扇',windows(m))
    west('充值处',fascia(m))
    for s in (-1,1):
        pot = growing(375+s,([m.slat,m.beam,m.post],m.brass,m.soil,m.slat,m.leaves))
        west('门口苏铁'+('南' if s<0 else '北'),transform(pot,place(s*3.525,.787,FLOOR)))
    for j in range(4):
        scale = .535+.027*(j%3)
        pot = growing(365+j,([m.post,m.slat,m.post],m.brass,m.soil,m.slat,m.leaves))
        pot.verts = [tuple(scale*t for t in v) for v in pot.verts]
        west('平台花盆'+str(j+1),transform(pot,place(-1.638+j*.841,5.942,HALF+.001)))
    for label,run in zip(('首跑','折返'),RUNS):
        west(label+'楼梯',flight(m,*run))
        west(label+'扶手',rails(m,*run))
