"""Bake compact albedo tiles with Blender for the portable materials.
The high resolution editable node graphs in the .blend stay untouched."""
from pathlib import Path
import sys,bpy
source=Path(__file__).resolve().parent
sys.path.insert(0,str(source))
from palette import loaded,DB
def bake(work):
    dst=work/'tiles'
    dst.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=1;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.cycles.device='CPU'
    sc.render.bake.margin=0
    sc.render.bake.use_clear=True
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=90
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,0))
    plane=bpy.context.active_object
    mesh=plane.data;uv=mesh.uv_layers.active
    for key,spec in DB.items():
        if not spec.get('image') or key in ['pine','oldBrick','taiRock','stoneRock','whBrick','tilePale','tileDull']:continue
        # Set our metric UVs and use a separate normalized map for the bake target.
        size=spec['sz'];sx,sy=size if isinstance(size,tuple) else (size,size)
        for i in range(len(uv.data)):
            pos=mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv=((pos.x+.5)*sx,(pos.y+.5)*sy)
        uv.active_render=True
        if not mesh.uv_layers.get('baked'):
            new=mesh.uv_layers.new(name='baked')
            for i in range(len(new.data)):
                a=mesh.vertices[mesh.loops[i].vertex_index].co
                new.data[i].uv=(a.x+.5,a.y+.5)
        uv=mesh.uv_layers[0]
        mesh.uv_layers.active_index=1
        mesh.uv_layers[0].active_render=True
        mat=loaded(key)
        mesh.materials.clear();mesh.materials.append(mat)
        n=mat.node_tree
        out=n.nodes.get('Material Output')
        shader=n.nodes.get('Principled BSDF')
        # The portable atlas is tileable; world weathering remains exclusive to Cycles.
        col=shader.inputs['Base Color'].links[0].from_socket
        if key=='waterWall':col=col.node.inputs[1].links[0].from_socket
        if spec.get('weather',0)>0:col=col.node.inputs[1].links[0].from_socket
        emit=n.nodes.new('ShaderNodeEmission')
        n.links.new(col,emit.inputs[0]);n.links.new(emit.outputs[0],out.inputs[0])
        w=1024 if key in ('brick','tile','redTile','pitch','grass') else 512
        img=bpy.data.images.new('albedo_'+key,width=w,height=w,alpha=False)
        dstnode=n.nodes.new('ShaderNodeTexImage');dstnode.image=img
        for q in n.nodes:q.select=False
        dstnode.select=True;n.nodes.active=dstnode
        bpy.ops.object.bake(type='EMIT',margin=0,uv_layer='baked',use_clear=True)
        img.file_format='JPEG';img.filepath_raw=str(dst/(key+'.jpg'))
        img.save()
        print('BAKED',key,w,flush=True)
        mesh.materials.clear()
    import canopy_atlas
    canopy_atlas.make(dst/'leaves.png')
if __name__=='__main__':bake(Path(sys.argv[sys.argv.index('--')+1]))
