# SPDX-License-Identifier: GPL-3.0-or-later
"""Footprints from unioned original slabs. Run after sample.py."""
from picker import *

def floor_plan(uid):
    if uid=='music-auditorium':
        o=one('29 舞台前')
        pp=sh.union_all([localfoot(o['mesh'],p.idx,.0006) for p in clusters(o)
                         if p.material in ('厅台阶','浅灰踏步')],grid_size=.001)
        # Close sub-centimetre seams between the 22 adjacent, curved slabs.
        pp=pp.buffer(.01,join_style='mitre').buffer(-.01,join_style='mitre')
    else:
        s,i={'zhongyun-class2':('24 本层楼板',0), 'zhongyun-south2':('24 外廊挑板',0),
             'zhongyun-south1':('24 首层廊道',0), 'heqin-lobby':('26 进厅',0),
             'canteen-dining':('27 水磨石',0), 'gym-court':('J2·31',8)}[uid]
        o=one(s)
        pp=localfoot(o['mesh'],i,.001)
    assert pp.geom_type=='Polygon' and not pp.interiors
    xyz=np.asarray(pp.exterior.coords)
    return Polygon(transform(np.column_stack((xyz,np.zeros(len(xyz)))),o['matrix'])[:,:2]).simplify(.008)
def layouts():
    return [
      ('zhongyun-class2','zhongyun','二层','二层样板间',root(24)[2,3]),
      ('zhongyun-south2','zhongyun','二层','二层南廊',root(24)[2,3]),
      ('zhongyun-south1','zhongyun','一层','一层南廊',one('24 首层廊道')['matrix'][2][3]+island(one('24 首层廊道'),11).high[2]),
      ('heqin-lobby','heqin','一层','一层门厅',root(26)[2,3]),
      ('canteen-dining','canteen','一层','一层餐厅',root(27)[2,3]),
      ('gym-court','gym','场地层','室内球场与看台',root(28)[2,3]),
      ('music-auditorium','music-hall','观众层','观众席与舞台',root(29)[2,3])]
def areas():
    data=[]
    for spec in layouts():
        room=Area(*spec)
        room.foot.append(floor_plan(room.uid))
        data.append(room)
    return data
if __name__=='__main__':
    p=[]
    for a in areas():
        g=a.foot[0]
        c=points(g)
        print(a.uid,round(a.datum,3),'m',len(c),'points',np.round(g.bounds,3).tolist(),round(g.area,2))
        p.append(dict(id=a.uid,place=a.place,floor=a.floor,label=a.label,
                 center=rr([*g.centroid.coords[0],a.datum]),boundary=c))
    (BASE/'limits.json').write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding='utf8')
