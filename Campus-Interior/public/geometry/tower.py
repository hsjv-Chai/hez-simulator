# SPDX-License-Identifier: GPL-3.0-or-later
"""Summit study, aligned to the original tower's diagonal local frame."""
from mathutils import Matrix, Vector
from survey_parts import Study
from summit_parts import KEY, NOTE, EST, BASE, palette
from summit_shell import M, connect
from summit_views import VIEWS
from summit_ink import Writer
from summit_walk import verify
import summit_stone, summit_hall, summit_gate, summit_flight, summit_room

def apply(full):
    st=Study('43  二中之巅 · 钢梯与留言窗',KEY,M,full,NOTE)
    st.s.render.resolution_x,st.s.render.resolution_y=1920,1080
    st.s['试配']=EST
    st.s['说明']='；'.join(f'{f} {name}'for _,name,f,*_ in VIEWS)
    st.s['状态']='按日常状态展示。活动网片默认收起，形态键「放下」为实拍参考。'
    p=palette()
    old=connect(st,p) if full else []
    ink=Writer(st)
    summit_stone.make(st,p,ink)
    summit_hall.hall(st,p)
    summit_gate.gate(st,p,BASE)
    summit_flight.metal(st,p,ink)
    summit_flight.guard(st,p)
    summit_room.paving(st,p,ink)
    summit_room.windows(st,p,ink)
    summit_room.ceiling(st,p)
    layers=ink.finish()
    for stamp,label,f,k,c,r,lens,ev in VIEWS:
        target=Vector(c)+Vector(r[2])
        cam=st.view(label,f,c,target,lens,k)
        cam.data.sensor_width=36.
        cam.data.sensor_fit='HORIZONTAL'
        cam.data.clip_start=.015
        cam['V26 秒']=stamp*.001
        cam['阴天参考曝光']=ev
        cam.matrix_world=(M@Matrix.Translation(c)@Matrix(r).transposed().to_4x4()
                          @Matrix.Diagonal((1.,-1.,-1.,1.)))
    report=st.record()
    report.update(ink=layers,replaced=old,checks=verify(full))
    return report
