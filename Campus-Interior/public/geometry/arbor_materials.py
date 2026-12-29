# SPDX-License-Identifier: GPL-3.0-or-later
"""Tree-only materials. Original plaster, bark and hedges remain untouched."""
import numpy as np
import bpy
from arbor_mesh import BARK, PAINT, LEAF

RELIEF = '乔木 · 叶脉与叶缘 128×256'
TRUNK = '乔木 · 香樟树皮 · 顺枝'
LIME = '乔木 · 树干涂白 · 浅纹'
BLADE = '乔木 · 叶脉 '
UV = '树皮弧长与叶脉'
BLEND = '枝领过渡'


def vein_pixels():
    """Same unsigned LCG and foliar relief as campus/src/canopy.js, in UV order."""
    w,h=128,256
    seed=35
    def jitter():
        nonlocal seed
        for _ in range(w*h):
            seed=(1664525*seed+1013904223)&0xffffffff
            yield seed/4294967296.
    i,j=np.meshgrid(np.arange(w),np.arange(h))
    x=(i+.5)*2./w-1.
    t=(j+.5)/h
    u=np.abs(x)
    rib=np.exp(-1700*u*u)
    side=7.6*t-2.2*u+.64*u*u+.18*(x>0.)
    veins=np.exp(-160*(side-np.round(side))**2)
    grain=(.21*(np.fromiter(jitter(),float).reshape((h,w))-.5)
           +.032*np.sin(x*17+3*np.cos(t*20))
           +.03*np.sin(x*32+t*19)*np.cos(t*48-x*24))
    light=.76+.32*t+.39*rib+.125*veins-.12*u+.092*np.sign(x)+grain
    return np.floor(np.clip(light*156,0.,255.)+.5).astype('uint8')


def image():
    if bpy.data.images.get(RELIEF):
        raise ValueError('Unexpected leaf atlas in source')
    img=bpy.data.images.new(RELIEF,width=128,height=256,alpha=False,float_buffer=False)
    img.colorspace_settings.name='Non-Color'
    buf=np.ones((128*256,4),'f')
    buf[:,:3]=vein_pixels().reshape((-1,1))/255.
    img.pixels.foreach_set(buf.ravel())
    img.update()
    img.pack()
    return img


def _node(tree,kind,label,x,y):
    n=tree.nodes.new('ShaderNode'+kind)
    n.location=(x,y)
    n.label=label
    return n


def leaf(source,atlas):
    result=source.copy()
    result.name=BLADE+source.name[len(LEAF):]
    nt=result.node_tree
    link=nt.links.new
    surface=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    below=next(n for n in nt.nodes if n.type=='BSDF_TRANSLUCENT')
    axes=_node(nt,'UVMap','叶柄到叶尖',-1180,215)
    axes.uv_map=UV
    tex=_node(nt,'TexImage','主脉与侧脉',-967,216)
    tex.image=atlas
    tex.extension='EXTEND'
    link(axes.outputs['UV'],tex.inputs['Vector'])
    tint=_node(nt,'Math','叶面明暗',-630,258)
    tint.operation='MULTIPLY_ADD'
    tint.inputs[1].default_value=1.22
    tint.inputs[2].default_value=.37
    link(tex.outputs['Color'],tint.inputs[0])
    for line,(slot,factor) in enumerate(((surface.inputs['Base Color'],.84),(below.inputs['Color'],.48))):
        blend=_node(nt,'MixRGB','透光面' if line else '叶面色',-328,355-248*line)
        blend.blend_type='MULTIPLY'
        blend.inputs[0].default_value=factor
        blend.inputs[1].default_value=slot.default_value
        link(tint.outputs[0],blend.inputs[2])
        link(blend.outputs[0],slot)
    bump=_node(nt,'Bump','叶面细脉',-315,-174)
    bump.inputs['Strength'].default_value=.22
    bump.inputs['Distance'].default_value=.0008
    link(tex.outputs['Color'],bump.inputs['Height'])
    link(bump.outputs['Normal'],surface.inputs['Normal'])
    return result


def collar_weights(v,info):
    """The same texture projection on both sides of each shared rim."""
    weights = np.zeros(len(v),dtype='f')
    n = info.get('core_vertices',0)
    for ring in info.get('outlets',[]):
        joint = v[ring]
        centre = joint.mean(0)
        radius = np.linalg.norm(joint-centre,axis=1).max()
        distance = np.linalg.norm(v[:n]-centre,axis=1)
        t = np.clip(1.83-.83*distance/radius,0.,1.)
        weights[:n] = np.maximum(weights[:n],t*t*(3.-2.*t))
    return weights


def transition(nt,normal):
    # The native bark runs along the tangent of each limb. On the collar,
    # fade to a common box projection, without a visible split in the grain.
    tex=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and 'color' in n.image.name)
    targets=[link.to_socket for link in tex.outputs['Color'].links]
    coord=next(n for n in nt.nodes if n.type=='TEX_COORD')
    weight=_node(nt,'Attribute','枝领过渡',-1490,888)
    weight.attribute_name=BLEND
    xyz=_node(nt,'VectorMath','枝领投影尺度',-1480,600)
    xyz.operation='SCALE'
    xyz.inputs['Scale'].default_value=1./1.27
    proj=_node(nt,'TexImage','枝领树皮',-1260,755)
    proj.image=tex.image
    proj.projection='BOX'
    proj.projection_blend=.36
    tint=_node(nt,'MixRGB','干枝纹理过渡',-920,841)
    strength=_node(nt,'Math','枝领法线过渡',-958,-638)
    strength.operation='MULTIPLY_ADD'
    strength.inputs[1].default_value=-.535
    strength.inputs[2].default_value=.57
    link=nt.links.new
    link(coord.outputs['Object'],xyz.inputs[0])
    link(xyz.outputs['Vector'],proj.inputs[0])
    link(weight.outputs['Fac'],tint.inputs[0])
    link(tex.outputs['Color'],tint.inputs[1])
    link(proj.outputs['Color'],tint.inputs[2])
    for slot in targets:
        link(tint.outputs['Color'],slot)
    link(weight.outputs['Fac'],strength.inputs[0])
    link(strength.outputs[0],normal.inputs['Strength'])


def bark(painted):
    result=bpy.data.materials[BARK].copy()
    result.name=LIME if painted else TRUNK
    nt=result.node_tree
    surface=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    normal=next(n for n in nt.nodes if n.type=='NORMAL_MAP')
    normal.inputs['Strength'].default_value=.19 if painted else .57
    normal.uv_map=UV
    # Native metric UVs follow each branch. Reuse the packed camphor
    # maps from the campus; no web texture files or downloads are needed.
    scale=next(n for n in nt.nodes if n.type=='VECT_MATH')
    for slot in scale.inputs:
        if slot.type=='VECTOR' and not slot.is_linked and slot.enabled:
            slot.default_value=(1./1.27,1./1.27,1.)
    base=surface.inputs['Base Color']
    rgb=base.links[0].from_socket
    mix=_node(nt,'MixRGB','薄涂白' if painted else '树皮底色',
              surface.location.x-236, surface.location.y+318)
    mix.blend_type='MIX' if painted else 'MULTIPLY'
    mix.inputs[0].default_value=.942 if painted else .81
    nt.links.new(rgb,mix.inputs[1])
    if painted:
        white=bpy.data.materials[PAINT].diffuse_color[:]
        mix.inputs[2].default_value=white
        result.diffuse_color=white
    else:
        mix.inputs[2].default_value=(.83,.78,.70,1.)
        transition(nt,normal)
    nt.links.new(mix.outputs[0],base)
    return result


class Palette:
    def __init__(self):
        self.table={BARK:bark(False), PAINT:bark(True)}
        self.atlas=image()

    def __getitem__(self,key):
        if key.startswith(LEAF) and key not in self.table:
            self.table[key]=leaf(bpy.data.materials[key],self.atlas)
        return self.table[key] if key in self.table else bpy.data.materials[key]
