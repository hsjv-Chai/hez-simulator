# SPDX-License-Identifier: GPL-3.0-or-later
"""Two independent full-size entrance details. Never change a campus door by inference."""
from math import radians
from mathutils import Matrix
from kit import activate
from survey_parts import Study
from porch_steps import RED, WOOD, stairs, ramp, Finishes
import porch_facades as face
import porch_yard

# 36 mm sensor, uncropped 4:3. Each camera belongs to its own local frame.
VIEWS = {
    '53':(
        (1,'左侧看玻璃门',(-3.0225,-10.4455,1.6979),(-1.5848,-2.6348,.7350),30.807,-.722),
        (11,'从对侧看右花台',(1.6212,-16.3626,1.801),(2.2006,-8.5153,.3576),45.997,.744),
        (21,'两侧花台与最下一级',(-2.791,-7.536,2.152),(-.186,-1.322,1.748),16.09,0.),
        (31,'门牌与玻璃扶手',(-1.863,-3.775,2.452),(-.477,-.115,2.011),37.,0.),
        (41,'台面与石阶收边',(1.174,-5.772,1.681),(3.416,-2.398,.842),34.,0.),
        (51,'沿台阶看篷底',(-4.512,-5.844,1.678),(-.671,-.922,1.939),26.,0.)),
    '54':(
        (1,'从路上看木门',(-.322,-18.5146,1.8738),(-.6004,-10.7173,.1063),39.575,-.868),
        (11,'从草地看中平台',(-4.3991,-20.0456,1.7604),(-4.4822,-12.2429,-.0035),39.602,-1.329),
        (21,'坡道与右窄阶',(1.34,-8.522,1.785),(-.483,-2.224,1.485),31.,0.),
        (31,'上平台转向木门',(-1.355,-3.061,2.081),(-.302,-.229,1.998),24.,0.),
        (41,'沿坡道看门',(-1.376,-11.51,1.548),(-1.411,-1.028,1.645),36.,0.),
        (51,'从侧面看坡道中平台',(1.631,-6.885,2.379),(-1.38,-5.609,.797),18.16,0.))
}


def make(sid,m):
    red=sid=='53'
    p=RED if red else WOOD
    name='53 第一学生公寓 · 红屏玻璃门' if red else '54 公寓侧门 · 木门与坡道'
    note=('同一门牌与窗台在两处视角重合，题为第一学生公寓。东西位置暂缺独立依据。'
          if red else '木门旁为两段黑栏坡道和右侧窄阶。该入口与书亭旁浅色篷口分开，楼号待核。')
    st=Study(name,p['tag'],Matrix.Identity(4),False,note)
    st.s['HZ2_坐标']='单独复核。正 Y 由路朝门，实际方位和栋号不由场景原点决定。'
    st.s.render.resolution_x,st.s.render.resolution_y=1600,1200
    stairs(st,m,p)
    if red:
        face.red_door(st,m)
        face.fabric(st,m)
        face.red_reveals(st,m)
    else:
        ramp(st,m)
        face.wood_door(st,m)
    face.wings(st,m,red)
    porch_yard.install(st,m,red)
    for frame,label,eye,target,lens,roll in VIEWS[sid]:
        cam=st.view(label,frame,eye,target,lens)
        cam.data.sensor_width=36.
        cam.data.sensor_fit='HORIZONTAL'
        if roll:
            cam.matrix_world=cam.matrix_world @ Matrix.Rotation(radians(roll),4,'Z')
    st.s.frame_set(1)
    return st.record()


def apply():
    m=Finishes()
    items={key:make(key,m) for key in VIEWS}
    activate('53')
    return dict(parts=items,checks=verify())


def verify():
    from porch_walk import verify as inspect_porches
    return inspect_porches(VIEWS)
