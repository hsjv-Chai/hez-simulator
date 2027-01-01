# SPDX-License-Identifier: GPL-3.0-or-later
"""The pierced stone at the end of the bench. Scene 31 only.

Coordinate frame of the stone slab in gallery_scholar. Local zero height
here is the *top* of the slab. Opposite passes in V53 constrain the cap,
piercing, inclined joint and the two feet. Back and buried rock estimated.
"""
from math import atan2
import numpy as np
from mathutils import Matrix
from kit import Shape, scene
from survey_parts import require
from gallery_scholar import CENTRE, ANGLE, BASE, HEIGHT
from gallery_surface import PREFIX
from gallery_stones import irregular, piece, cut, join, patina, sharpen, PATINA
from gallery_boughs import contour

CRAG = '竺像旁·穿孔太湖石'
XY = (1.362,.491)
HEADING = atan2(-.6,.8)
NOTE = '石面由坐像正侧两轮视角校准。保留中孔、裂槽、帽石和向右落地的前脚。背面和入土部分为估计。'


def frame():
    return (Matrix.Translation((*CENTRE,BASE+HEIGHT)) @ Matrix.Rotation(ANGLE,4,'Z')
           @ Matrix.Translation((*XY,0.)) @ Matrix.Rotation(HEADING,4,'Z'))


def profile(x,y,z):
    def rib(table,lean=.0,radius=.022):
        # Each section stores the two projecting edges and depths. Linear
        # breaks are the actual arrises. Round only within the worn radius.
        zz,l,r,p,q = zip(*table)
        a,b,c,d = [np.interp(z,zz,t).astype('f') for t in (l,r,p,q)]
        cx = x-.5*(a+b)
        cy = y-lean*cx
        return piece(a-x,x-b,c-cy,cy-d,
                     .897*(a-x)+.632*(c-cy)+.038,
                     .815*(x-b)+.812*(c-cy)+.075,
                     .623*(x-b)+.947*(cy-d)+.037,
                     .694*(a-x)+.886*(cy-d)+.044,
                     zz[0]-z,z-zz[-1],w=radius)

    plinth = rib(((-.789,-.464,.531,-.186,.327),
                  (-.565,-.434,.565,-.164,.358),
                  (-.297,-.324,.591,-.069,.314),
                  (-.112,-.426,.487,-.087,.311),
                  (.031,-.233,.301,-.064,.253),
                  (.147,-.062,.176,.015,.219)),lean=.026)
    lobe = rib(((-.458,-.339,-.18,-.039,.279),
                (-.218,-.41,-.129,-.069,.308),
                (-.029,-.523,-.03,-.116,.35),
                (.108,-.614,-.063,-.062,.321),
                (.259,-.653,-.089,-.036,.296),
                (.367,-.737,-.185,.031,.292),
                (.446,-.669,-.216,.145,.241)),lean=-.102)
    lobe = cut(lobe,z+.377*x-.18-.148*y,.015)
    plinth = join(plinth,lobe,.046)
    leg = rib(((-.596,.065,.577,-.16,.339),
               (-.326,.094,.627,-.242,.331),
               (-.179,.153,.561,-.091,.318),
               (-.063,.061,.573,-.139,.307),
               (.129,.042,.546,-.187,.245),
               (.205,.07,.42,-.17,.249),
               (.369,.108,.357,-.168,.221),
               (.571,.191,.411,-.131,.209),
               (.724,.307,.414,-.048,.147)),lean=.072)
    crown = rib(((.142,-.1,.085,-.082,.283),
                 (.214,-.247,.123,-.109,.323),
                 (.306,-.283,.193,-.197,.31),
                 (.411,-.338,.164,-.219,.321),
                 (.62,-.349,.12,-.239,.236),
                 (.774,-.328,.147,-.227,.185),
                 (.866,-.408,.212,-.164,.079),
                 (.913,-.323,.02,-.084,.001)),lean=.083)
    # The separate blade under the cap slopes through the main ridge.
    shelf = rib(((.249,-.189,.116,-.174,.202),
                 (.382,-.067,.202,-.221,.172),
                 (.548,.101,.256,-.241,.104),
                 (.714,.228,.294,-.125,.073)),lean=.248)
    foot = join(plinth,leg,.047)
    cap = join(crown,shelf,.037)
    a = join(foot,cap,.018)
    # Recess between the two laminae. It opens on the front only.
    seam = x-.576*z+.14
    lip = np.maximum.reduce(np.broadcast_arrays(abs(seam)-.017,y+.107,.32-z,z-.682))
    a = cut(a,-lip,.019)
    # A through-piercing slants into the shoulder. The narrower lower end
    # and back edge align only in the more frontal photographs.
    t = x+.028+.072*y-.052*z
    b = z-.083-.31*t+.122*y
    hole = piece(abs(t)-.059,b-.135,-.164-b,
                 .806*abs(t)+.625*abs(b)-.109,w=.044)
    a = cut(a,-hole,.022)
    return a


# Measured X,Y,Z adjustments, in mm. Each row contains seven XYZ triples.
# Three rows span the width of the stone (21 x 21 grid).
# The flat area at the rear is left alone where it was not observable.
ADJUST = (
    (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 3, 1),
    (0, 5, 3, -1, 6, 4, -2, 5, 6, -4, 1, 8, -7, -5, 12, -8, -10, 16, -5, -11, 17),
    (-2, -10, 14, 1, -11, 12, 4, -12, 11, 5, -13, 10, 6, -11, 9, 5, -8, 6, 4, -6, 4),
    (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 5, 2),
    (-1, 10, 5, -1, 13, 7, -2, 10, 9, -6, 3, 13, -12, -8, 21, -15, -19, 29, -10, -20, 30),
    (-4, -15, 23, 1, -16, 20, 8, -19, 19, 10, -23, 19, 11, -20, 15, 8, -12, 9, 6, -8, 6),
    (0, 0, 0, 0, 0, 0, 0, 0, 0, -1, -1, 0, 0, 0, 0, 0, 1, 1, 1, 7, 3),
    (-2, 23, 10, -1, 32, 15, -2, 25, 14, -9, 13, 20, -23, -11, 38, -32, -35, 57, -17, -33, 56),
    (-6, -21, 39, 1, -25, 37, 18, -32, 37, 17, -44, 38, 21, -38, 28, 15, -20, 16, 10, -11, 10),
    (-1, 0, 0, -1, 0, 0, -1, -1, 0, -1, -2, 0, -1, -3, 0, 0, -2, 0, 2, 8, 3),
    (-5, 45, 18, -2, 67, 29, 1, 52, 21, -9, 35, 24, -27, 6, 45, -26, -2, 47, -16, 6, 27),
    (-4, 15, 15, 2, 2, 35, 26, -10, 58, 8, -43, 56, 27, -38, 30, 22, -21, 20, 14, -11, 12),
    (-1, 0, 0, -2, -1, 0, -3, -2, -1, -4, -3, -1, -4, -7, -1, -2, -10, -1, 0, 3, 1),
    (-10, 42, 15, -4, 57, 24, 4, 48, 16, 1, 36, 8, -10, 26, 14, -20, 22, 14, -17, 40, -10),
    (1, 45, -25, 14, 29, -8, 22, 22, 24, 4, -7, 33, 44, -7, 30, 29, -8, 19, 17, -6, 11),
    (-3, -1, -1, -4, -1, -1, -7, -2, -1, -10, -5, -2, -12, -12, -1, -6, -19, 4, 1, -1, 10),
    (-3, 39, 24, -4, 48, 19, -5, 9, 12, -1, 19, 7, -15, 37, 17, -28, 58, 21, -17, 86, -6),
    (10, 91, -35, 29, 60, -47, 24, 53, -11, 2, 26, 6, 35, 6, 8, 23, -1, 9, 14, -2, 6),
    (-5, -1, -1, -8, -1, -2, -14, -3, -3, -21, -5, -5, -21, -9, -3, -8, -24, 9, 0, -15, 11),
    (-13, 25, 14, -21, 64, 15, -40, 30, 11, -22, -7, 10, -13, 0, 26, -15, 40, 36, -4, 59, 19),
    (24, 78, 0, 20, 41, -19, 5, 45, 18, -25, 33, 22, 2, 5, 11, 9, -2, 5, 8, -2, 3),
    (-7, 0, -1, -13, -1, -3, -27, -2, -6, -43, -1, -12, -26, 22, -9, -6, 16, 3, 2, -2, 6),
    (-19, -5, 11, -35, 31, -4, -69, 7, -2, -50, -8, -12, -13, -24, -3, 0, 11, 13, -1, 19, 12),
    (10, 40, 5, -2, 30, 2, 4, 53, 9, -21, 23, 13, 1, -9, 1, 5, -5, 1, 5, -2, 1),
    (-9, 0, -2, -17, 0, -4, -40, -2, -9, -67, -4, -18, -32, 9, -13, -3, 2, -4, 25, -4, 4),
    (1, 21, -11, -14, 53, -31, -47, 39, -14, -44, 16, -2, -7, 3, 13, 17, 33, 4, -1, 33, 5),
    (-1, 35, 6, -2, 15, 7, -5, 50, -6, -8, 54, -9, 8, 16, -5, 7, 2, -1, 4, 0, 0),
    (-7, 2, -1, -12, 4, -3, -21, 7, -10, -29, 12, -19, -10, 5, -6, -6, -26, 11, 14, -8, 9),
    (6, 33, -5, -12, 73, -3, -15, 56, 6, -6, 17, -2, 30, 12, -3, 53, 28, -15, 14, 27, -17),
    (9, 29, -17, -3, 43, -4, -9, 38, -44, -8, 38, -33, 7, 13, -6, 5, 3, -1, 4, 1, 0),
    (-5, 5, 2, -7, 8, -1, -8, 14, -9, 5, 21, -19, 17, 13, -16, 1, -14, 2, 10, -1, 4),
    (6, 25, 2, 4, 41, 11, 2, 27, 28, 10, -5, 4, 36, -26, 4, 42, 10, 18, 2, 9, 11),
    (-14, 20, 11, -43, 41, 2, -44, 34, -35, -7, 20, -24, 6, 6, -6, 4, 2, -2, 3, 1, -1),
    (-5, 8, 7, -5, 14, 7, 1, 32, -8, 10, 35, 3, 16, 12, 24, 6, 13, 13, 4, 20, 9),
    (7, 43, 20, 17, 64, 35, 9, 55, 54, 15, 22, 32, 22, -14, 13, 6, -4, 27, 2, 26, 1),
    (-17, 9, 11, -44, 9, 1, -21, 3, -16, 1, 1, -11, 5, 0, -5, 3, 0, -2, 2, 0, -1),
    (-5, 9, 13, -5, 19, 18, 15, 38, -13, 25, 14, 20, 22, -13, 52, 7, -8, 31, -2, 7, 14),
    (3, 31, 15, 10, 38, 17, 7, 26, 26, 16, 46, 4, 38, 15, -12, 30, -9, -5, 36, 24, -11),
    (15, -13, -6, -17, -29, 5, 11, -25, -10, 15, -12, -9, 8, -4, -5, 4, -1, -2, 2, -1, -1),
    (-3, 6, 8, -1, 11, 9, 8, 18, -3, 12, 8, 7, 8, -9, 26, -1, -8, 16, -10, -5, 6),
    (-2, 15, 5, 7, 38, 5, -2, 35, 9, 16, 11, 1, 38, 23, -15, 47, 0, -41, 23, -14, -12),
    (25, -54, -12, 17, -60, -10, 33, -31, -18, 20, -13, -11, 10, -5, -5, 5, -2, -2, 3, -1, -1),
    (-1, 3, 4, 0, 5, 4, 3, 6, 1, 3, 2, 4, 1, -4, 9, -6, -6, 5, -15, -6, -2),
    (-8, 14, 0, 1, 19, 2, -3, -5, -1, 3, -9, -13, -1, 30, -21, 10, 10, -33, 30, -25, -21),
    (46, -64, -26, 56, -67, -33, 67, -28, -40, 36, -12, -20, 14, -5, -7, 6, -2, -3, 3, -1, -1),
    (0, 2, 2, 0, 2, 2, 0, 2, 1, 0, 0, 2, -3, -3, 4, -8, -6, 3, -15, -7, -2),
    (-9, 23, -1, -2, 34, 2, -1, 6, 2, -13, 0, 6, 12, 10, -7, 20, -23, -12, 44, -31, 12),
    (63, -28, -19, 65, -63, 2, 62, -33, -11, 31, -13, -8, 14, -5, -4, 6, -2, -2, 3, -1, -1),
    (0, 1, 1, 0, 1, 1, -1, 1, 1, -2, 0, 3, -5, -3, 5, -12, -7, 11, -19, -17, 19),
    (-11, -6, 6, 1, 19, -2, 11, 12, -3, 2, 0, -1, 11, 9, -1, 26, -29, 8, 23, -31, 42),
    (57, -37, 21, 58, -55, 29, 47, -32, 8, 23, -13, 1, 10, -5, -1, 5, -2, -1, 2, -1, 0),
    (0, 0, 0, 0, 0, 1, -1, 0, 1, -3, 0, 3, -7, 0, 7, -14, -1, 17, -15, -4, 35),
    (-2, 7, -2, 0, -20, 7, 1, -6, 27, 4, 4, 6, 13, 1, -19, 14, -13, -8, 24, 6, 12),
    (30, -11, 14, 30, -27, 20, 22, -16, 8, 13, -8, 3, 6, -3, 1, 3, -2, 0, 2, -1, 0),
    (0, 0, 0, 0, 0, 0, -1, 1, 1, -3, 2, 2, -7, 4, 5, -14, 11, 13, -9, 24, 24),
    (-2, 19, 0, -11, 9, -3, -6, -4, -13, 2, -17, -28, 14, -14, -41, 20, 22, -28, 44, 41, -13),
    (31, 19, -5, 17, -2, 4, 11, -5, 3, 7, -3, 1, 3, -2, 0, 2, -1, 0, 1, -1, 0),
    (0, 0, 0, 0, 0, 0, -1, 1, 0, -2, 2, 0, -4, 5, 0, -5, 12, -3, -1, 24, -16),
    (1, 27, -12, -14, 36, -21, -12, 18, -47, -6, 2, -64, 2, 1, -77, 9, 9, -66, 23, 22, -34),
    (16, 11, -13, 10, 3, -3, 6, -1, 0, 3, -1, 0, 2, -1, 0, 1, 0, 0, 1, 0, 0),
    (0, 0, 0, 0, 0, 0, -1, 1, 0, -1, 2, 0, -2, 4, -2, -2, 9, -5, -1, 16, -12),
    (-1, 20, -13, -8, 23, -20, -8, 16, -36, -6, 7, -50, -1, 4, -56, 4, 5, -50, 10, 9, -28),
    (9, 6, -13, 6, 3, -4, 4, 0, -1, 2, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0),
)


def correct(points):
    x,y,z = points.T
    cells = np.asarray(ADJUST).reshape((441,3))
    t = np.column_stack(((x+.8)/.076,(z+.54)/.077))
    i = np.floor(t).astype('i').clip(0,19)
    u,w = (t-i).clip(0.,1.).T
    k = i[:,0]+21*i[:,1]
    delta = (cells[k]*((1.-u)*(1.-w))[:,None]+cells[k+1]*(u*(1.-w))[:,None]
            +cells[k+21]*((1.-u)*w)[:,None]+cells[k+22]*(u*w)[:,None])
    fade = ((.377-y)/.36).clip(0.,1.)
    fade *= fade*(3.-2.*fade)
    points += .001*delta*fade[:,None]


def sculpture(step=.01):
    origin = np.array((-.858,-.548,-.889),dtype='f')
    axes = [np.arange(lo,hi,step,dtype='f') for lo,hi in zip(origin,(.764,.549,1.009))]
    x,y,z = np.ix_(*axes)
    field = profile(x,y,z)
    # Fractures have oblique bedding; the face is flatter than the roots.
    a = .948*x+.19*y-.372*z
    b = .407*x-.533*y+.849*z
    mass = irregular(a,y,b,5)
    field += mass*(.73+.27*np.minimum(1.,np.abs((z-.62)*4.5)))
    field += .013*np.sin(19.*a+3.22*y)*np.sin(24.3*b-8.61*a)
    for axis in range(3):
        field = .655*field+.1725*(np.roll(field,1,axis)+np.roll(field,-1,axis))
    result = contour(field,step,origin,euler=0)
    require(result is not None,'Stone aperture changed')
    v,f = result
    sharpen(v,f,2)
    correct(v)
    # Material coordinates count from the soil, unlike the seat survey.
    v[:,2] += HEIGHT
    stains = patina(v,f,2)
    v[:,2] -= HEIGHT
    return v,f,stains


def install(st,material):
    v,faces,attr = sculpture()
    g = Shape()
    g.solid(v.tolist(),faces.tolist(),material,range(len(faces)))
    ob = st.add('园石',CRAG,g,(0.,0.,0.),note=NOTE)
    ob.matrix_world = frame()
    layer = ob.data.color_attributes.new(name=PATINA,type='FLOAT_COLOR',domain='POINT')
    layer.data.foreach_set('color',attr.ravel())
    ob.data.update()
    return ob


def verify():
    ob = scene('31').objects[PREFIX+CRAG]
    me = ob.data
    require(len(me.vertices)+len(me.polygons)==len(me.edges) and
            PATINA in me.color_attributes and ob.name not in scene('01').objects,'Through aperture')
    pt = np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',pt.ravel())
    z = pt[:,2]+BASE+HEIGHT
    require(-.04<z.min()<.18 and 1.693<z.max()<1.841,'Pond boulder levels')
    return dict(holes=1,crest_m=round(float(z.max()),3),faces=len(me.polygons))
