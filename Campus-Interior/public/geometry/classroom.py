# SPDX-License-Identifier: GPL-3.0-or-later
"""Assembly entry for both the main campus and the standalone room library."""
from roomkit import *
import joinery,lockers,sections,class_fittings,frontwall

MARKS=[
 ('后墙柜和立式空调',(4.324,86.228,6.137),(-3.379,87.368,6.283),28),
 ('讲台、双轨绿板和前门',(-2.323,86.18,6.124),(6.047,87.26,6.203),29),
 ('靠廊窗和后门',(1.348,86.309,6.102),(-1.634,83.075,6.116),24)
]

def views(r):
    sc=activate('24');group=d.collections['镜头 24 · 仲云楼教室']
    full=next((s for s in d.scenes if s.name.startswith('31 ')),None)
    log={}
    for j,(label,origin,target,lens)in enumerate(MARKS):
        name='J4·仲云楼 | '+label
        data=d.cameras.new(name)
        data.lens=lens;data.clip_start=.04;data.clip_end=600
        data.display_size=.18
        o=d.objects.new(name,data)
        group.objects.link(o)
        o.location=origin
        o.rotation_euler=(Vector(target)-Vector(origin)).to_track_quat('-Z','Y').to_euler()
        for k,ss in enumerate((sc,full)):
            if not ss:continue
            if k==1:
                if j==2:break
                ss.collection.children['J0·31 | 校核机位'].objects.link(o)
            frame=(171 if k else 41)+10*j
            assert not any(m.frame==frame for m in ss.timeline_markers)
            marker=ss.timeline_markers.new(label,frame=frame);marker.camera=o
            ss.frame_end=max(ss.frame_end,frame)
            log[ss.name[:2]+'_'+str(frame)]=o.name
    sc.frame_set(41)
    sc.camera=d.objects[log['24_41']]
    sc['快捷操作']='1、11、21、31 保留原观察点。41 后墙，51 讲台，61 临廊窗。未校正的原课室看 37。'
    sc['复原说明']='现有二层样板间按同一教室实拍重建前后陈设，保留原开间和两扇门的位置。尺寸为模型拟合，48 席不是人数记录。'
    if full:full['快捷操作']+=' 171、181 仲云楼后墙与讲台。'
    return log

def apply():
    planes=sections.reference_planes()
    room=Room()
    back=lockers.apply(room)
    windows,rebuilt=joinery.apply(room)
    details=class_fittings.apply(room)
    front=frontwall.apply(room)
    groups=room.finish()
    cut=sections.sync(room,planes,rebuilt)
    markers=views(room)
    return dict(back=back,front=front,windows=windows,details=details,groups=groups,sections=cut,markers=markers)
