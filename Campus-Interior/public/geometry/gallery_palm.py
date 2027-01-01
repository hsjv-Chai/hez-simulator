# SPDX-License-Identifier: GPL-3.0-or-later
"""Large palmate leaves and spent umbels beside the curving path, V53.

The individual lobes fold about their ridges. Tilt the petiole and
drop the lobe tips with respect to gravity. Do not use facing cards.
"""
from math import sin, cos, tau, pi
from random import Random
from mathutils import Vector
from kit import Shape, d, material
from gallery_surface import Finish, PREFIX
from gallery_grass import translucency
from gallery_verge import FATSIA
from survey_parts import require

UP = Vector((0.,0.,1.))
BASES = ((-18.113,1.061,.968,11),(-17.768,1.473,.822,7),(-18.489,1.217,.702,8))
LEAVES = ((.018,.059,.028),(.027,.082,.046),(.043,.107,.052),(.062,.135,.073),
          (.049,.09,.031),(.113,.163,.043))


def leaf_colour(i):
    colour = LEAVES[i]
    label = '掌叶深浅'+str(i+1)
    if PREFIX+label in d.materials:
        return d.materials[PREFIX+label]
    f = Finish(label,colour,.391+.021*(i%4))
    mottling = f.noise(13.,4.)
    fines = f.noise(178.,3.)
    texture = f.mul(f.ramp(mottling,.25,.72,.682,1.359),f.ramp(fines,.21,.74,.867,1.157))
    colour = f.mix(f.tint,f.node('CombineXYZ',texture,texture,texture).outputs[0])
    f.set('Base Color',colour)
    f.set('Specular IOR Level',.311)
    f.set('Subsurface Weight',.017)
    f.relief(f.add(f.mul(mottling,3.),fines),.00134,.274)
    translucency(f,colour,.175)
    return f.ready()


def head(g,at,r,m):
    a = [at+UP*r,at-UP*r]
    rim = [at+Vector((r*cos(i*tau/6),r*sin(i*tau/6),0.)) for i in range(6)]
    faces = []
    for i in range(6):
        j,k = 2+i,2+(i+1)%6
        faces.extend(((0,j,k),(1,k,j)))
    g.solid(a+rim,faces,m,range(len(faces)))


def cluster(g,root,s,stem,seed,rng):
    u = rng.uniform
    top = root+Vector((.028,-.071,.361))*s
    g.rod(root,top,.0061*s,stem,8,.003*s)
    for i in range(11):
        a = 2.39*i
        d = Vector((cos(a),sin(a),.186))
        fore = top-UP*(s*.0216*i)
        node = fore+d*(.044+.012*i)*s+UP*u(.036,.084)*s
        g.rod(fore,node,.0019*s,stem,5,.0011*s)
        head(g,node,.007*s,stem)
        for j in range(22):
            h = -.47+1.41*j/22.
            angle = 2.39996*j+i
            r = (1.-h*h)**.5
            end = node+Vector((r*cos(angle),r*sin(angle),h))*u(.018,.029)*s
            g.rod(node,end,.00061*s,stem,3,.00028*s)
            head(g,end,u(.0032,.0052)*s,seed[j%len(seed)])


def blade(g,heart,turn,slope,roll,length,lobes,mat,mid,rng):
    along = Vector((cos(turn),sin(turn),0.))
    across = UP.cross(along)
    u = along*cos(slope)+UP*sin(slope)
    n = u.cross(across)
    e = across*cos(roll)+n*sin(roll)
    curl = rng.uniform(.16,.44)
    half = lobes//2
    spread = rng.uniform(2.526,2.824)
    dv = spread/(half+.5)
    depth = rng.uniform(.261,.389)
    bias = rng.uniform(-.13,.13)
    pts = [heart]
    faces = []
    ridges = []
    layers = (.155,.325,.514,.678,.816,.916,1.)
    for l in range(-half,half+1):
        # The two outside lobes point back along the petiole. Narrow tips
        # precede a long, scalloped valley extending towards the leaf base.
        angle = dv*l
        radius = (1.-.463*abs(l/half)**1.641)*rng.uniform(.921,1.059)
        for j in range(-6,7 if l==half else 6):
            off = j/6.
            k = abs(off)
            b = angle+dv*off*.5
            x,y = cos(b),sin(b)
            perimeter = depth+(radius-depth)*(1.-.74*k**.723-.26*k**3.31)
            if j%2:
                perimeter += .017
            run = u*x+e*y
            first = len(pts)
            for level in layers:
                t = level*perimeter
                crest = .042*(1.-k)**2+.019*sin(3.*b+1.43)*level
                droop = curl*t*t+.087*t**5+level*t*bias*y
                p = heart+(run*t+n*(crest*t-sin(k*pi)*.029*t)-UP*droop)*length
                pts.append(p)
            if j==0:
                ridges.append([heart]+pts[first:first+5])
            if first==1:
                continue
            prev = first-len(layers)
            faces.append((0,prev,first))
            for m in range(len(layers)-1):
                a,b = prev+m,first+m
                faces.append((a,a+1,b+1,b))
    g.solid(pts,faces,mat,range(len(faces)))
    lift = n*(length*.00092)
    for rib in ridges:
        for i,(a,b) in enumerate(zip(rib,rib[1:])):
            g.rod(a+lift,b+lift,length*(.0049-.000812*i),mid,4,length*(.004088-.000812*i))


def install(st,garden):
    return group(st,garden.at,BASES,FATSIA,2811,True)


def group(st,sample,sites,label,tag,umbels):
    stem = material(PREFIX+'嫩梗',(.137,.171,.052),.56)
    mid = material(PREFIX+'叶肋',(.081,.145,.057),.483)
    bark = material(PREFIX+'老梗',(.078,.046,.021),.75)
    seed = [material(PREFIX+'伞梗籽'+str(i),c,.568) for i,c in
            enumerate(((.324,.34,.18),(.448,.475,.309),(.236,.283,.097)))]
    mats = [leaf_colour(i) for i in range(len(LEAVES))]
    rng = Random(tag)
    u = rng.uniform
    g = Shape()
    count = 0
    for i,(w,t,s,n) in enumerate(sites):
        root = Vector(sample(w,t,.049))
        top = root+s*Vector((-.079,.064,.915))
        elbow = root.lerp(top,.501)+s*Vector((.071,.005,0.))
        g.rod(root,elbow,.023*s,bark,9,.018*s)
        g.rod(elbow,top,.0181*s,bark,8,.0101*s)
        if i==0 and umbels:
            cluster(g,top,s,stem,seed,rng)
        for j in range(n):
            f = j/(n-1)
            turn = 2.39996*j+i*1.05
            direction = Vector((cos(turn),sin(turn),0.))
            anchor = elbow.lerp(top,f)
            tip = anchor+s*(direction*u(.271,.394)+UP*(.211*f+.012))
            bend = anchor.lerp(tip,.546)+UP*(s*.049)
            g.rod(anchor,bend,.0061*s,stem,7,.0043*s)
            g.rod(bend,tip,.0045*s,stem,7,.0034*s)
            turn += u(-.278,.278)
            blade(g,tip,turn,u(-.51,-.173)+f*.571,u(-.304,.281),
                  s*u(.268,.382),7 if j%3 else 9,mats[rng.randrange(5) if f<.83 else rng.choice((2,3,4,5))],mid,rng)
            count += 1
        for j in range(4):
            k = elbow.lerp(top,(j+.4)*.25)
            g.rod(k,k+Vector((.021*cos(j*2.4),.021*sin(j*2.4),-.033))*s,.006*s,bark,6,.0043*s)
    ob = st.add('弧路·地被',label,g,note='弧路和木廊近旁的掌状叶。仅在实拍可辨处加浅色球形花序，品种未核。')
    ob['叶片数'] = count
    require(count==sum(row[-1] for row in sites),label)
    return ob
