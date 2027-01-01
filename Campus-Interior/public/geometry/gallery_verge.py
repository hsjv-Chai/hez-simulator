# SPDX-License-Identifier: GPL-3.0-or-later
"""Winter planting in front of the music hall in 31.

The palmate leaves, clipped planting and strap leaves are distinguishable in
V53 between the red paving and the steps. Model their habits, not a
botanical identification. Individual stems and distribution are estimates.
"""
from math import atan2, sin, cos, pi
from random import Random
from mathutils import Matrix, Vector
from kit import bpy, scene
from survey_parts import require
from gallery_surface import PREFIX
from gallery_fittings import TAG
from gallery_grass import collider, populate, tuft
from gallery_approach import (frame, bank_row, rim, lower, FEET, PAIRS,
                              POSTS, GREEN, CULTURE)
from gallery_cheek import BED

# (station, offset) on the swept lawn. Anchor heights are cast against the
# stored mesh; a continuous analytic surface alone leaves roots in mid-air.
CANOPIES = (
    ('坡中斜树',.961,1537,3,.102,1.374,4.989,.59),
    ('转角后树',-.912,384,1,.189,1.957,6.804,.63),
    ('大叶旁',-.073,147,0,.325,1.874,7.242,.82),
    ('石旁双叉',1.12,352,2,.268,1.676,6.827,.73),
    ('落叶下坡',.378,1058,3,.208,1.261,5.718,.72),
    ('灯后低叉',-1.971,511,1,.146,1.081,5.516,.76),
    ('转角三叉',2.121,775,0,.198,1.176,5.346,.86),
    ('阶前小树',2.659,426,2,.122,1.583,5.947,.59))
FOOTINGS = ((-26.248,2.168),(-22.616,3.829),(-18.853,3.689),
            (-13.054,2.105),(-6.032,1.939),(-1.717,1.395),
            (2.536,1.950),(4.251,2.542))
FATSIA = '掌状叶丛与白绿花序'


class Planting:
    def __init__(self):
        bpy.context.view_layer.update()
        sc = scene('31')
        self.bank = collider(sc.objects[TAG+GREEN])
        self.bed = collider(sc.objects[TAG+CULTURE])
        self.matrix = frame()
        self.angle = self.matrix.to_euler().z
        self.trees = [self.at(w,t) for w,t in FOOTINGS]
        self.rocks = [(*self.at(w,t,.035),a,b,c,d) for w,t,a,b,c,d in (
            (-27.71,1.739,.431,.322,.254,-.874),
            (-27.41,1.895,.302,.287,.172,-.393),
            (-13.942,1.485,.514,.341,.283,1.451),
            (-13.768,1.159,.273,.244,.158,-.174),
            (-5.229,3.174,.305,.235,.189,1.671))]
        self.sedges = []
        self.regular = []
        self.purple = []
        self.narrow = []
        self.understory()
        self.planters()

    def garden(self,x,v,yard=False):
        ground = self.bed if yard else self.bank
        wx,wy,_ = self.matrix @ Vector((float(x),-float(v),0.))
        p,n,_,_ = ground(wx,wy)
        return p,n

    def at(self,w,t,buried=.013):
        x,v,_ = bank_row(w,t)
        p,n = self.garden(x,v)
        require(p and n.z>.67,'Unseated planting '+str((w,t)))
        return p.x,p.y,p.z-buried

    def understory(self):
        rng = Random(93901)
        u = rng.uniform
        # Rounded, taller clipped specimens beyond two of the lights.
        for w,t,a,b,c,yaw in (
                (-28.576,1.169,.642,.712,.641,.67),
                (-23.29,2.157,.794,.792,.671,-1.78),
                (-25.536,4.771,1.034,.672,.57,-.58),
                (-24.272,4.635,.805,.713,.54,-1.217),
                (-22.914,4.674,.757,.695,.51,-.78),
                (-21.237,4.114,1.057,.577,.437,-.90),
                (-20.131,3.97,.862,.616,.457,-1.07),
                (-2.471,2.953,.891,.653,.579,-1.25),
                (-1.378,2.668,.942,.711,.569,-.794),
                (.759,3.071,1.212,.692,.532,-1.19),
                (1.196,3.861,.758,.674,.592,-1.07),
                (4.978,3.948,.491,.514,.43,-1.07)):
            self.regular.append((*self.at(w,t),a,b,c,yaw))
        for w,t in ((-10.41,3.816),(-9.573,3.574),(-8.962,3.616),(-8.311,3.671),
                    (-7.531,3.171),(-6.853,3.565),(-6.075,3.167)):
            self.purple.append((*self.at(w,t),u(.456,.637),u(.37,.56),u(.245,.39),u(-1.,1.)))
        # A band of tufted plants below the large crown thins near the
        # exposed roots. Preserve the separate pairs growing around rocks.
        for w,t,r,s,n,k in ((-27.49,1.595,.274,.038,6,1.29),(-20.04,1.46,.77,.63,22,1.71),
                            (-18.96,2.84,1.48,1.291,46,1.94),(-17.11,2.942,1.12,1.18,26,1.859),
                            (-15.469,3.27,.973,1.33,25,1.45),(-14.366,2.356,.74,.73,21,1.41),
                            (-14.217,1.04,.603,.352,14,1.74),(-13.339,1.739,.68,.82,11,1.66),
                            (-13.061,1.156,.72,.649,11,1.16),(-12.29,3.22,.828,.543,9,.91),
                            (-10.934,1.541,.368,.189,4,.665),(-6.013,1.687,.478,.616,9,.79),
                            (-3.817,1.875,1.149,.578,21,1.26),(-1.859,2.796,.724,.614,10,.986)):
            for i in range(n):
                a = 2.39996*i+u(-.38,.38)
                d = ((i+.5)/n)**.5
                x,y = w+r*d*sin(a),t+s*d*cos(a)
                if any((x-b)**2+(y-c)**2<.108 for b,c in FOOTINGS+POSTS):
                    continue
                self.sedges.append((*self.at(x,y,.006),k*u(.693,1.351),u(-pi,pi)))

    def planters(self):
        rng = Random(61414)
        u = rng.uniform
        for j,(a,b) in enumerate(PAIRS):
            start,stop = FEET[a][1][1],FEET[b][0][1]
            # The first two sections carry pruned stems above a small
            # carpet of weeds. The one beside the big palm is strap-leaf.
            if j!=2:
                count = (10,11,0,12)[j]
                till = stop if j!=3 else stop-1.39
                for i in range(count):
                    v = start+.319+(till-start-.634)*i/(count-1)
                    dx = (rim(v+.01)[0]-rim(v-.01)[0])*50.
                    x = rim(v)[0]+u(.536,.593)*(1+dx*dx)**.5
                    p,n = self.garden(x,v,True)
                    require(p and p.z>BED-.11,'Planter root')
                    self.narrow.append((p.x,p.y,p.z-.008,
                                        u(.299,.417),u(.211,.321),u(.191,.311),
                                        self.angle+atan2(-1.,dx)+u(-.31,.31)+(pi if i%3==2 else 0.)))
            n = int((stop-start)*6.71)
            for i in range(n):
                v = start+.21+(stop-start-.42)*(i+u(-.25,.25))/n
                low = j==2 or j==3 and v>stop-1.487
                for strip in range(5 if low else 2):
                    x = rim(v)[0]
                    x += .308+(lower(v)-x-.516)*(strip+u(-.235,.235))/4.
                    p,norm = self.garden(x,v+u(-.107,.107),True)
                    if p:
                        scale = u(.815,1.291) if low else u(.19,.561)
                        self.sedges.append((p.x,p.y,p.z-.006,scale,u(-pi,pi)))

    def grass(self,st):
        col = st.group('可隐藏·短草')
        base = next(o for o in col.objects if o.get('丛数'))
        tree = base.modifiers[0].node_group
        mat = base.data.materials[0]
        units = (276,345,255,193,46,38)
        sets = [[] for n in units]
        up = Vector((0.,0.,1.))
        rng = Random(1198)
        u = rng.uniform
        for i in range(184):
            w = -35.271+i*.222
            for j in range(26):
                t = .316+j*.213
                x,v,_ = bank_row(w+u(-.079,.079),t+u(-.058,.058))
                p,n = self.garden(x,v)
                if not p or p.z<.159 or n.z<.72:
                    continue
                h = sin(2.161*x+2.366*sin(3.1*v))+sin(4.127*v-1.216*x)
                if u(0.,1.)>.848+h*.186:
                    continue
                size = u(.511,.872)+.16*h
                width = u(.896,1.1) if j else .776
                r = up.rotation_difference(n).to_matrix() @ Matrix.Rotation(u(-pi,pi),3,'Z')
                sets[rng.randrange(4)].append((p,tuple(r.to_euler()),(width,width,size)))
            for t in (.167,.223):
                for k in range(4):
                    if rng.random()<.257:
                        continue
                    x,v,_ = bank_row(w+.054*k,t)
                    p,n = self.garden(x,v)
                    if not p or p.z<.175:
                        continue
                    r = up.rotation_difference(n).to_matrix() @ Matrix.Rotation(u(-pi,pi),3,'Z')
                    sets[rng.randrange(4,6)].append((p,tuple(r.to_euler()),(.79,.79,u(.51,1.15))))
        for i,(pts,n) in enumerate(zip(sets,units)):
            me = tuft(110+i,n,mat)
            me.name = PREFIX+'地被丛·弧路'+str(i)
            populate(st,col,tree,me,pts)
        return dict(instances=sum(map(len,sets)),sources=len(units),
                    blades=sum(len(group)*n for group,n in zip(sets,units)))

    def autumn(self,leaves):
        """Small windrows on either side of the stone. No exam clutter."""
        from gallery_approach import PAVING, lane_foot, normal
        paving = collider(scene('31').objects[TAG+PAVING])
        rng = Random(61194)
        u = rng.uniform
        count = 0
        for w,r,m in ((-28.,.85,48),(-20.114,1.87,136),(-16.893,1.253,122),
                      (-14.113,1.488,110),(-7.01,1.472,43),(-3.61,1.334,25),(1.106,1.711,52)):
            for i in range(m):
                v = rng.gauss(w,r)
                if not -34.957<v<4.924:
                    continue
                if rng.random()<.825:
                    t = u(.194,2.716)
                    x,y,_ = bank_row(v,t)
                    p,n = self.garden(x,y)
                    lift = u(.009,.021)
                else:
                    q = lane_foot(v)+normal(lane_foot,v)*(.038+.613*rng.random()**3.192)
                    x,y,_ = self.matrix @ Vector((float(q[0]),-float(q[1]),0.))
                    p,n,*_ = paving(x,y)
                    lift = .0011
                if p and n.z>.947:
                    leaves.leaf(p.x,p.y,p.z+lift,u(.037,.117),u(.015,.435),u(-pi,pi))
                    count += 1
        return count
