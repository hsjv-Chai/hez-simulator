"""Foliage LOD atlas for glTF. Render original modelled sprays against
transparent film. Four cells share one texture. No external leaf images."""
from pathlib import Path
import random, math, sys
import bpy
from mathutils import Vector
from math import sin,cos,pi

def make(dest):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=5
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.resolution_x=sc.render.resolution_y=1024
    sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.image_settings.color_depth='8'
    sc.render.dither_intensity=.0
    sc.view_settings.view_transform='Standard'
    sc.render.filepath=str(dest)
    eye=bpy.data.cameras.new('枝叶 · 正投影')
    eye.type='ORTHO'
    eye.ortho_scale=4
    cam=bpy.data.objects.new('制图机位',eye)
    sc.collection.objects.link(cam)
    cam.location=(0,0,5)
    sc.camera=cam
    R=random.Random(39220)
    uni=R.uniform
    verts=[];faces=[];colors=[]
    def draw(points,tone):
        n=len(verts)
        verts.extend(tuple(p) for p in points)
        faces.append(tuple(range(n,len(verts))))
        colors.append(max(0,min(11,round(tone))))
    def radial(a,l,h=0):
        return Vector((cos(a)*l,sin(a)*l,h))
    def limb(a,b,w):
        tangent=b-a
        cross=Vector((-tangent.y,tangent.x,0.)).normalized()*w
        draw([a-cross,b-cross*.39,b+cross*.39,a+cross],1.15)
    def leaf(p,a,length,width,bright,dense):
        # Folding around the midrib gives each blade a light and a dark side.
        front=radial(a,length,uni(-.38,.55)*length)
        cross=radial(a+pi*.5,width,uni(-.82,.82)*width)
        tip=p+front+Vector((0,0,-.17*length))
        shoulder=p+front*.405
        mid=shoulder+Vector((0,0,.721*width))
        shade=uni(.8,3.23)
        left=shoulder+cross
        right=shoulder-cross
        nose=p+front*.761
        for sign,side,val in ((1,left,bright),(-1,right,bright-shade)):
            draw([p,side,mid],val-1.)
            draw([side,nose+cross*sign*.59,tip,mid],val)
    for i,(cx,cy) in enumerate(((-1,1),(1,1),(-1,-1),(1,-1))):
        dense=i==3
        center=Vector((cx,cy,0))
        if dense:
            draw([center+Vector((x,y,-1.4)) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],3)
        n=126 if i==0 else (86 if i==1 else 52 if i==2 else 169)
        for k in range(n):
            alpha=k*2.39996+uni(-.17,.17)
            size=uni(.259,.82)
            if i==2:size*=.835+sin(alpha)*.18
            if dense:size=uni(.18,1.39)
            origin=center+radial(alpha+uni(-.6,.64),uni(.002,.217),uni(-.263,.114))
            end=center+radial(alpha,size,uni(.021,.223))
            if dense:
                end.x=min(cx+.948,max(cx-.948,end.x))
                end.y=min(cy+.948,max(cy-.948,end.y))
            point=origin.lerp(end,uni(.435,.654))+radial(alpha+pi*.5,uni(-.111,.111),.077)
            limb(origin,point,.009);limb(point,end,.005)
            tone=uni(6.42,9.913)
            for j in range(11):
                t=(j+uni(.61,1.36))/11.8
                start=origin.lerp(point,t*2) if t<.5 else point.lerp(end,t*2-1.)
                direction=alpha+(-1 if j%2==1 else 1)*uni(.49,1.31)
                length=uni(.083,.174)*(.964 if i!=2 else 1.122)
                width=length*uni(.191,.401)
                far=max(abs(start.x-cx),abs(start.y-cy))
                if far>.99:continue
                length=min(.978-far,length)
                if length<.042:continue
                leaf(start,direction,length,min(width,.40*length),tone+uni(-2.8,2.5)+2.*t,dense)
    mesh=bpy.data.meshes.new('树叶 · 烘焙专用')
    mesh.from_pydata(verts,[],faces)
    for j in range(12):
        ma=bpy.data.materials.new('叶色 %02d'%j)
        ma.use_nodes=True
        t=ma.node_tree
        emit=t.nodes.new('ShaderNodeEmission')
        val=.123+(j/11.)**1.351*.877
        emit.inputs[0].default_value=(val*(.842+.159*j/11.),val,val*(1.-.062*j/11.),1.)
        t.links.new(emit.outputs[0],t.nodes.get('Material Output').inputs[0])
        mesh.materials.append(ma)
    mesh.polygons.foreach_set('material_index',colors)
    mesh.update()
    sc.collection.objects.link(bpy.data.objects.new('实时预览 · 枝叶',mesh))
    bpy.ops.render.render(write_still=True)
    print('Branch atlas written',dest,flush=True)
if __name__=='__main__':make(Path(sys.argv[sys.argv.index('--')+1])/'tiles'/'leaves.png')
