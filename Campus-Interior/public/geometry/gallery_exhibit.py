# SPDX-License-Identifier: GPL-3.0-or-later
"""Movable displays at the bamboo court. The two observed layouts are alternatives."""
from math import atan2, cos, pi, sin
from mathutils import Matrix, Vector
from kit import Shape, d, scene
from gallery_cases import rim, splice
from gallery_fittings import TAG, disc, face, finish
from survey_parts import beam, place, require, transform

FLOOR = .88543
CURRENT = '临展可隐藏'
EARLIER = '临展旧照可选'
RACK = '白展架·'
SIGN = '折页架与绿色指示板'
OLD = ('白底红边','青绿展面')
# Frame centres, in fractions of bays I1-I2 and I2-I3, from both sides.
# The last five share a shorter model bay. Distribute the compression over
# the five sheets so none disappears behind a post at the join.
CENTRES = ((.221,.353,.486,.637,.768,.905),(.057,.188,.313,.483,.650))
TURN = (-.012,-.022,.119,-.092,.072,-.062,.091,.042,.028,.028,-.028)


def line(earlier=False):
    """A mitered line parallel to the actual seat fronts in each bay."""
    from gallery_sweep import pair_locations
    sites = pair_locations()
    ends = [v for _,v in sites]
    normals = []
    for a,b in zip(ends,ends[1:]):
        u = (b-a).normalized()
        normals.append(Vector((u.y,-u.x)))
    centres = []
    for j,(o,i) in enumerate(sites):
        a,b = normals[max(j-1,0)],normals[min(j,len(normals)-1)]
        normal = (a+b).normalized()
        # Seat front is 0.61 m off the axis. The wide shoe
        # determines the minimum offset. Never scale its depth with the bay.
        width = (o-i).dot(normal)
        depth = (min(.943,max(.872,.205*width)) if earlier else
                 min(.728,max(.701,.156*width)))
        centres.append(i+normal*(depth/normal.dot(b)))
    return centres,sites


def placements():
    from gallery_sweep import ST
    stations = ST[1:]
    centres,sites = line()
    earlier,_ = line(True)
    def at(s):
        j = next(k for k,x in enumerate(stations[1:]) if x>=s)
        return earlier[j].lerp(earlier[j+1],float((s-stations[j])/
                                                  (stations[j+1]-stations[j])))
    def fit(a,b,opening=0.,yaw=0.):
        w = (b-a).length-opening
        mid = (a+b)*.5
        mat = place(*mid,FLOOR,atan2(b.y-a.y,b.x-a.x)+yaw)
        return mat,w

    # Independent folding frame, measured from the first inner post.
    near = sites[1][1]
    tangent = (sites[2][1]-near).normalized()
    normal = Vector((tangent.y,-tangent.x))
    depth = (sites[1][0]-near).dot(normal)
    # The rear bar crosses the low strip at I1. Both skids rest clear of it.
    origin = near-.417*tangent+max(.837,.187*depth)*normal
    stand = place(*origin,FLOOR,atan2(tangent.y,tangent.x)-.123)
    paper = []
    for j,mids in enumerate(CENTRES,1):
        start,end = (.155,.981) if j==1 else (.012,.75)
        # Orthogonal spacing stays nearly uniform on the shorter arc.
        t = .54 if j==1 else .092
        cuts = [start]
        for k,(a,b) in enumerate(zip(mids,mids[1:]),1):
            uniform = start+(end-start)*k/len(mids)
            cuts.append(uniform+t*((a+b)*.5-uniform))
        cuts.append(end)
        for lo,hi in zip(cuts,cuts[1:]):
            a,b = [centres[j].lerp(centres[j+1],f) for f in (lo,hi)]
            angle = TURN[len(paper)]
            mat,w = fit(a,b,.023+.34*abs(angle),angle)
            # Allow the few turned panels extra space beside the seat feet.
            mat = mat@place(0,-.38*abs(angle),0)
            paper.append((mat,w))
    alternate = []
    for first,last,count in ((5.19,10.346,10),(10.346,21.365,14)):
        pts = [at(first+(last-first)*k/count) for k in range(count+1)]
        alternate.append([fit(a,b,.064) for a,b in zip(pts,pts[1:])])
    return stand,paper,alternate


class Inks:
    def __init__(self):
        self.al = finish('展架银灰铝',(.582,.601,.602),.325,.538)
        self.trim = finish('展架亮边',(.82,.83,.815),.27,.317)
        self.base = finish('展架锌灰脚',(.384,.452,.493),.413,.361)
        self.sheet = finish('展面冷白',(.891,.905,.93),.82,glow=.082)
        self.reverse = finish('板背淡紫灰',(.655,.604,.681),.768)
        self.words = finish('印样青墨',(.077,.102,.127),.77)
        self.grey = finish('印样雾灰',(.323,.381,.431),.788)
        self.rule = finish('印样浅蓝灰',(.684,.745,.803),.809)
        self.blue = finish('展版浅蓝',(.223,.493,.79),.781)
        self.blue2 = finish('展版钢青',(.069,.181,.398),.762)
        self.warm = finish('展版杏黄',(.941,.614,.222),.777)
        self.russet = finish('印样橘红',(.785,.199,.114),.78)
        self.mint = finish('印样水绿',(.386,.822,.598),.706)
        self.jade = finish('印样湖绿',(.021,.312,.21),.751)
        self.pine = finish('印样深松绿',(.019,.112,.066),.71)
        self.bottle = finish('印样墨绿',(.011,.057,.034),.707)
        self.old = finish('旧展架孔雀绿',(.062,.323,.274),.69)
        self.gold = finish('印样明黄',(.967,.754,.269),.721)


def lines(g,x,z,w,y,h,count,ink,seed=0):
    """Print rhythm only. No characters, portraits, names or QR patterns."""
    for k in range(count):
        f = (seed*17+k*11+k*seed*3)%13
        width = w*(.91+.007*f if k+1<count else .42+.033*f)
        split = width*(.28+.017*f)
        y0 = z-k*h
        if (k+seed)%3 or width<.133:
            g.box(x+width/2,-y,y0,width,.0016,h*.319,ink)
        else:
            g.box(x+split/2,-y,y0,split,.0016,h*.319,ink)
            g.box(x+(split+width+.016)/2,-y,y0,width-split-.016,.0016,h*.319,ink)


def tile(g,x,z,w,h,y,t,k):
    """Small geometric diagrams stand in for the printed illustrations."""
    a,b,c = ((t.blue,t.mint,t.blue2),(t.warm,t.russet,t.words),
             (t.rule,t.jade,t.pine),(t.blue2,t.blue,t.rule),
             (t.mint,t.warm,t.jade))[k%5]
    g.box(x,-y,z,w,.002,h,a)
    mode = (k+k//5)%4
    if mode==0:
        disc(g,x+w*.285,z+h*.206,min(w,h)*.136,y+.0005,y+.0021,t.gold,10)
        for j,ink in enumerate((b,c)):
            edge = [(-.5,-.5),(.5,-.5),(.5,.07-j*.26),(.29,.18-j*.21),
                    (.092,-.139-j*.135),(-.248,.304-j*.21),(-.5,.116-j*.29)]
            face(g,[(x+dx*w,z+dz*h) for dx,dz in edge],y+.0005,y+.0026+j*.0014,ink)
    elif mode==1:
        for j in range(4):
            v = (.25,.46,.68,.534)[(j+k//3)%4]
            g.box(x+(j-1.5)*.216*w,-y-.0014,z+h*(v*.5-.39),
                  w*.139,.0016,h*v,b if j%3 else c)
    elif mode==2:
        g.box(x+w*.093,-y-.0013,z-h*.188,w*.814,.0013,h*.364,b)
        g.box(x-w*.239,-y-.0025,z-h*.094,w*.28,.0013,h*.721,c)
        g.box(x+w*.136,-y-.0025,z+h*.191,w*.413,.0013,h*.099,c)
    else:
        for j in (-1,1):
            g.box(x+j*.212*w,-y-.0014,z,.381*w,.0017,.721*h,b if j==1 else c)
        g.box(x,-y-.0027,z-.21*h,w*.817,.0014,h*.143,a)
        g.box(x+w*.204,-y-.0027,z+.133*h,w*.173,.0014,h*.17,t.sheet)


def upright(w,i,t,m):
    """Rounded one-piece pull handle, slip sheet, brackets and floor shoe."""
    g = Shape()
    side = w*.5
    # Rolled edges of the continuous low metal plinth.
    profile = [(-.177,0.),(.062,0.),(.062,.022),(.054,.026),(.048,.048),
               (-.107,.048),(-.139,.026),(-.177,.022)]
    g.shell([(-side,y,z) for y,z in profile],[(side,y,z) for y,z in profile],t.base)
    g.box(0,-.16,.024,w,.031,.004,t.al)
    g.box(0,-.021,.058,w-.024,.114,.023,t.base)
    def bent(r):
        end = side-.084
        points = [(end+r,.046)]
        for sign in (1,-1):
            for k in range(7):
                a = (k+(0 if sign==1 else 6))*pi/12
                points.append((sign*end+r*cos(a),2.246+r*sin(a)))
        return points+[(-end-r,.046)]
    face(g,bent(.084)+bent(.051)[::-1],-.018,.019,t.al)
    face(g,bent(.079)+bent(.074)[::-1],.018,.021,t.trim)
    for s in (-1,1):
        x = (side-.018)*s
        g.box(x,-.003,.084,.036,.064,.068,t.al)
        g.box(x,-.012,.121,.033,.047,.018,t.trim)
        for z in (.098,.176,2.151):
            disc(g,x,z,.0069,.017,.036,m.bronze,9)
            disc(g,x,z,.004,.035,.038,t.trim,8)
    g.box(0,.0,1.177,w-.061,.029,1.998,t.reverse)
    g.box(0,-.016,1.17,w-.064,.012,1.998,t.sheet)
    g.box(0,-.014,.13,w-.059,.019,.104,t.pine)
    g.box(0,-.013,2.173,w-.06,.028,.016,t.trim)
    g.box(0,.017,.134,w-.06,.019,.096,t.bottle)
    for s in (-1,1):
        disc(g,(side-.093)*s,.129,.013,.023,.027,t.gold,10)
        g.box((side-.04)*s,.015,1.126,.019,.006,2.093,t.base)
    lines(g,-side+.123,.13,min(.18,w*.27),.024,.022,1,t.mint,5)
    g.box(0,.024,2.142,w-.07,.02,.027,t.al)
    g.box(0,.024,.204,w-.07,.02,.027,t.al)

    edge = side-.063
    left = -edge
    span = 2*edge
    # Quiet upper band, institutional roundel and a page-specific accent.
    accent = (t.jade,t.russet,t.blue2,t.blue2,t.russet,t.warm,t.words,
              t.russet,t.blue,t.blue2,t.jade)[i]
    g.box(-.13*span,-.0226,2.09,.74*span,.002,.023,t.words)
    lines(g,left,2.039,.685*span,.0228,.026,2,t.grey,i)
    for r,y,ink in ((.052,.0234,t.pine),(.043,.0248,t.sheet),(.021,.0262,accent)):
        disc(g,edge-.054,2.075,r,y-.0016,y+.001,ink,14)
    g.box(0,-.0227,1.968,span,.002,.005,t.rule)
    if i==0:
        g.box(0,-.0227,1.729,span,.002,.139,t.mint)
        for k in range(11):
            h = (.047,.089,.118,.064,.101)[k%5]
            g.box(left+span*(k+.5)/11,-.0244,1.771+h*.5,span*.071,.0019,h,t.rule)
        g.box(edge-.105,-.026,1.826,.037,.002,.274,t.jade)
        lines(g,left,1.902,.48*span,.026,.024,4,t.words,2)
    elif i==3:
        tile(g,.056*span,1.847,.73*span,.149,.023,t,1)
        g.box(0,-.0228,1.334,span,.002,.838,t.blue)
        for k in range(3):
            tile(g,span*(k-1)*.316,1.62,span*.276,.168,.0245,t,k+3)
            lines(g,left+span*(.049+.315*k),1.478,span*.243,.0247,.038,7,t.blue2,2*k)
        g.box(.124*span,-.0248,1.092,.67*span,.002,.081,t.sheet)
        tile(g,.0,.698,span,.347,.023,t,3)
        lines(g,left,.474,span,.0228,.031,8,t.grey,i)
        return g
    else:
        lines(g,left,1.904,span*.622,.0228,.03,5,t.words,i+4)
        if i in (2,4,6,8):
            tile(g,.346*span,1.82,.281*span,.191,.023,t,i-2)
        else:
            g.box(.349*span,-.0227,1.827,.161*span,.002,.144,t.warm if i==5 else t.rule)
    for j in range(4):
        z = 1.583-.341*j
        g.box(left+.14*span,-.0226,z,span*.28,.002,.027,accent if j==0 else t.words)
        g.box(.174*span,-.0226,z,span*.639,.002,.004,t.rule)
        if (i,j) in ((2,1),(4,1),(6,3),(8,2),(9,1)):
            for k in range(3):
                tile(g,(k-1)*.326*span,z-.129,.296*span,.174,.023,t,3*i+k)
                lines(g,left+(.035+.326*k)*span,z-.25,.274*span,.0228,.03,2,t.grey,i+k)
        elif (j+i)%3==0:
            tile(g,-.328*span,z-.146,.329*span,.197,.023,t,i+j)
            lines(g,left+.366*span,z-.06,.624*span,.0228,.033,7,t.grey,i+j)
        else:
            lines(g,left,z-.061,.454*span,.0228,.033,7,t.grey,i+j)
            lines(g,.011,z-.061,.452*span,.0228,.033,6+j%2,t.grey,i+j+2)
    g.box(0,-.0227,.229,span,.002,.011,accent)
    return g


def notice(g,t):
    """Blocked-out bilingual hierarchy and three icons on the green sign."""
    g.box(0,.0,.686,1.043,.018,1.372,t.sheet)
    g.box(0,-.01,1.191,1.021,.003,.335,t.bottle)
    g.box(0,-.01,.172,1.021,.003,.318,t.pine)
    g.box(0,-.012,.028,1.021,.002,.034,t.words)
    for k in range(4):
        x = -.456+.101*k
        for j in range(4):
            first = .019+.006*((k*3+j*7)%6)
            off = .007*((k+2*j)%3)
            g.box(x+off+first*.5,-.0125,1.302-j*.018,first,.002,.01,t.sheet)
            if k+j!=4:
                g.box(x+.071,-.0125,1.302-j*.018,.012+.003*((k+j)%4),.002,.01,t.sheet)
    g.box(.346,-.0126,1.284,.207,.002,.024,t.gold)
    g.box(-.224,-.0126,1.198,.437,.002,.022,t.mint)
    lines(g,-.443,1.149,.722,.0124,.038,3,t.sheet,3)
    for x,w in ((-.452,.456),(.091,.335)):
        g.box(x+w*.217,-.0097,.966,w*.434,.002,.028,t.pine)
        lines(g,x,.908,w,.0098,.041,4,t.words,8 if x<0 else 4)
    for j,x in enumerate((-.315,.0,.315)):
        g.box(x,-.01,.672,.258,.003,.094,(t.pine,t.jade,t.bottle)[j])
        if j<2:
            for k in range(1+j*2):
                a = x+(k-j)*.075
                face(g,[(a-.021,.675),(a,.705),(a+.021,.675),(a,.645)],.011,.013,t.mint)
        else:
            g.box(x,-.012,.689,.153,.002,.011,t.sheet)
            g.box(x,-.012,.656,.1,.002,.019,t.mint)
        lines(g,x-.108,.583,.241,.0098,.037,3,t.words,j+2)
    for x in (-.446,.061):
        lines(g,x,.425,.376,.0098,.031,3,t.pine,1)
    g.box(-.086,-.012,.185,.727,.002,.145,t.sheet)
    for x in (-.419,-.052):
        lines(g,x,.219,.307,.014,.027,4,t.words,6)
    g.box(-.154,-.012,.081,.544,.002,.016,t.mint)
    lines(g,-.403,.027,.827,.0135,.026,1,t.sheet,9)
    # Flat pointing-hand pictogram, with a turned cuff and folded fingers.
    face(g,[(.313,.118),(.353,.101),(.449,.144),(.442,.248),
            (.384,.264),(.328,.405),(.307,.398),(.344,.245),(.301,.235)],
         .011,.015,t.warm)
    for j in range(4):
        x,z = .406+.007*j,.244-.031*j
        g.box(x,-.015,z,.072,.004,.027,t.gold)
        disc(g,x+.034,z,.0134,.013,.017,t.gold,8)
    g.box(.309,-.014,.163,.019,.004,.113,t.gold)


def stand(t,m):
    """The two hinged leaves have their own foot bars, pin ends and stays."""
    g = Shape()
    for sign in (-1,1):
        # Rotate the display, hardware and printed areas together.
        angle = atan2(.464,1.676)
        frame = place(0,sign*.507,.026)@Matrix.Rotation(sign*angle,4,'X')
        if sign==1:
            frame = frame@Matrix.Rotation(pi,4,'Z')
        for sx in (-1,1):
            g.box(.531*sx,sign*.507,.0064,.047,.041,.0128,m.iron)
        leaf = Shape()
        for sx in (-1,1):
            x = .539*sx
            leaf.box(x,0,.876,.032,.031,1.735,t.al)
            leaf.box(x,-.016,.876,.023,.003,1.733,t.trim)
            leaf.box(x,-.011,1.738,.043,.052,.032,t.al)
            for z in (.363,1.703):
                disc(leaf,x,z,.007,.016,.021,m.iron,10)
        for z in (.004,.355,1.742):
            leaf.box(0,0,z,1.094,.03,.03,t.al)
            leaf.box(0,-.016,z,1.078,.004,.017,t.trim)
        panel = Shape()
        if sign==-1:
            notice(panel,t)
        else:
            panel.box(0,0,.686,1.043,.018,1.372,t.reverse)
        splice(leaf,transform(panel,place(0,0,.37)))
        splice(g,transform(leaf,frame))
    for sign in (-1,1):
        x = .536*sign
        g.box(x,0,1.696,.028,.096,.025,t.base)
        g.rod((x-.026,0,1.7),(x+.026,0,1.7),.018,t.trim,12)
        g.rod((x-.028,0,1.7),(x+.028,0,1.7),.008,m.bronze,10)
        for j in (-1,1):
            g.box(x+j*.003,.074*j,1.286,.005,.17,.016,t.al)
        for y in (-.152,.0,.152):
            g.rod((x-.021,y,1.286),(x+.021,y,1.286),.0068,m.bronze,9)
    # The triangulated top is more stable than the lower rail in the
    # cropped near frames. Anchor the pads at floor and keep that top.
    return transform(g,Matrix.Diagonal((1.,1.,1.026,1.)))


def previous(w,i,white,t,m):
    """Low, two-sided folding stands from the earlier, separate display."""
    g = Shape()
    paint = t.al if white else m.iron
    span = w-.075
    for sign in (-1,1):
        x = sign*(w*.5-.019)
        for y in (-.19,.19):
            beam(g,(x,y,.012),(x,.0,1.294),.021,.024,paint)
            g.box(x,y,.012,.033,.039,.024,paint)
        g.rod((x-.019,0,1.28),(x+.019,0,1.28),.014,m.brass,8)
        g.box(x,0,.468,.014,.246,.012,paint)
        g.box(0,sign*.19,.022,w-.024,.021,.018,paint)
    for j in (-1,1):
        leaf = Shape()
        leaf.box(0,0,.526,w-.052,.016,1.052,t.sheet if white else t.old)
        rim(leaf,0,.526,w-.029,1.072,0,.025,.018,paint)
        if j==-1:
            x = -span*.5
            if white:
                rim(leaf,0,.524,span,1.023,-.009,.003,.013,m.red)
                leaf.box(0,-.01,.969,span-.017,.002,.055,m.red)
                lines(leaf,x+.042,.968,span*.83,.0116,.033,1,t.sheet,i+5)
                for k in (-1,1):
                    corner = span*.5*k
                    face(leaf,[(corner,.02),(corner-k*span*.245,.02),
                               (corner,.132)],.009,.011,m.red)
                for r in range(3):
                    h = .873-r*.259
                    for col in range(2):
                        a = x+span*(.068+.468*col)
                        tile(leaf,a+.081*span,h-.069,.157*span,.141,.009,t,i+r+2*col)
                        lines(leaf,a+span*.181,h,span*.203,.0091,.024,6,t.grey,r+col)
                        leaf.box(a+span*.188,-.0092,h-.18,.313*span,.002,.013,t.russet)
            else:
                rim(leaf,0,.525,span,1.015,-.009,.003,.008,t.mint)
                for k in range(2):
                    s = .054*span
                    for col in range(11-k*3):
                        px = (col-(10-3*k)*.5)*s*1.323
                        leaf.box(px,-.0091,.929-k*.064,s,.002,.025,t.gold)
                lines(leaf,x+.041,.78,span*.886,.0091,.026,5+i%3,t.sheet,i+4)
                for k in range(2):
                    a = span*(-.221+.447*k)
                    for row in range(2):
                        h = .501-.222*row
                        tile(leaf,a,h,.399*span,.155,.009,t,i+row+3*k)
                        leaf.box(a,-.0092,h-.098,.33*span,.002,.015,t.sheet)
                leaf.box(0,-.0091,.099,span*.724,.002,.008,t.mint)
        else:
            leaf.box(0,-.009,.528,w-.065,.003,1.035,t.reverse)
        frame = place(0,j*.164,.214)@Matrix.Rotation(j*.139,4,'X')
        if j==1:
            frame = frame@Matrix.Rotation(pi,4,'Z')
        splice(g,transform(leaf,frame))
    return g


def temporary(put,arc,m):
    """Install as two separately switchable groups in scene 31."""
    t = Inks()
    sign,paper,old = placements()
    put(CURRENT,SIGN,transform(stand(t,m),sign),
        '12.31 廊内侧视和正斜视共同定位。张脚约 1.02 米，推定四角垫脚跨过地缝，背板留白，印样简化。')
    for i,(mat,w) in enumerate(paper):
        require(.54<w<1.27,'White frame spacing')
        put(CURRENT,RACK+('%02d'%(i+1)),transform(upright(w,i,t,m),mat),
            '内外两向合看约十一面，按新柱距缩放并避让原长椅。版面以色块、图示和栏距代替小字和个人信息。')
    for i,run in enumerate(old):
        g = Shape()
        for k,(mat,w) in enumerate(run):
            require(.42<w<1.24,'Earlier stand spacing')
            splice(g,transform(previous(w,k,i==0,t,m),mat))
        ob = put(EARLIER,OLD[i],g,'较早照片的独立布展。切换前先隐藏本次临展。板数和站位沿用旧照估计。')
    group = ob.users_collection[0]
    group.hide_viewport = group.hide_render = True


def verify():
    """Check both layouts against the original station system after a save."""
    import numpy as np
    sc = scene('31')
    sign,paper,old = placements()
    counts = {}

    def local(name,group,want):
        ob = sc.objects[TAG+name]
        require(list(ob.users_scene)==[sc] and list(ob.users_collection)==[group],name)
        # Hidden collection transforms may be stale in the evaluated graph.
        require(ob.parent is None and not ob.constraints,name)
        world = np.array(ob.matrix_basis)
        vs = np.empty((len(ob.data.vertices),3),'f')
        ob.data.vertices.foreach_get('co',vs.ravel())
        p = vs@world[:3,:3].T+world[:3,3]
        require(abs(float(p[:,2].min())-FLOOR)<.002,name+' feet')
        for mat,w,top in want:
            v = np.array(mat.inverted())
            q = p@v[:3,:3].T+v[:3,3]
            low = abs(q[:,2])<.002
            high = abs(q[:,2]-top)<.019
            for s in (-1.,1.):
                edge = (q[:,0]*s>.407*w)&(q[:,0]*s<.51*w)
                require(np.any(edge&high&(abs(q[:,1])<.076)),name+' top')
                if name.startswith(RACK):
                    offsets = (-.177,.062)
                elif name==SIGN:
                    offsets = (-.528,.528)
                else:
                    offsets = (-.2095,.2095)
                for y in offsets:
                    require(np.any(edge&low&(abs(q[:,1]-y)<.003)),name+' foot spacing')
        return ob

    for label,hide,n in ((CURRENT,False,12),(EARLIER,True,2)):
        group = d.collections[TAG+label]
        require(len(group.objects)==n and group.hide_render==group.hide_viewport==hide,label)
        if hide:
            for name,run in zip(OLD,old):
                ob = local(name,group,[(a,w,1.294) for a,w in run])
                # One dark pivot on each side of each folding stand.
                pins = sum(1 for p in ob.data.polygons if
                           ob.data.materials[p.material_index].name==TAG+'铜边')
                require(pins==len(run)*20,name+' hinge pins')
                counts[name] = pins//20
        else:
            ob = local(SIGN,group,[(sign,1.11,1.769)])
            colours = {m.name for m in ob.data.materials}
            require({TAG+'印样明黄',TAG+'板背淡紫灰',TAG+'印样墨绿'}<=colours,SIGN)
            for i,(mat,w) in enumerate(paper):
                ob = local(RACK+('%02d'%(i+1)),group,[(mat,w,2.33)])
                colours = {m.name for m in ob.data.materials}
                require({TAG+'展架锌灰脚',TAG+'展架亮边',TAG+'展面冷白',
                         TAG+'印样深松绿'}<=colours,ob.name)
    return dict(panels=len(paper),stand=1,earlier=counts,earlier_hidden=True)
