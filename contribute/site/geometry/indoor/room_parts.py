# SPDX-License-Identifier: GPL-3.0-or-later
"""Room-specific selective extraction for cutaway map use."""
from picker import *
from limits import areas

def class_wall(a,o,*,outer=False):
    """The two open doors are rotated inside their mesh, unlike most other boxes."""
    for p in clusters(o):
        m=p.material
        if m in ['白灰','墙裙','门槛','砖浅','白釉石']:
            c={'白灰':'ivory','墙裙':'sage','门槛':'alum','砖浅':'brick','白釉石':'stone'}[m]
            a.block(o,p,'教室南墙',c,2.36)
        elif m in ['玻璃','J4·磨砂夹胶']:
            a.panel(o,p,'南窗','glass' if m=='玻璃' else 'frost',2.36)
        elif m in ['铝本色','米白铝'] and p.area>.105:
            a.panel(o,p,'南窗与门框','frame',2.36)
        elif m in ['J4·樱桃木门','镜玻']:
            if outer and p.area<.08:continue
            a.block(o,p,'教室门' if outer else ('后门' if p.mid[0]<0 else '前门'),
                    'glass' if m=='镜玻' else 'oak',shape=not outer,tol=.001)
        elif not outer and m in ('拉丝钢','亮钢'):
            if .9<p.mid[2]<1.1 and max(p.size)>.12:
                a.block(o,p,'门把手','satin',shape=True,tol=.003)
            elif p.mid[2]<.3 and p.size[1]>.4:
                a.block(o,p,'后门' if p.mid[0]<0 else '前门','satin',shape=True,tol=.003)

def classroom(a):
    o=one('24 本层楼板')
    a.box_at(o,0,'教室地面','tile',z1=island(o,1).high[2])
    for p in clusters(o)[2:]:
        a.block(o,p,'水磨石嵌条','grout',z1=.002,side=False)
    for token,part,cut in [('24 东西白墙','',2.87),('24 北侧','北窗下墙',2.28)]:
        o=one(token)
        for p in clusters(o):
            c={'白灰':'chalk','墙漆':'ivory','鼠灰':'base','墙裙':'sage','门槛':'metal'}[p.material]
            a.block(o,p,part or ('前墙' if p.mid[0]>0 else '后墙'),c,cut)
    o=one('24 北窗 · 双轨')
    for p in clusters(o):
        if p.material=='玻璃':a.panel(o,p,'北窗','glass',2.28)
        if p.material=='浅花岗石':a.block(o,p,'北窗台','stone',2.28)
        if p.material=='米白铝' and p.area>.08:a.block(o,p,'北窗框','frame',2.28)
    class_wall(a,one('24 本间双门'))
    o=one('24 讲台')
    for p in clusters(o):
        a.block(o,p,'讲台地台',('wood','maple','metal','metal')[p.idx],shape=(p.idx<2))
    for o in find('24 课桌'):
        # Use the same source island bounds for every desk. Preserve each object's
        # own matrix, including small changes in heading.
        a.box_at(o,0,'学生课桌','desk',z0=island(o,2).low[2])
        a.box_at(o,3,'学生课桌','brushed',side=False)
        a.panel(o,island(o,4),'学生课桌','alum')
        for p in clusters(o):
            if p.material=='J4·墨绿色钢脚' and p.size[1]>.4:
                a.panel(o,p,'课桌桌脚','green')
            elif p.material=='米灰铁' and .127<p.size[2]<.129:
                a.panel(o,p,'学生课桌','brushed')
            elif p.material=='J4·墨绿色钢脚' and p.size[2]>.34:
                lo,hi=p.low.copy(),p.high.copy();lo[2]=0;hi[2]=island(o,2).low[2]
                a.rect(o,'课桌桌脚','green',lo,hi)
    for o in find('24 课椅'):
        a.box_at(o,0,'学生座椅','birch',z0=island(o,2).low[2])
        a.box_at(o,33,'学生座椅','maple')
        for p in clusters(o):
            if p.material=='J4·墨绿色钢脚':
                if p.size[1]>.42:a.panel(o,p,'学生座椅','green')
                elif .21<p.size[2]<.23:
                    lo,hi=p.low.copy(),p.high.copy();lo[2]=0;hi[2]=island(o,0).low[2]
                    a.rect(o,'学生座椅','green',lo,hi)
                elif p.size[2]>.38 or p.idx in (15,30):a.panel(o,p,'学生座椅','green')
    o=one('十三列钢柜')
    for p in clusters(o):
        if p.idx in (0,1,16) or '柜边' in p.material:
            a.block(o,p,'储物柜','green' if p.idx!=16 else 'sage')
    for o in find('后墙 | 储物柜门'):
        a.box_at(o,0,'储物柜门','mint')
        # Measured label holder. A slim front plane keeps the 13 × 3 arrangement legible.
        a.panel(o,island(o,5),'储物柜门','ivory')
    for s,part,colours,threshold in [
        ('空调及七道','柜式空调',{'奶白搪瓷':'ivory','反光铝':'alum','暗银白':'satin','烟灰钢':'charcoal','孔内暗影':'black'},.005),
        ('后墙 | 黑板','后墙黑板与公告栏',{'板面绿':'blackboard','公告绿':'green','烟灰钢':'frame','反光铝':'satin','纸卡':'paper','卡纸蓝':'azure'},.1),
        ('前墙 | 中屏','前墙黑板与中屏',{'绿板粉尘':'blackboard','讲台深灰':'black','墨黑屏':'screen','反光铝':'alum','奶白搪瓷':'ivory'},.2),
        ('绿色衬墙','前墙衬板',{'公告绿':'green','烟灰钢':'alum'},.12),
        ('推拉绿板','推拉绿板',{'板面绿':'green','奶白搪瓷':'ivory'},.07),
        ('橙边多媒','多媒体机柜',{'机柜橙':'amber','浅灰铁':'stone','讲台深灰':'metal','墨黑屏':'black','暗银白':'satin'},.15),
        ('前墙 | 一对','壁挂音箱',{'墨黑屏':'black'},.13),
        ('后墙 | 八联','奖框',{'证书衬底':'paper','旧铜细边':'gold'},.012),
        ('可移动高凳','讲台高凳',{'樱桃木门':'wood','反光铝':'satin','讲台深灰':'metal'},.12),
        ('移动书架','移动书架',{'奶白搪瓷':'ivory','公告绿':'green','板面绿':'green','证书衬底':'paper'},.04)
    ]:
        for o in find(s):
            for p in clusters(o):
                c=colours.get(p.material.removeprefix('J4·'))
                if c and p.area>threshold:
                    if s=='绿色衬墙':a.block(o,p,part,c,cut=2.87-(o['matrix'][2][3]-a.datum))
                    elif s in ('后墙 | 八联','移动书架'):a.panel(o,p,part,c)
                    else:a.block(o,p,part,c)

def passage2(a):
    o=one('24 外廊挑板')
    a.box_at(o,0,'二层南廊地面','paving',z1=-.004)
    for p in clusters(o):
        if 2<=p.idx<82:a.block(o,p,'二层南廊地面','tile2' if p.material=='浅花岗石' else 'stone',side=False)
        if p.material=='深花岗石' and p.mid[2]<.2:a.block(o,p,'压边','alum',side=False)
    o=one('24 两端折入')
    for p in clusters(o):
        c={'白灰':'ivory','墙裙':'sage','银灰':'frame'}[p.material]
        if p.size[0]<.02 and p.material=='白灰':c='frost'
        a.block(o,p,'楼梯口前墙',c,2.35)
    for o in find('24 红砖柱'):
        a.box_at(o,0,'红砖柱','brick',1.85)
        for p in clusters(o):
            if p.material=='浅花岗石' and p.area>1:a.block(o,p,'红砖柱脚','paving')
    o=one('原柱栏与花槽')
    for p in clusters(o):
        m=p.material
        if p.low[2]>1.45:continue
        if m=='廊柱':a.block(o,p,'廊柱','ivory',1.85)
        if m=='白瓷' and p.area>2:a.block(o,p,'花槽','ivory')
        if m=='土色':a.block(o,p,'花槽','soil')
        if m in ['黑铁','铁灰','古铜铝'] and p.area>.025:
            if max(p.size)>2:a.block(o,p,'走廊栏杆','alum',1.45)
            else:a.panel(o,p,'走廊栏杆','alum',1.45)
    o=one('内侧砖裙')
    for p in clusters(o):
        if p.material=='砖缝' and p.size[2]>.7 and p.size[0]>.4:a.block(o,p,'廊柱砖裙','terra',1.85)
    class_wall(a,one('24 本间双门'))
    for o in find('24 邻间外立面'):class_wall(a,o,outer=True)

def passage1(a):
    o=one('24 首层廊道')
    a.box_at(o,0,'一层南廊地面','paving',z1=.028)
    for p in clusters(o):
        if p.low[2]>2.20 or p.idx==0:continue
        m=p.material
        if p.idx in (82,83):a.block(o,p,'石材嵌带','alum',side=False)
        if p.idx in range(2,82):a.block(o,p,'一层南廊地面','tile2' if m=='浅花岗石' else 'stone',side=False)
        if m=='砖褐' and p.size[2]>2:a.block(o,p,'红砖柱','brick',1.85)
        if m=='古铜铝' and p.mid[1]<.9 and p.area>.07:a.block(o,p,'栏杆','frame')
        if m=='黑铁' and p.mid[1]<.9 and p.area>.014:a.panel(o,p,'栏杆','frame',1.3)
        if p.mid[1]>1.7:
            if m in ('玻璃','米白铝','古铜铝') and p.area>.12:
                a.panel(o,p,'一层门窗','glass' if m=='玻璃' else 'frame',2.28)
            if m in ('胡桃z','纸米') and p.area>.7:
                a.block(o,p,'走廊展板','wood' if m=='胡桃z' else 'paper',2.28)
            if m in ('砖缝','浅花岗石') and p.area>1.5:
                a.block(o,p,'一层墙面','terra' if m=='砖缝' else 'stone',2.28)
            if m in ('白灰','砖浅','门槛','深青灰','银幕灰') and p.area>.25:
                c={'白灰':'ivory','砖浅':'brick','门槛':'alum','深青灰':'green','银幕灰':'frost'}[m]
                a.block(o,p,'一层门窗' if m in ('银幕灰','深青灰') else '一层墙面',c,2.28)
    o=one('24 首层 · 东西')
    for p in clusters(o):a.block(o,p,'东西端墙','brick',cut=a.datum+2.28-o['matrix'][2][3])


def pots(a,token):
    """Simplify real leaves with a small 3D hull, preserve each plant's distinct silhouette."""
    from scipy.spatial import ConvexHull
    ring=np.arange(8)*np.pi/4
    xy=np.column_stack([np.cos(ring),np.sin(ring)])
    dirs=np.vstack([np.column_stack((xy,np.full(len(xy),h))) for h in (-.8,.3,1.1)])
    dirs=np.vstack([dirs,[0,0,-1],[0,0,1]])
    for o in find(token):
        pot=island(o,0)
        lip=island(o,1)
        poly=Polygon(xy*pot.size[:2]*.5+pot.mid[:2])
        a.put(o,'盆栽','ivory',prism(poly,pot.low[2],lip.high[2]))
        vv,tt,_,_=mesh(o['mesh'])
        ids=np.concatenate([p.ids for p in clusters(o) if '叶' in p.material])
        leaf=vv[np.unique(tt[ids])]
        pts=leaf[np.unique((leaf @ dirs.T).argmax(0))]
        hull=ConvexHull(pts)
        tri=pts[hull.simplices]
        for i,(t,n) in enumerate(zip(tri,hull.equations[:,:3])):
            if n@np.cross(t[1]-t[0],t[2]-t[0])<0:tri[i]=t[::-1]
        top=hull.equations[:,2]>.15
        a.put(o,'盆栽','leaf',tri[~top])
        a.put(o,'盆栽','leaf2',tri[top])

def lobby(a):
    o=one('26 进厅')
    a.box_at(o,0,'门厅地面','grout',z1=-.004)
    for p in clusters(o):
        m=p.material
        if m in ['冷玉石','白釉石']:a.block(o,p,'门厅地面','tile2' if m=='白釉石' else 'tile',side=False)
        elif m=='灰纹':a.block(o,p,'石材嵌带' if p.size[2]<.01 else '石材踢脚','alum',side=p.size[2]>.01)
        elif m=='门廊暖灰':
            if p.size[2]>.3:a.block(o,p,'石柱','limestone',2.58)
            else:a.block(o,p,'石材嵌带','limestone',side=False)
        elif m=='奶油石':a.block(o,p,'门厅侧墙','ivory',2.82)
    # Only the entrance wall here. No speculative auditorium beyond it.
    o=one('26 报告厅')
    for p in clusters(o):
        m=p.material
        if p.low[2]>2.82:continue
        if m in ['白灰','门廊暖灰','石色','奶油石','灰纹']:
            c={'白灰':'chalk','门廊暖灰':'plaster','石色':'limestone','奶油石':'ivory','灰纹':'alum'}[m]
            if m in ['石色','奶油石']:a.panel(o,p,'门厅内墙',c,2.82)
            else:a.block(o,p,'门厅内墙',c,2.82)
        elif m in ['雀木','胡桃z','胡桃x','黑胡桃z','茶玻'] and p.area>.125:
            c='glass' if m=='茶玻' else 'wood' if m=='雀木' else 'walnut'
            # Pair on the right opens toward the lobby at an angle.
            a.block(o,p,'双开木门',c,2.82,shape=True,tol=.0005)
    o=one('26 南面下窗')
    for p in clusters(o):
        m=p.material
        if p.low[2]>2.54:continue
        if m in ['暖石膏','门廊暖灰','奶油石','砂岩','冷玉石','门槛']:
            c={'暖石膏':'ivory','门廊暖灰':'limestone','奶油石':'plaster','砂岩':'limestone',
               '冷玉石':'stone','门槛':'alum'}[m]
            a.block(o,p,'入口柱墙',c,2.54)
        if m in ('玻璃','镀黑','银灰') and p.area>.065:
            part='玻璃入口' if abs(p.mid[0])<3.66 else '临外落地窗'
            if m=='镀黑' and p.area>.6:a.block(o,p,part,'frame',2.54)
            else:a.panel(o,p,part,'glass' if m=='玻璃' else 'frame',2.54)
    for o in find('26 候场'):
        for p in clusters(o):
            if p.material=='胡桃x':a.block(o,p,'木条座椅','wood')
            elif p.material in ('灰纹','古铜铝'):a.block(o,p,'木条座椅','alum')
    pots(a,'26 门内')

def canteen(a):
    o=one('27 水磨石')
    a.box_at(o,0,'餐厅地面','tile2',shape=True)
    for p in clusters(o)[1:]:
        if p.idx%3:continue
        lo,hi=p.low.copy(),p.high.copy()
        # Thin floor joints are enlarged to a centimetre to survive rounding.
        d=np.argmin(p.size[:2])
        lo[d]=p.mid[d]-.006;hi[d]=p.mid[d]+.006
        lo[2]=.001;hi[2]=.002
        a.rect(o,'水磨石分缝','grout',lo,hi,side=False)
    for o in find('27 两侧连凳'):
        a.box_at(o,0,'餐桌','desk',z0=island(o,1).low[2])
        for p in clusters(o):
            if p.material.startswith('餐枫x') and p.size[1]>.30 and .35<p.low[2]<.5:
                a.block(o,p,'连凳','maple')
            if p.material.startswith('餐枫z') and p.size[2]>.3:
                lo,hi=p.low.copy(),p.high.copy()
                lo[2]=0
                hi[2]=.70 if p.size[2]>.5 else .42
                a.plate(o,'餐桌' if p.size[2]>.5 else '连凳','wood',lo,hi,0)
    o=one('27 白釉砖方柱')
    for p in clusters(o):
        if p.material in ['白灰','门槛']:
            a.block(o,p,'白釉砖方柱','ivory' if p.material=='白灰' else 'stone',2.42)
    for token,part in [('27 白色窗框','餐厅窗'),('27 沿南','南门与窗'),('J1·食堂东门 · 末阶','东门')]:
        o=one(token)
        for p in clusters(o):
            m=p.material
            if p.low[2]>2.35:continue
            if m in ('玻璃','米白铝','绿框','铝本色') and p.area>.18:
                a.panel(o,p,part,'glass' if m=='玻璃' else ('green' if m=='绿框' else 'frame'),2.35)
            elif m in ('门槛','廊柱','白灰','岩灰毯'):
                a.block(o,p,part,{'门槛':'alum','廊柱':'plaster','白灰':'ivory','岩灰毯':'base'}[m],2.35)
            elif m=='浅花岗石' and p.area<5:a.block(o,p,part,'stone',2.35)
    o=one('27 西侧窗口')
    for p in clusters(o):
        if p.low[2]>2.79 or p.area<1.25:continue
        c={'云白砖':'chalk','白灰':'ivory','拉丝钢':'brushed','蒸柜':'stone','亮钢':'satin',
           '米木z':'wood','深青灰':'green','食堂白':'chalk'}.get(p.material)
        if c:a.block(o,p,'餐盘回收台' if p.idx>=410 else '取餐区隔墙' if c in ('chalk','ivory') else '取餐窗口',c,2.79)
    for token,part in [('27 西侧 ·','西侧取餐台'),('27 靠窗取餐台 · 石英','靠窗取餐台')]:
        for o in find(token):
            for p in clusters(o):
                c={'铁灰':'alum','拉丝钢':'brushed','蒸柜':'stone','食堂白':'chalk','玻璃':'glass'}.get(p.material)
                if c and p.area>1.6:a.block(o,p,part,c)
    for o in find('27 白隔板')+find('27 短隔板'):
        for p in clusters(o):
            c={'拉丝钢':'base','陶白板':'ivory','米木z':'birch','土色':'soil'}.get(p.material)
            if c:a.block(o,p,'种植槽隔板',c,side=(c!='soil'))
    pots(a,'27 窗边盆')

def court(a):
    o=one('J2·31')
    for p in clusters(o):
        if p.idx<11:
            c={'水泥':'base','门槛':'alum','铝本色':'satin','水磨石':'tile','磨砂砖':'paving','浅花岗石':'stone'}[p.material]
            a.exact(o,p,'场地边带' if p.idx!=8 else '体育馆地坪',c)
    o=one('28 分色长')
    a.box_at(o,0,'木地板','court',z1=0)
    ys=defaultdict(list)
    for p in clusters(o)[1:]:ys[round(p.mid[1],3)].append(p)
    rows=list(sorted(ys.values(),key=lambda row:row[0].mid[1]))
    # Group the 5,855 narrow planks into wider bands using their actual extents.
    P['strip']='#DBAF79'
    for start in range(0,len(rows),8):
        pp=sum(rows[start:start+4],[])
        lo=np.min([p.low for p in pp],axis=0);hi=np.max([p.high for p in pp],axis=0)
        hi[2]=.001
        a.rect(o,'木地板','strip',lo,hi,side=False)
    for token,part,h in [('28 篮球 ·','篮球场线',.006),('28 排球','排球场线',.004)]:
        o=one(token)
        for p in clusters(o):
            colour={'白色场线':'line','黄线':'volley','标位红':'red','中点绿':'green'}.get(p.material)
            if colour:
                poly=localfoot(o['mesh'],p.idx,.0075)
                a.put(o,part,colour,triplane(poly,h if colour!='red' else .003))
    for o in find('28 液压架'):
        for p in clusters(o):
            m=p.material
            if m=='篮圈':
                if p.ntri==12:a.exact(o,p,'篮圈','red')
                else:a.block(o,p,'篮圈','red',shape=True,tol=.005)
            elif m=='篮网' and p.ntri==76:
                # Eight five-vertex rings per strand. Keep a single thin ribbon
                # along each centreline instead of its full tubular cross-section.
                vv,tt,_,_=mesh(o['mesh'])
                wire=vv[np.unique(tt[p.ids])].reshape(8,5,3).mean(axis=1)
                off=wire[:,[1,0,2]]*np.array([1,-1,0])
                off*=.0033/np.linalg.norm(off,axis=1,keepdims=True)
                l,r=wire-off,wire+off
                a.put(o,'篮网','ivory',np.vstack([np.stack([l[:-1],r[:-1],l[1:]],axis=1),
                    np.stack([r[:-1],r[1:],l[1:]],axis=1)]))
            elif (m in ('铝本色','白铁','白色场线') and p.area>.052 and p.low[2]>2.85):
                a.panel(o,p,'篮板','ivory')
            elif m=='深塑' and p.size[2]>.76:
                a.block(o,p,'篮架记分屏','metal')
            elif m in ('篮架绿','护垫绿','半透明','玻璃','铁灰','记分屏','银灰','黑橡胶') and p.area>.16:
                c={'篮架绿':'green','护垫绿':'mint','半透明':'frost','玻璃':'glass',
                   '铁灰':'metal','记分屏':'black','银灰':'satin','黑橡胶':'black'}[m]
                part='篮板' if m=='玻璃' else '篮架记分屏' if p.low[2]>3.99 else '篮球架'
                # Retain inclined beams; rounded corners and wheels become blocks.
                if p.ntri<=16:a.exact(o,p,part,c)
                elif m!='银灰':a.block(o,p,part,c)
    o=one('28 场边 · 两侧')
    for p in clusters(o):
        if p.material=='橡木x':a.block(o,p,'场边长椅','wood')
        elif p.material=='拉丝钢':a.panel(o,p,'场边长椅','alum')
    o=one('28 悬挑平台')
    for p in clusters(o):
        m=p.material
        if m=='浅花岗石' and p.area>.25:
            if p.idx==0:a.exact(o,p,'悬挑看台','paving')
            else:a.block(o,p,'看台楼梯','stone')
        if m=='浅灰踏步':a.block(o,p,'看台台阶','paving')
        if m=='门槛' and p.size[0]>1:a.block(o,p,'看台楼梯','base',side=False)
        if m in ['廊柱','白灰','软墙','暖吸音板']:
            a.block(o,p,'看台支柱与横梁',{'廊柱':'ivory','白灰':'chalk','软墙':'cyan','暖吸音板':'birch'}[m])
        if m=='玻璃':a.panel(o,p,'看台护栏','frost')
        if m=='拉丝钢' or m=='铁灰' and p.size[2]>.5:
            if p.ntri<32:a.exact(o,p,'看台护栏','metal')
            else:a.panel(o,p,'看台护栏','metal')
    for o in find('28 观众席'):
        a.panel(o,island(o,1),'看台座椅','metal')
        a.box_at(o,2,'看台座椅','gym-seat')
        a.box_at(o,3,'看台座椅','gym-back')
    for s,part in [('28 南面','南侧矮窗'),('28 北面','北侧矮窗')]:
        o=one(s)
        for p in clusters(o):
            m=p.material
            if p.low[2]>2.22 or p.area<.11:continue
            if m in ('玻璃','米白铝','白铁'):
                a.panel(o,p,part,'glass' if m=='玻璃' else 'frame',2.22)
            if m in ('白灰','乳灰','浅花岗石','软墙','廊柱','门槛'):
                c={'白灰':'ivory','乳灰':'plaster','浅花岗石':'stone','软墙':'azure','廊柱':'ivory','门槛':'alum'}[m]
                a.block(o,p,part,c,2.22)
    for s,part in [('28 西端','西侧内门'),('28 东端','东侧内门')]:
        o=one(s)
        for p in clusters(o):
            m=p.material
            if p.low[2]>2.68 or p.area<.16:continue
            if m in ('玻璃','古铜铝','米白铝','白铁'):
                a.panel(o,p,part,'glass' if m=='玻璃' else 'frame',2.68)
            if m in ('白灰','暖石膏','软墙','廊柱','门槛'):
                c={'白灰':'ivory','暖石膏':'plaster','软墙':'azure','廊柱':'ivory','门槛':'alum'}[m]
                a.block(o,p,part,c,2.68)

def curved_steps(a):
    """Take matching samples from both arcs of each tier. Neighbouring tiers reuse
    the same original XY, avoiding daylight between individually simplified rings."""
    o=one('29 舞台前')
    vv,tt,_,_=mesh(o['mesh'])
    n=0
    prev=None
    zlast=None
    for p in clusters(o):
        if p.material not in ('厅台阶','浅灰踏步'):continue
        xyz=vv[np.unique(tt[p.ids])]
        xyz=xyz[np.abs(xyz[:,2]-p.high[2])<.00001]
        assert len(xyz)==(99 if not n else 194)
        near=xyz[:97:4,:2]
        far=xyz[97::4,:2] if n else xyz[97:,:2]
        if n:assert np.allclose(prev,far[::-1],atol=.0001)
        poly=Polygon(np.vstack([near,far]))
        assert poly.is_valid and poly.area>20
        part='舞台前地面' if not n else '观众席台阶'
        tint='seatdeck' if p.material=='厅台阶' else 'seatdeck2'
        a.put(o,part,tint,triplane(poly,p.high[2]))
        def panel(xy,z0,z1):
            if abs(z0-z1)<.0001:return
            lo=np.column_stack([xy,np.full(len(xy),z0)])
            hi=np.column_stack([xy,np.full(len(xy),z1)])
            faces=np.concatenate([np.stack([lo[:-1],lo[1:],hi[1:]],axis=1),
                                  np.stack([lo[:-1],hi[1:],hi[:-1]],axis=1)])
            a.put(o,part,'aisle',faces)
        panel(far,p.low[2] if zlast is None else zlast,p.high[2])
        panel(np.stack([near[-1],far[0]]),p.low[2],p.high[2])
        panel(np.stack([far[-1],near[0]]),p.low[2],p.high[2])
        prev,zlast=near,p.high[2]
        n+=1
    assert n==22
    panel(prev,p.low[2],zlast)

def auditorium(a):
    curved_steps(a)
    o=one('29 台唇')
    a.box_at(o,0,'舞台','wood',shape=True,tol=.004)
    a.box_at(o,0,'舞台','maple',z0=.799,z1=island(o,709).high[2],shape=True,tol=.004)
    for p in clusters(o):
        if p.low[2]<.02 and p.material in ('漆桐x','舞台木0'):
            a.block(o,p,'上台踏步','birch' if p.material=='漆桐x' else 'wood',shape=True)
        elif p.material=='胡桃y':a.exact(o,p,'舞台扶手','walnut')
        elif p.material=='黑胡桃z':a.block(o,p,'舞台扶手','oak')
    o=one('29 镜框')
    for p in clusters(o):
        if p.low[2]>4.52:continue
        c={0:'charcoal',1:'walnut',33:'black',34:'screen'}.get(p.idx)
        if c:a.block(o,p,'舞台屏幕' if p.idx in (33,34) else '舞台背景墙',c,4.52)
        elif p.material in ('胡桃z','漆桐z'):a.block(o,p,'台口木饰面','oak',4.52)
    o=one('29 边幕')
    # Use the genuine folded outline where its projected area is stable. A plane
    # would give an inaccurate depth for a tap on the side folds.
    for p in clusters(o):
        if p.low[2]<1 and p.size[2]>5:
            poly=localfoot(o['mesh'],p.idx,.018)
            c='back' if p.material=='暗红帘' else 'burgundy'
            if poly.area>.15 and len(sh.get_coordinates(poly))<150:
                a.put(o,'侧幕',c,prism(poly,p.low[2],4.46))
            else:a.block(o,p,'侧幕',c,4.46)
    o=one('29 前沿窄桌')
    for p in clusters(o):
        if p.material in ('面枫x','漆桐z','漆桐x'):
            a.block(o,p,'前排窄桌','desk' if p.material=='面枫x' else 'oak',shape=True,tol=.009)
    for o in find('29 排 '):
        # Measured veneer, red fabric and two supports. Keep the rotation and
        # height of every chair, without instancing extra unverified rows.
        part='观众座椅'
        p,b=island(o,22),island(o,42)
        lo=p.low.copy();hi=p.high.copy()
        hi[1]=b.high[1]
        corners=lo+CORNERS*(hi-lo)
        a.put(o,part,'seat',corners[FACES[0:2]])
        a.put(o,part,'burgundy',corners[FACES[2:4]])
        a.put(o,part,'wood',corners[FACES[4:6]])
        a.put(o,part,'back',corners[FACES[6:8]])
        a.put(o,part,'wood',corners[FACES[8:10]])
        p=island(o,20)
        corners=p.low+CORNERS*p.size
        a.put(o,part,'seat',corners[FACES[[0,1,6,7]]])
        for q in clusters(o):
            if q.material=='镀黑' and .31<q.size[2]<.33:
                lo,hi=q.low.copy(),q.high.copy()
                lo[2]=0
                hi[2]=p.high[2]
                # Merge the thin metal arm support and burgundy side into
                # their measured common inside plane at the seat edge.
                sign=np.sign(q.mid[0])
                lo[0]=hi[0]=sign*p.size[0]/2
                a.plate(o,part,'metal',lo,hi,0)
    o=one('29 面园后墙')
    for p in clusters(o):
        if p.material in ('砖浅','透声黑') and p.low[2]<4.53:
            a.block(o,p,'弧形后墙','terra' if p.material=='砖浅' else 'walnut',4.53,shape=True,tol=.002)
    o=one('29 弧形隔墙')
    for p in clusters(o):
        if p.low[2]>4.53:continue
        if p.material in ('黑胡桃x','杉木z','面枫z'):
            a.block(o,p,'后墙木饰面','oak' if p.material!='面枫z' else 'birch',4.53,shape=True,tol=.002)
    for s,part in [('29 东北','东北侧墙'),('29 西南','西南侧墙')]:
        o=one(s)
        cut=5.87
        for p in clusters(o):
            if p.low[2]>cut:continue
            m=p.material
            if m in ['玻璃','米白铝','浅花岗石']:
                a.panel(o,p,'侧墙窄窗' if p.mid[0]>2.3 else '侧门','glass' if m=='玻璃' else 'frame',cut)
            elif m in ['漆桐z','门槛'] or m=='胡桃z' and p.mid[0]<2.3:
                a.block(o,p,'侧门' if p.low[2]>.25 and p.mid[0]<2.3 else '侧墙木饰面','wood' if m=='漆桐z' else 'walnut',cut)
            elif m in ('乳灰','透声黑') and p.area>.13:
                a.block(o,p,part,'ivory' if m=='乳灰' else 'walnut',cut)
