"""Directional light for the four calibrated shoots. Keep display lighting
and the independently editable flight lighting in separate view layers."""
from pathlib import Path
import bpy, json, math
from mathutils import Vector

def install(scenes):
    data=json.loads((Path(__file__).resolve().parents[1]/'reference/daylight.json').read_text())
    dx,dy=data['shadowPerHeight']
    angle=data['solarElevationDeg']
    az=data['solarAzimuthFromNorthDeg']
    sun=bpy.data.lights.new('航拍斜阳 · 西',type='SUN')
    sun.energy=4.67
    sun.angle=.024
    sun.color=(1.,.846,.661)
    ob=bpy.data.objects.new('航拍日照 · 高度角约 23°',sun)
    ob.location=(-208.,16.,93.)
    ob.rotation_euler=Vector((dx,dy,-1)).to_track_quat('-Z','Y').to_euler()
    ob['说明']='由 DJI_0138 的顶棚和灯杆阴影估计。用于对照画面，天空、光强与色温作近似。'
    ob['太阳高度角']=angle
    ob['北起顺时针方位角']=az
    group=bpy.data.collections.new('94 航拍参考 · 斜阳')
    group.color_tag='COLOR_02'
    group.objects.link(ob)
    for sc in scenes:
        sc.collection.children.link(group)
        lighting=sc.view_layers[0].layer_collection.children['90 光照与相机'].children['自然光']
        lighting.exclude=True
        sc['日照参考']='根据 DJI_0138 看台屋盖和灯杆投影估计，太阳高度角约 23°。'
        sky=next(n for n in sc.world.node_tree.nodes if n.bl_idname=='ShaderNodeTexSky')
        sky.sun_elevation=math.radians(angle)
        sky.sun_rotation=math.radians(az)
        sky.aerosol_density=2.04
        sky.air_density=1.04
        bg=next(n for n in sc.world.node_tree.nodes if n.bl_idname=='ShaderNodeBackground')
        bg.inputs[1].default_value=.251
        sc.world.mist_settings.start=16.
        sc.world.mist_settings.depth=1056.
        for n in sc.compositing_node_group.nodes:
            if n.bl_idname=='ShaderNodeMixRGB':
                n.inputs[2].default_value=(.616,.631,.662,1.)
        sc.view_settings.look='AgX - Base Contrast'
        sc.view_settings.exposure=-.118
    bpy.context.view_layer.update()
    return ob
