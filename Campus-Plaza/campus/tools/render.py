"""Render the expanded tour from the same composite, camera convention and sun as the plaza."""

import importlib.util
import json
import sys
from pathlib import Path

CAMPUS = Path(__file__).resolve().parents[1]
WORK = CAMPUS.parents[1] / '.test/campus'
WORK.mkdir(parents=True, exist_ok=True)


def script(name):
    spec = importlib.util.spec_from_file_location('plaza_' + name, CAMPUS.parent / 'tools' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.WORK = WORK
    return module


def stations():
    return [
        v
        for src in ('outdoors', 'rooms')
        if (path := CAMPUS / 'src' / (src + '.json')).exists()
        for v in json.loads(path.read_text())
    ]


def all_stations():
    front = json.loads((CAMPUS.parent / 'src/views.json').read_text())
    return [dict(v, eye=1.78) for v in front] + stations()


def receiver(mesh, center, width, height):
    # A single plane at plaza level would fall under the lawn, track and
    # raised paving. Use the same field of support heights as walking.
    import numpy as np

    a = np.load(WORK / 'yard.npz')
    z = a['z']
    z = np.where((z < -0.12) | (z > 0.31), 0.20, z)
    z = np.maximum.reduce([np.roll(z, (j, i), (0, 1)) for i in (-2, 0, 2) for j in (-2, 0, 2)])
    nx, ny = 2 * width + 1, 2 * height + 1
    x, y = np.meshgrid(np.linspace(-width / 2, width / 2, nx), np.linspace(-height / 2, height / 2, ny))
    i = np.rint((x + center[0] - a['x']) / a['step']).astype(int).clip(0, z.shape[1] - 1)
    j = np.rint((y + center[1] - a['y']) / a['step']).astype(int).clip(0, z.shape[0] - 1)
    v = np.stack((x, y, z[j, i] + 0.013), axis=-1).reshape(-1, 3)
    corners = np.arange(nx * ny).reshape(ny, nx)[:-1, :-1].reshape(-1, 1)
    mesh.from_pydata(v.tolist(), [], (corners + [0, 1, nx + 1, nx]).tolist())


if __name__ == '__main__':
    import bpy

    # Only the exterior walls, roof and exterior frames of this building
    # are part of the tour, even through nearby windows.
    for item in json.loads((WORK / 'scene.json').read_text())['objects']:
        if item['house'] == 'aquatic' and not item['facade']:
            bpy.data.objects[item['name']].hide_render = True
    renderer = script('render')
    renderer.STATIONS = {s['id']: (s['x'], s['y'], s['eye']) for s in all_stations()}
    if 'silver' in sys.argv:
        # Radiance around the water-drop artwork. No visitor camera or
        # collision data is moved to this temporary location.
        for obj in bpy.data.objects:
            if obj.name.startswith('水滴 · 抛光不锈钢'):
                obj.visible_camera = False
        renderer.STATIONS = {'silver': (-63.75, 88.25, 2.13)}
    # The fine plaza irradiance and the small fountain probe are baked
    # from this same campus revision. Leave the separate plaza tour intact.
    entry = 'spring' in sys.argv and ('--bake' in sys.argv or '--probe' in sys.argv)
    if entry:
        renderer.WORK = WORK / 'entry'
    else:
        bake_ground = renderer.bake
        renderer.bake = lambda s, eye: bake_ground(s, eye, (18, 130), 544, 272, 8192, False, receiver)
    renderer.capture()
    if 'silver' in sys.argv:
        tools = script('textures')
        pic = tools.read(WORK / 'pano-2048/silver.png')
        tools.write(CAMPUS / 'assets/silver.webp', tools.resize(pic, 1536), 82)
    if '--probe' in sys.argv:
        tools = script('textures')
        pic = tools.read(renderer.WORK / 'reflection.png')
        tools.write(CAMPUS / 'assets/entry-probe.webp', tools.resize(pic, 1536), 81)
    if '--bake' in sys.argv:
        tools = script('textures')
        irradiance = tools.read(renderer.WORK / 'light.png')
        if entry:
            tools.write(CAMPUS / 'assets/entry-light.webp', irradiance, 90)
        else:
            for w, name in [(2048, 'light'), (4096, 'light-hd')]:
                tools.write(CAMPUS / 'assets' / (name + '.webp'), tools.resize(irradiance, w), 90)
