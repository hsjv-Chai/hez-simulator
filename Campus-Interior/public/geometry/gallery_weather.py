# SPDX-License-Identifier: GPL-3.0-or-later
"""Daylight on the gallery returns. No view-dependent image planes.

The old panes used alpha alone. Resolve reflection of the opposite stair
and the shield wall, retaining the miniature exhibits on the inside.
All materials below are assigned to scene 31 meshes only.
"""
from kit import d, scene
from survey_parts import require
from gallery_fittings import TAG
from gallery_surface import Finish, PREFIX, plug, stone

PANE = '展窗双界面反射'
LOW = '廊前磨石旧墙裙'
WHITE = '廊底粉白灰浆'


def window():
    f = Finish(PANE,(.158,.21,.205),.104)
    f.mat.diffuse_color = (.107,.176,.191,.153)
    # The depth is modelled by a thin closed volume. Count the two
    # glass-air interfaces only at entry. Exit rays are passed through.
    normal = f.node('NewGeometry')
    fresnel = f.node('Fresnel',1.512).outputs[0]
    # Two panes with an air space. Combine the reflections once on entry.
    pair = f.math('DIVIDE',f.mul(2.,fresnel),f.add(1.,fresnel))
    ratio = f.math('DIVIDE',f.mul(2.,pair),f.add(1.,pair))
    panel = f.noise(.835,3.,.455)
    grit = f.noise(375.,1.58)
    shade = f.ramp(f.add(f.mul(panel,.71),f.mul(grit,.29)),.478,.723,.005,.104)
    clarity = f.ramp(shade,0.,.076,.005,.081)
    glass = f.node('BsdfTransparent',(.853,.879,.862,1.))
    exit_ray = f.node('BsdfTransparent',(1.,1.,1.,1.))
    mirror = f.node('BsdfAnisotropic',(.987,.986,.991,1.),clarity)
    # A very slight change in the local normal breaks the specular outline.
    bow = f.relief(panel,.00091,.234)
    plug(f.t,mirror.inputs['Normal'],bow)
    plug(f.t,fresnel.node.inputs['Normal'],bow)
    sheet = f.node('MixShader',ratio,glass.outputs[0],mirror.outputs[0])
    f.set('Base Color',(.406,.384,.314,1.))
    dust = f.node('MixShader',shade,sheet.outputs[0],f.bs.outputs[0])
    out = f.node('MixShader',normal.outputs['Backfacing'],dust.outputs[0],exit_ray.outputs[0])
    endpoint = next(n for n in f.t.nodes if n.type=='OUTPUT_MATERIAL')
    plug(f.t,endpoint.inputs[0],out.outputs[0])
    return f.ready()


def plinth():
    f = Finish(LOW,(.476,.394,.318),.708)
    x,y,z = f.node('SeparateXYZ',f.pos).outputs[:3]
    tile,detail,rough = f.tile('concrete_floor_03',1.817,.28,.36)
    grit = f.noise(117.,2.55)
    crust = f.noise(8.724,5.,.717)
    large = f.noise(2.,5.,.639)
    streaks = f.noise(1.,3.,.665,f.node('CombineXYZ',f.mul(x,14.),f.mul(y,14.),z).outputs[0])
    lo = f.ramp(f.add(z,f.mul(large,.238)),.953,1.426,1.,0.)
    foot = f.ramp(z,.887,.955,1.,0.)
    drip = f.mul(f.ramp(z,1.306,2.089,.0,1.),f.ramp(streaks,.518,.705,0.,.424))
    veil = f.add(drip,f.add(f.mul(foot,.304),f.mul(lo,.752)))
    sediment = f.mul(veil,f.ramp(crust,.174,.742,.239,1.18))
    flakes = f.ramp(f.mul(grit,crust),.359,.55,0.,.482)
    shade = f.mix(f.tint,(.124,.101,.077,1.),sediment,'MIX')
    base = f.mix(shade,(.758,.698,.62,1.),flakes,'MIX')
    value = f.mul(detail,f.ramp(large,.31,.687,.796,1.126),f.ramp(grit,.25,.696,.681,1.264))
    f.set('Base Color',f.mix(base,value))
    f.set('Roughness',f.ramp(rough,.12,.89,.448,.799))
    f.relief(f.add(tile,f.mul(f.add(f.mul(crust,.355),grit),.427)),.00263,.55)
    return f.ready()


def install():
    from gallery_lab import CASES
    sc = scene('31')
    case = sc.objects[TAG+CASES]
    door = case.data.materials
    require(door.find(TAG+'展窗玻璃')>=0 and door.find(TAG+'实验楼浅米磨石')>=0,
            'Two deep exhibits')
    door[door.find(TAG+'展窗玻璃')] = window()
    door[door.find(TAG+'实验楼浅米磨石')] = plinth()
    oak = sc.objects[PREFIX+'东口弧顶与台基']
    post = sc.objects[PREFIX+'八对廊柱与横梁']
    lime = stone(WHITE,(.893,.863,.827),1.787,.083,.00061)
    for ob in (case,oak,post):
        require(list(ob.users_scene)==[sc] and ob.data.users==1,ob.name+' shared finish')
    for ob in (oak,post):
        i = ob.data.materials.find('象牙白·窗框')
        if i>=0:
            ob.data.materials[i] = lime


def verify():
    from gallery_lab import CASES
    front = scene('31').objects[TAG+CASES]
    glass = front.data.materials.find(PREFIX+PANE)
    require(glass>=0 and front.data.materials.find(PREFIX+LOW)>=0,'Exhibit glazing')
    labels = {n.type for n in front.data.materials[glass].node_tree.nodes}
    require({'FRESNEL','BSDF_TRANSPARENT','MIX_SHADER'}<=labels,'Exhibit reflection')
    return dict(pane_faces=sum(p.material_index==glass for p in front.data.polygons))
