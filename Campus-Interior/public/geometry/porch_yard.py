# SPDX-License-Identifier: GPL-3.0-or-later
"""Only the visible front garden, edge stones and access lane in each local study."""
from math import pi, sin, cos, sqrt, tau, ceil
from random import Random
from mathutils import Vector
from kit import Shape
from survey_parts import ball, cuboid, section
from porch_steps import paint, add
from porch_garden import pots, border


def _edging(g,m,p,q,prev,nxt,*,stripe=True):
    """Stone blocks and, where visible, the narrow light line outside them.
    Follow the lawn anticlockwise, so the road lies on the right.
    """
    a,b=Vector(p),Vector(q)
    edge=b-a
    n=ceil(edge.length/1.21)
    u=edge.normalized()
    v=Vector((u.y,-u.x))
    def bisect(p):
        if p is None:
            return v
        t=p.normalized()
        normal=Vector((t.y,-t.x))
        return (v+normal)/(1.+v.dot(normal))
    m0=bisect(a-Vector(prev) if prev else None)
    m1=bisect(Vector(nxt)-b if nxt else None)
    def band(x,y,d0,d1,lo,hi,mat):
        # Miter both stones and paint at the real intersection of adjoining offsets.
        r=m0 if (x-a).length<.005 else v
        s=m1 if (y-b).length<.005 else v
        section(g,[tuple(x+d0*r),tuple(x+d1*r),tuple(y+d1*s),tuple(y+d0*s)],lo,hi,mat)
    band(a+.003*u,b-.003*u,.004,.109,.0005,.102,m.cut)
    for j in range(n):
        x=a+edge*(j/n)+u*.0014
        y=a+edge*((j+1)/n)-u*.0014
        band(x,y,0.,.115,0.,.123,m.line)
    if stripe:
        band(a,b,.143,.199,.0,.0025,m.line)


def _drive(study,m,red):
    a=Shape()
    cuboid(a,-15,-25.5,-.144,12,.214,0.,m.road)
    add(study,'前场','步行·门前路面',a,'石边内是草地。门前路的取景长度与开放边界按镜头留量。')
    g=Shape()

    def lawn(outline,curbs):
        section(g,outline,0.,.104,m.soil)
        n=len(outline)
        edges={i%n for i in curbs}
        for i in sorted(edges):
            prev=outline[i-1] if (i-1)%n in edges else None
            nxt=outline[(i+2)%n] if (i+1)%n in edges else None
            _edging(g,m,outline[i],outline[(i+1)%n],prev,nxt)

    def fixture(x,y):
        g.rod((x,y,.094),(x,y,.307),.042,m.iron,10)
        g.rod((x,y,.293),(x,y,.322),.049,m.rail,10)
        for i in (0,pi):
            g.box(x,y+.041*cos(i),.272,.041,.011,.024,m.frieze)

    if red:
        lawn([(-12.,-3.515),(-4.745,-3.515),(-4.745,-.058),(-12.,-.058)],(0,1))
        lawn([(4.821,-8.123),(11.,-8.123),(11.,-.059),(4.821,-.059)],(0,3))
        # Two paired sight lines locate opposite corners of the same island.
        lawn([(-1.03,-12.404),(.884,-12.417),(1.166,-6.638),(-1.055,-6.684)],range(4))
        fixture(4.765,-5.437)
        # Square grate alongside the cheek of the wide stairs.
        g.box(-4.097,-4.052,.001,.521,.342,.002,m.zinc)
        for j in range(17):
            g.box(-4.313+j*.027,-4.052,.002,.012,.277,.0015,m.gap)
        label='两侧草坪与中央绿岛'
    else:
        # Edge to the ramp is continuous from the cross street.
        lawn([(-13.76,-14.542),(-2.081,-14.542),(-2.081,-10.764),
              (-1.967,-10.764),(-1.967,-.087),(-13.76,-.087)],(0,1))
        fixture(-5.401,-14.495)
        outline=[(1.955,-14.498),(2.973,-14.498)]
        for i in range(1,10):
            a=i*pi/18
            outline.append((2.973+2.303*sin(a),-12.195-2.303*cos(a)))
        outline.extend(((5.276,-.084),(1.955,-.084)))
        lawn(outline,[*range(11),-1])
        # In the reverse view a narrow planted strip lies beyond the cross street.
        lawn([(-9.15,-23.85),(3.364,-23.85),(3.364,-20.914),(-9.15,-20.914)],range(4))
        label='转角草坪与对侧绿带'
    add(study,'前场',label,g,'按道牙交点与坡脚校对草坪边。最远端和弧形转角的曲率按侧视估计。')
    if not red:
        g=pots(-6.365,-2.849,-7.781,-6.796,.104)
        add(study,'盆花','树下矮盆与后排盆栽',g,'斜望坡道可见矮盆沿草边分组，高盆错落在后。盆数按镜头估算。')
        add(study,'盆花','草坪侧缘的白盆',border(-7.688,-11.424,.104))


class Leaves:
    def __init__(self,seed):
        self.rng=Random(seed)
        self.palette=[paint('阔叶'+str(i),col,rough=.69)for i,col in enumerate(
            ((.021,.061,.018),(.047,.123,.043),(.076,.164,.043),
             (.128,.235,.061),(.057,.135,.053),(.11,.19,.042)))]
        self.stems=paint('枝干',(.128,.073,.043),grain=27.)
        self.bark=paint('树皮',(.169,.128,.087),grain=16.)
        self.tip=paint('新叶',(.307,.134,.043))
        self.leaf_faces=[(0,1,2),(0,2,3),(0,3,4),(0,4,1),
                         (5,2,1),(5,3,2),(5,4,3),(5,1,4)]

    def blade(self,g,at,angle,tilt,length,mat):
        x,y,z=at
        dx,dy=cos(angle),sin(angle)
        u=length
        v=length*.492
        thick=.009*length
        # The ridge and underside close the blade, even in a side view.
        g.solid([(x-tilt*dx*thick,y-tilt*dy*thick,z+thick),
                 (x+u*dx,y+u*dy,z+u*tilt),
                 (x-v*dy,y+v*dx,z),(x-u*dx,y-u*dy,z-u*tilt),
                 (x+v*dy,y-v*dx,z),
                 (x+tilt*dx*thick,y+tilt*dy*thick,z-thick)],
                self.leaf_faces,mat)

    def bush(self,g,x,y,z,r,h,n,red=False):
        rand=self.rng.uniform
        rho=self.rng.random
        # A dark, multi-lobed interior under individually oriented outer leaves.
        for j in range(14):
            a=tau*j/14
            ball(g,x+r*.327*cos(a),y+r*.327*sin(a),z-h*.041,r*.568,r*.569,h*rand(.735,.875),
                 self.palette[j%2],9,5)
        for j in range(n):
            a=rho()*tau
            t=rand(-.77,1.)
            k=rand(.824,.976)
            b=k*r*sqrt(1.-t*t)
            xyz=x+b*cos(a),y+b*sin(a),z+h*k*t
            mat=self.tip if red and t>.127 and rho()<.093 else self.rng.choice(self.palette)
            self.blade(g,xyz,a+rand(-.65,.65),t*.525-.393,rand(.042,.093),mat)

    def tree(self,g,x,y,scale=1.0,twig=False):
        """Irregular leaf clusters on tapering forks, pruned higher near the drive."""
        rand=self.rng.uniform
        p=Vector((x,y,.089))
        t=p+scale*Vector((rand(-.21,.19),rand(-.166,.178),2.17 if twig else 2.832))
        r=(.087 if twig else .143)*scale
        g.rod(p,t,r,self.bark,10,r2=r*.58)
        for j in range(7):
            angle=j*tau/7+rand(.11,.44)
            reach=rand(.65,1.14)
            s=p.lerp(t,.411+.09*j)
            q=t+scale*Vector((reach*cos(angle),reach*sin(angle),rand(-.152,1.03)))
            g.rod(s,q,r*.444,self.bark,8,r2=r*.202)
            for k in (-1,1):
                a=angle+k*rand(.31,.86)
                v=rand(.419,.81)
                tip=q+scale*Vector((v*cos(a),v*sin(a),rand(.287,1.025)))
                g.rod(q,tip,r*.233,self.stems,7,r2=r*.08)
                for n in range(3):
                    b=a+2.077*n+rand(-.43,.43)
                    e=tip+scale*Vector((.404*cos(b),.424*sin(b),rand(.08,.59)))
                    g.rod(tip,e,r*.084,self.stems,5,r2=r*.032)
                    wing=scale*rand(.403,.743)
                    h=wing*rand(.783,1.15)
                    # Scattered pointed leaves keep a loose silhouette at each little crown.
                    tint=self.rng.choice(self.palette[:4])
                    for i in range(4):
                        f=b+1.52*i
                        ball(g,e.x+wing*.27*cos(f),e.y+wing*.31*sin(f),e.z+h*rand(-.172,.204),
                             wing*.482,wing*.438,h*.58,tint,7,4)
                    for i in range(32 if twig else 56):
                        theta=rand(-pi,pi)
                        b0=rand(-.894,.97)
                        w=wing*rand(.61,1.)*sqrt(1.-b0*b0)
                        pos=(e.x+w*cos(theta),e.y+w*sin(theta),e.z+h*b0)
                        self.blade(g,pos,theta+rand(-.55,.62),b0-.44,rand(.068,.141)*scale,
                                   self.rng.choice(self.palette))


def install(study,m,red):
    _drive(study,m,red)
    g=Shape()
    green=Leaves(1397 if red else 1402)

    def hedge(x,y,r,h,count,red=False):
        g.rod((x,y,.092),(x,y,h+.112),.069*r,green.bark,7)
        green.bush(g,x,y,h+.112,r,h,count,red)

    if red:
        hedge(-5.231,-2.376,.559,.327,387)
        hedge(5.593,-1.944,.514,.365,348)
        for j in range(5):
            hedge(7.671+.411*j,-2.294-.467*j,.807,.927+.155*(j%3),439)
        hedge(.092,-7.433,.894,.687,1631,True)
        hedge(.154,-10.686,.774,.662,1084,True)
        green.tree(g,.064,-9.273,.98,True)
        green.tree(g,6.364,-3.042,1.09)
        green.tree(g,-6.947,-2.879,.987)
    else:
        green.tree(g,-5.121,-6.314,1.153)
        green.tree(g,-2.916,-4.087,1.077,True)
        green.tree(g,-6.57,-10.866,1.01,True)
        green.tree(g,-8.831,-8.55,1.33)
        green.tree(g,3.655,-3.445,1.16)
        green.tree(g,4.32,-10.835,1.291)
        green.tree(g,-.381,-22.56,1.132,True)
        hedge(-2.216,-22.291,1.049,.879,1213,True)
        hedge(1.719,-22.161,1.025,.834,1212,True)
        for j in range(7):
            hedge(-8.306,-11.373+j*.699,.635,.801+.139*(j%3),291)
        for j in range(8):
            hedge(-3.222-.604*j,-1.45-.095*(j%2),.566,.46+.132*(j%4),237)
        for j in range(6):
            hedge(-6.578+.665*j,-6.38+.083*(j%2),.643,.432+.169*(j%3),289)
        hedge(-2.784,-8.549,.447,.356,323)
        hedge(3.969,-3.521,.995,.786,922)
        hedge(3.442,-6.111,.971,.788,1061)
        hedge(3.323,-8.995,1.079,.826,1203,True)
        hedge(4.059,-11.958,.911,.603,858,True)
        for j in range(22):
            hedge(2.373+.386*(j%2),-2.726-.527*j,.338,.143,112)
    add(study,'前场','两翼树丛',g,'按路缘和墙面比例摆放树木。枝形、冠幅与季相用示意色。')
