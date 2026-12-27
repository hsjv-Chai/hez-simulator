# SPDX-License-Identifier: GPL-3.0-or-later
"""Non-destructive classroom tools for the main, corridor, assembly and cutaway.
The v1.2 registration is kept. Local u points north, q points east, h points up.
"""
import math
from kit import *

X0=-3.51400   # rear wall finish
X1=6.28767    # teaching wall finish
Y=87.27360    # centre of the room
FLOOR=4.55200
CEILING=8.3055
H_CUT=7.3300
ROOM='内景 24 · 仲云楼教室'
CUT='32 · 24  仲云楼 · 一个教室与南廊'
FRAME='原点 24 · 仲云楼教室'
OLD='37  仲云楼 · 原教室对照'

def paint():
    swatches={
        '桦木':((.535,.319,.136),.42,.0),
        '烟灰钢':((.049,.065,.074),.53,.32),
        '讲台深灰':((.033,.039,.048),.4,.27),
        '反光铝':((.5,.55,.58),.29,.68),
        '香槟银':((.574,.54,.451),.44,.40),
        '孔内暗影':((.011,.014,.016),.63,.15),
        '墨绿色钢脚':((.013,.104,.080),.41,.41),
        '薄荷柜门':((.009,.194,.151),.42,.24),
        '墨绿柜边':((.011,.110,.094),.49,.39),
        '浅灰铁':((.48,.5,.487),.42,.38),
        '奶白搪瓷':((.775,.757,.696),.44,.16),
        '纸卡':((.87,.837,.772),.7,0),
        '证书衬底':((.675,.615,.461),.75,0),
        '旧铜细边':((.169,.155,.089),.4,.55),
        '板面绿':((.014,.074,.061),.68,0),
        '绿板粉尘':((.019,.095,.078),.77,0),
        '公告绿':((.364,.440,.141),.76,0),
        '墨黑屏':((.013,.020,.026),.26,.15),
        '暗银白':((.573,.568,.545),.57,.04),
        '边框红':((.411,.049,.025),.55,.08),
        '朱漆字':((.634,.043,.029),.34,.06),
        '卡纸蓝':((.29,.492,.589),.73,.0),
        '小黑字':((.033,.047,.048),.68,.0),
        '樱桃木门':((.154,.058,.034),.49,0),
        '杏灰棉帘':((.607,.518,.451),.85,0),
        '磨砂夹胶':((.465,.564,.533),.48,0),
        '机柜橙':((.715,.237,.028),.42,.20),
        '客观白':((.75,.77,.78),.5,.20),
        '橡胶':((.028,.029,.029),.74,0),
        '旗面红':((.57,.014,.018),.68,0),
        '星黄':((.941,.634,.03),.67,0),
    }
    mats={k:material('J4·'+k,*v)for k,v in swatches.items()}
    m=mats['磨砂夹胶']
    if m.node_tree:
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs['Transmission Weight'].default_value=.42
        b.inputs['IOR'].default_value=1.45
    return mats

class Part(Shape):
    """A printable part assembled from closed primitives, kept in world metres."""
    def tile(self,center,along,up,w,h,t,mat,r=0,steps=3):
        c=Vector(center)
        U=Vector(along).normalized()
        V=Vector(up).normalized()
        N=U.cross(V).normalized()
        assert abs(U.dot(V))<.0001 and min(w,h,t)>0
        xy=[]
        if r:
            r=min(r,w*.499,h*.499)
            for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
                for k in range(steps+1):
                    a=(i+k/steps)*pi/2
                    xy.append((u*(w/2-r)+r*cos(a),v*(h/2-r)+r*sin(a)))
        else:xy=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
        def side(sign):
            return [c+u*U+v*V+sign*t*N*.5 for u,v in xy]
        self.shell(side(-1),side(1),mat)
    def plate(self,x,y,h,w,H,dx,mat,r=.0):
        self.tile((x,y,h),(0,1,0),(0,0,1),w,H,dx,mat,r)
    def edge(self,x,y,h,w,H,dx,b,mat):
        for j in (-1,1):
            self.box(x,y,h+j*(H-b)/2,dx,w,b,mat)
            self.box(x,y+j*(w-b)/2,h,dx,b,H-2*b,mat)
    def disk(self,x,y,h,r,dx,mat,n=20):
        self.rod((x-dx/2,y,h),(x+dx/2,y,h),r,mat,n)
    def line(self,points,b,mat,n=8):
        for a,c in zip(points,points[1:]):self.rod(a,c,b,mat,n)
    def outline(self,coords,x,depth,mat):
        # Simple oriented polygon in the vertical (Y,Z) plane.
        coords=list(coords)
        area=sum(a[0]*b[1]-a[1]*b[0]for a,b in zip(coords,coords[1:]+coords[:1]))
        if area<0:coords.reverse()
        self.shell([(x-depth/2,y,z)for y,z in coords],[(x+depth/2,y,z)for y,z in coords],mat)

def component_sets(mesh):
    parent=list(range(len(mesh.vertices)))
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for e in mesh.edges:
        i,j=e.vertices
        parent[find(i)]=find(j)
    groups={}
    for i in range(len(parent)):groups.setdefault(find(i),[[],[]])[0].append(i)
    for p in mesh.polygons:groups[find(p.vertices[0])][1].append(p.index)
    return groups.values()

def mesh_copy(obj,key=None):
    old=obj.data
    new=old.copy()
    new.name=key or 'J4·'+old.name
    obj.data=new
    return new

def slot(mesh,m):
    for i,t in enumerate(mesh.materials):
        if m==t:return i
    mesh.materials.append(m)
    return len(mesh.materials)-1

class Room:
    def __init__(self):
        self.s=activate('24')
        self.owner=d.objects[FRAME]
        self.main=d.collections[ROOM]
        self.cut=d.collections[CUT]
        self.ref=d.objects['24 日光灯 · 双管反光罩、软线和吊杆']
        self.m=paint()
        self.items=[]
        self.retired=[]
        self.snapshots={}
        self.before=list(self.main.all_objects)
        self.saved=self.s.copy()
        self.saved.name=OLD
        self.saved['HZ2_用途']='v1.2.0 课室对照，门窗、旧陈设和原桌距。与 24 共用本轮走廊和窗外景。'
        roots=self.saved.collection.children
        self.frozen=d.collections.new('J4·37 | 原样板对照')
        roots.link(self.frozen)
        roots.unlink(self.main)
        # Camera links stay separate, so 24 may get two inspection bookmarks.
        views=roots.get('镜头 24 · 仲云楼教室')
        if views:
            fixed=views.copy()
            fixed.name='J4·37 | 原机位'
            roots.link(fixed)
            roots.unlink(views)
        self.groups={int(c.name[5:7]):c for c in self.main.children if c.name.startswith('24 · ')}
        assert len(self.groups)>=10
    def save_copy(self,o):
        """Keep the original object exactly as-is for the reference scene.
        Make the live object unique. Mesh and material data are handled separately."""
        if o.name in self.snapshots:return
        if o in self.before:
            saved=o.copy()
            saved.name='J4底·'+o.name
            self.snapshots[o.name]=saved
        else:
            # Original cutaway objects are never required in 37.
            if o.data:o.data.use_fake_user=True
    def emit(self,part,name,area,origin,cut=True,tag=None):
        if not part.verts:raise RuntimeError(name)
        if cut and max(v[2]for v in part.verts)>H_CUT+.0002:
            raise RuntimeError('cut height '+name)
        o=part.finish('J4·'+name,self.ref,origin)
        target=self.groups[area]
        if o.name not in target.objects:target.objects.link(o)
        for c in list(o.users_collection):
            if c!=target:c.objects.unlink(o)
        if cut:self.cut.objects.link(o)
        o['HZ2_来源']='仲云楼二层实拍局部。尺寸依 v1.2.0 现有教室估算。'
        if tag:o['HZ2_说明']=tag
        self.items.append(o)
        return o
    def discard(self,o):
        if o not in self.before:
            park(o,'J4 · 剖视旧件')
        else:
            for c in list(o.users_collection):
                if c==self.cut or c in self.groups.values():c.objects.unlink(o)
        self.retired.append(o.name)
    def finish(self):
        for o in self.before:
            self.frozen.objects.link(self.snapshots.get(o.name,o))
        bpy.context.view_layer.update()
        assert len(self.frozen.objects)==len(self.before)
        assert all(o.name not in self.s.objects for o in (d.objects[n] for n in self.retired))
        for n in ['24','25','31','36']:
            match=next((s for s in d.scenes if s.name.startswith(n+' ')),None)
            if match:
                assert all(o.name in match.objects for o in self.items),n
                match['HZ2_课室']='仲云楼二层。后墙 13 列三层柜、八个奖框、立式空调、两把三叶吊扇和前墙陈设。原样板见 37。'
        self.s['HZ2_假设']='柜宽与进深为摄影估计。课桌数、前后排间距和地台沿用原布局并局部校正。未复制姓名、班牌及板画。'
        return dict(objects=[o.name for o in self.items],retired=self.retired,
                    archived=self.saved.name,old_count=len(self.before),
                    cut=sum(o.name in self.cut.objects for o in self.items))
