# SPDX-License-Identifier: GPL-3.0-or-later
"""Freestanding lobby containers. Plant types and the hidden pots are approximate."""
from math import sin, cos, tau, pi
from random import Random
from mathutils import Vector

from kit import Shape
from survey_parts import colour, grain, place
from garden_furnishings import _pot, _skin, _greenery, _leaf

UP=Vector((0.,0.,1.))
# Surveyed visible bases. The first flowers curve from the display towards
# the bench. The northern pots continue behind the open frosted leaf.
WINDOW=((-104.566,145.788),(-104.855,145.75),(-105.077,145.74),(-105.38,145.66),
        (-105.56,145.511),(-105.839,145.364),(-106.02,145.18),(-106.205,144.94))
RECESS=tuple((-106.656+i*.264,151.383+.009*sin(i*3.)) for i in range(10))
SHADE=((-104.369,145.306),(-104.774,145.312),(-105.207,145.203),
       (-105.594,145.028),(-105.878,144.673),(-106.07,144.298))
GREEN=tuple((-106.521+i*.431,151.796+.009*cos(i*4.)) for i in range(6))
TREE=(-104.967,144.291)
NOTE=('窗边与北面墙凹的盆花。白盆青花、红色佛焰苞、后排阔叶和弧形树冠按轮廓近似，'
      '遮挡处盆数、树种和姿态为估计。')


def _ray(t):
    return Vector((cos(t),sin(t),0.))


def _blade(g,p,stem,az,length,half,rise,bow,roll,m,spathe=False):
    """Cordate base, rolled margins and arched tip with a raised midrib."""
    along,cross=_ray(az),_ray(az+pi/2)
    rows=[]
    # The lobes extend behind the midrib origin without folding over it.
    for t,w,f in ((.0,.56,.248),(.117,.897,.138),(.341,1.,.026),
                  (.564,.826,.0),(.801,.513,.0),(.953,.161,.0),(1.,.033,.0)):
        mid=stem+along*(t*length)+UP*(t*rise+4.*t*(1.-t)*bow)
        tilt=roll*(.3+.7*t)
        across=cross*cos(tilt)+UP*sin(tilt)
        row=[]
        for k in (-1.,-.51,0.,.51,1.):
            a=abs(k)
            z=half*(-.124*a+.21*a*a if spathe else -.327*a+.121*a*a)
            offset=across*(half*k)-along*(f*length*a)+UP*(z+.039*half*sin(t*8.+k)*a)
            row.append(mid+offset*w)
        rows.append(row)
    _skin(g,rows,m,p['霞红'] if spathe else p['背绿'],.00073 if spathe else .00051)
    if not spathe:
        for j in range(4):
            g.rod(rows[j][2],rows[j+1][2],half*(.021-j*.003),p['叶脉'],5,half*(.018-j*.003))


def _flowers(g,p,rng,base,view):
    r=rng.uniform(.093,.107)
    h=r*rng.uniform(1.353,1.484)
    soil=_pot(g,p,*base,0.,r,h,p['瓷白'])
    # Fine blue border, abstract pointed motifs. No printed marks.
    for i in range(3):
        a=view+tau*i/3.
        for j in (-1,1):
            g.rod(soil+_ray(a)*(.775*r)-UP*(h*.58),
                  soil+_ray(a+j*.26)*(.873*r)-UP*(h*.302),r*.045,p['青釉'],6,r*.012)
    g.rod(soil-UP*(h*.106),soil-UP*(h*.084),r*.947,p['青釉'],16)
    for i in range(10):
        a=view+2.398*i+rng.uniform(-.178,.178)
        reach=r*rng.uniform(.332,.957)
        foot=soil+_ray(a)*(.21*r)
        end=soil+_ray(a)*reach+UP*r*rng.uniform(.864,2.354)
        g.rod(foot,end,.00238,p['深叶'],6,.0017)
        _blade(g,p,end,a,r*rng.uniform(.961,1.344),r*rng.uniform(.481,.687),
               r*rng.uniform(-1.121,.216),r*.214,rng.uniform(-.626,.634),
               p[rng.choice(('透叶','深叶','透叶','新叶'))])
    for i in range(3):
        a=view+2.39*i+rng.uniform(-.496,.48)
        end=soil+_ray(a)*rng.uniform(.047,.112)+UP*r*rng.uniform(2.371,3.693)
        g.rod(soil+_ray(a)*.031,end,.0027,p['透叶'],6,.002)
        az=view+pi+.71*(i-1.)
        _blade(g,p,end,az,r*.698,r*.632,r*rng.uniform(.53,.92),r*.127,
               rng.uniform(-.85,.76),p[rng.choice(('朱红','红苞','霞红'))],True)
        tip=end+UP*r*.682-_ray(az)*r*.227
        g.rod(end,tip,.00497,p['金黄'],8,.0029)


def _bush(g,p,rng,base,h):
    r=.174*rng.uniform(.951,1.039)
    soil=_pot(g,p,*base,0.,r,.289,p['瓷白'])
    # Three upright growing points, each with a succession of nodal leaves.
    for i in range(3):
        a=i*2.096+rng.uniform(-.155,.137)
        v=soil+_ray(a)*.038
        for j in range(7):
            t=(j+1)/7.
            az=a+2.383*j+rng.uniform(-.263,.4)
            node=soil+UP*(h*t)+_ray(a)*(.041+t*.045)+_ray(az)*.014
            g.rod(v,node,.0053,p['深叶'],6,.0045)
            v=node
            petiole=v+UP*.038+_ray(az)*rng.uniform(.027,.067)
            g.rod(v,petiole,.0034,p['透叶'],6,.0021)
            _blade(g,p,petiole,az,rng.uniform(.137,.198),rng.uniform(.078,.108),
                   rng.uniform(-.242,.003)+.077*t,rng.uniform(.055,.106),
                   rng.uniform(-.68,.56),p[rng.choice(('透叶','深叶','阴叶','深叶'))])


def _crown(g,p,rng):
    """Layered compound leaves on arcing, subdivided woody shoots."""
    soil=_pot(g,p,0.,0.,0.,.244,.399,p['陶褐'])
    shoulder=soil+Vector((.046,-.037,.721))
    g.rod(soil,shoulder,.032,p['皮'],10,.022)
    for i in range(9):
        az=i*2.399+rng.uniform(-.26,.24)
        radius=.219+.045*i
        height=1.91-.0078*i*i
        start=shoulder-UP*(.044*i)
        pole=_ray(az)*radius
        tip=pole+UP*height
        last=start
        for j in range(1,6):
            t=j/5.
            w=start.lerp(tip,t)+UP*(.132*4.*t*(1.-t))
            g.rod(last,w,.014-.0015*j,p['皮'],7,.0127-.0015*j)
            last=w
            if j<2:
                continue
            for k in (-1,1):
                a=az+k*rng.uniform(.56,1.178)
                node=w+_ray(a)*rng.uniform(.097,.232)+UP*rng.uniform(-.106,.066)
                g.rod(w,node,.0047,p['枝'],6,.0024)
                for q in range(7):
                    angle=a-.814+q*1.147
                    reach=rng.uniform(.073,.164)
                    _leaf(g,p,node,angle,reach,rng.uniform(-.147,.054),
                          rng.uniform(.019,.067),.273*reach,
                          p[rng.choice(('透叶','深叶','深叶','新叶'))],
                          rng.uniform(-.719,.712),n=4)

    # Low, pendant extremities overlap the back row in the front elevation.
    for target in ((.549,.552,1.141),(.593,.324,1.289),(-.741,.195,1.086),
                   (-.535,.337,1.429),(-.663,-.057,1.253)):
        end=Vector(target)
        prev=shoulder
        for j in range(1,7):
            t=j/6.
            pos=shoulder.lerp(end,t)+UP*.632*sin(pi*t)
            g.rod(prev,pos,.009-.00086*j,p['枝'],7,.0085-.00086*j)
            prev=pos
            if j>=3:
                for a in range(6):
                    az=a*2.4+j
                    _leaf(g,p,pos,az,rng.uniform(.082,.117),rng.uniform(-.147,-.027),
                          rng.uniform(.037,.064),rng.uniform(.033,.049),p['透叶' if a<4 else '深叶'],
                          rng.uniform(-.591,.539),n=4)


def install(st,key,put,z):
    p={}
    key+='盆花·'
    _greenery(key,p)
    for k,c,r in (
        ('瓷白',(.686,.708,.724),.243),('青釉',(.033,.093,.315),.28),
        ('陶褐',(.177,.123,.069),.591),('花土',(.048,.028,.019),.903),
        ('枝',(.137,.14,.055),.68),('皮',(.113,.073,.044),.759),
        ('朱红',(.782,.056,.039),.284),('金黄',(.876,.514,.039),.422)):
        p[k]=colour(key+k,c,r)
    grain(p['花土'],233,.0026,.677)
    grain(p['皮'],142,.0013,.52,(1.,1.,.26))
    rng=Random(7137)
    for name,pts in (('北面盆花',RECESS),('窗侧盆花',WINDOW),('北墙阔叶',GREEN),('窗内阔叶',SHADE)):
        x,y=pts[0]
        g=Shape()
        for i,(u,v) in enumerate(pts):
            base=(u-x,v-y)
            if pts is WINDOW or pts is RECESS:
                _flowers(g,p,rng,base,pi*.687 if pts is WINDOW else -pi/2)
            else:
                _bush(g,p,rng,base,rng.uniform(.603,.714) if pts is GREEN else rng.uniform(.488,.582))
        put(st,name,g,place(x,y,z),'盆花',NOTE)
    g=Shape()
    _crown(g,p,rng)
    put(st,'窗下弧冠',g,place(*TREE,z),'盆花',NOTE)
