# SPDX-License-Identifier: GPL-3.0-or-later
"""Eight estimated four-thirds still cameras, fitted to shared physical features.
Coordinates in model metres. No plate backgrounds, compositor or private files.
"""
from mathutils import Matrix, Vector
from kit import bpy,scene
from survey_parts import check_views, require
from gallery_surface import PREFIX

LENS = 28.48
CASES = (
    (1201,'临湖弧道看廊端',(
        (0.898244937, -0.124031189, 0.421630523, -44.984393264),
        (0.435097625, 0.115586324, -0.892933289, 111.781075926),
        (0.062016855, 0.985523245, 0.157790506, 1.742770976),)),
    (1206,'回望教学楼转角',(
        (-0.971015823, 0.091733929, -0.220710576, -47.042952347),
        (-0.238969423, -0.354529683, 0.903992433, 114.609214661),
        (0.004678327, 0.930534035, 0.366175536, 1.798401867),)),
    (1211,'廊下望东端',(
        (-0.970762758, -0.001326441, -0.240037305, -44.171530534),
        (-0.238183747, -0.118829839, 0.963923219, 121.130560837),
        (-0.029802182, 0.992913747, 0.115039646, 2.351874956),)),
    (1216,'弧阶俯看园路',(
        (-0.798997102, -0.113556941, 0.590515413, -41.481617750),
        (0.600842572, -0.190488428, 0.776339077, 115.554330726),
        (0.024327662, 0.975099472, 0.220429547, 2.516983923),)),
    (1221,'汀步与柳树',(
        (-0.508235700, -0.194871137, 0.838881227, -44.506005346),
        (0.858930555, -0.043747972, 0.510219970, 109.769259330),
        (-0.062727793, 0.979852721, 0.189615055, 1.805520440),)),
    (1226,'沿湖中段',(
        (0.579322422, -0.123679750, 0.805660506, -53.942514000),
        (0.814973458, 0.070579327, -0.575184164, 126.913385000),
        (0.014275657, 0.989809011, 0.141683900, 1.608982000),)),
    (1231,'柱廊与临展',(
        (0.749685013, -0.062784513, 0.658809902, -41.653680000),
        (0.660969769, 0.120726923, -0.740637546, 115.994207000),
        (-0.033035525, 0.990698297, 0.132005830, 2.355538000),)),
    (1236,'竖牌与长椅',(
        (0.929066461, 0.037091294, -0.368048566, -43.725940439),
        (-0.369716366, 0.125532560, -0.920625540, 115.146427195),
        (0.012054886, 0.991395891, 0.130341350, 2.376205551),)),
)


def pose(rows):
    return Matrix((*rows,(0.,0.,0.,1.)))


def configure(cam,rows):
    cam.matrix_world = pose(rows)
    cam.data.lens = LENS
    cam.data.sensor_width = 36.
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.clip_start = .024
    cam.data.clip_end = 920.


def install(st):
    for frame,title,rows in CASES:
        matrix = pose(rows)
        eye = matrix.translation
        aim = matrix@Vector((0.,0.,-5.))
        cam = st.view(title,None,eye,aim,LENS,frame)
        configure(cam,rows)
        cam['HZ2_依据'] = '与廊道实拍共用透视参照物反推的机位，包含横滚。按4比3画幅查看。非实测焦距。'


def inspect():
    sc = scene('31')
    check_views(sc,PREFIX,[f for f,_,_ in CASES])
    for frame,title,rows in CASES:
        cam = next(m.camera for m in sc.timeline_markers if m.frame==frame)
        err = max(abs(v) for row in (cam.matrix_world-pose(rows)) for v in row)
        require(err<.000027 and cam.name==PREFIX+'视角·'+title,'Camera pose '+title)
        require(abs(cam.data.lens-LENS)<.0001 and cam.data.sensor_fit=='HORIZONTAL'
                and abs(cam.data.sensor_width-36.)<.0001 and not cam.data.shift_x
                and not cam.data.shift_y and not len(cam.data.background_images),
                'Camera optics '+title)
    return len(CASES)
