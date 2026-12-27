# SPDX-License-Identifier: GPL-3.0-or-later
"""South corridor openings, door lights and fabric at sill level."""
from roomkit import *
from collections import Counter

def piecewise(z,knots):
    if z<=knots[0][0] or z>=knots[-1][0]:return z
    for (a,u),(b,v) in zip(knots,knots[1:]):
        if z<=b:return u+(v-u)*(z-a)/(b-a)
    return z

def alter(r,o,north=False):
    r.save_copy(o)
    m=mesh_copy(o)
    W=o.matrix_world.copy();inv=W.inverted_safe()
    p=[W@v.co for v in m.vertices]
    targets={t:slot(m,r.m[t])for t in ('杏灰棉帘','磨砂夹胶','樱桃木门')}
    counts=Counter()
    for ids,faces in component_sets(m):
        if not faces:continue
        mi=m.polygons[faces[0]].material_index
        name=m.materials[mi].name.split('·')[-1].strip()
        lo=min(p[i].z for i in ids);hi=max(p[i].z for i in ids)
        fn=None;ma=None;kind=''
        if name=='浅灰帘' and (north or o.name.startswith('24 本间')):
            # Lift the fabric hem to the actual sill without moving the curtain box.
            bottom,base,top=(4.622,5.508,7.84)if north else (4.662,5.473,7.775)
            fn=lambda t:base+(t-bottom)*(top-base)/(top-bottom)
            ma='杏灰棉帘';kind='curtain'
        if not north:
            if name in ('古铜铝','镜玻'):
                knots=[(4.574,4.574),(5.407,5.407),(5.486,6.142),(5.514,6.170),
                       (6.547,6.464),(6.575,6.492),(6.763,6.763)]
                fn=lambda t:piecewise(t,knots)
                ma='樱桃木门'if name=='古铜铝'else None
                kind='vision'if name=='镜玻'else 'leaf'
            elif name in ('米白铝','玻璃','铁灰'):
                if name=='玻璃' and 7.01<lo<7.10 and hi<7.426:
                    fn=lambda t:5.5104+(t-lo)*(.3654/(hi-lo))
                    ma='磨砂夹胶';kind='frosted'
                elif name=='米白铝' and 7.01<lo<7.10 and hi<7.407:
                    fn=lambda t:5.5105+(t-lo)*(.3653/(hi-lo))
                    kind='post'
                elif name=='米白铝' and 6.95<lo<6.99 and 7.04<hi<7.06:
                    fn=lambda t:t-1.098
                    kind='divider'
                elif lo>5.51 and hi<6.971 and not (name=='米白铝' and 5.88<lo<5.89):
                    # Leave the existing outer trim at the height of the low divider.
                    fn=lambda t:t+.437
                    kind='clear' if name=='玻璃' else 'moving'
        if not fn:continue
        if kind=='frosted':
            # Four panes per bank. Extend both end panes into the rebates and
            # tuck intermediate edges 0.3 mm inside their vertical stiles.
            k=(counts['frosted']%4)
            centre=sum(p[i].x for i in ids)/len(ids)
        for i in ids:
            pt=p[i].copy()
            pt.z=fn(pt.z)
            if kind=='frosted':
                if pt.x<centre:pt.x-=.0223 if k==0 else .0013
                else:pt.x+=.0223 if k==3 else .0013
            m.vertices[i].co=inv@pt
        if ma:
            for j in faces:m.polygons[j].material_index=targets[ma]
        counts[kind]+=1
    if not north:
        assert counts['frosted']==8 and counts['clear']==8 and counts['divider']==2 and counts['vision']==2,counts
    else:assert counts['curtain']>=6
    m.update()
    o['HZ2_门窗说明']='米杏帘止于窗台。' if north else '下部磨砂亮窗，上部双轨推拉。木色教室门带高位横向观察窗。邻间沿同型模数处理。'
    return counts

def apply(room):
    s=activate('24')
    changed=[]
    result={}
    for o in list(s.objects):
        if not o.name.startswith(('24 本间双门','24 邻间外立面 ','24 北窗 · 灰帘')):continue
        result[o.name]=dict(alter(room,o,o.name.startswith('24 北窗')))
        changed.append(o)
    assert len(changed)==6,changed
    bpy.context.view_layer.update()
    return result,changed
