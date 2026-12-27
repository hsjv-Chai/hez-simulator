"""Encode the startup maps from the original, lossless plaza render cache."""

from render import CAMPUS, WORK, script

tools = script('textures')
plaza = WORK.parent / 'plaza'
assets = CAMPUS / 'assets'
# These images remain in the loading budget for every starting position.
# Retain the full alpha atlas for the tree edges. The transient cover is
# replaced once WebGL presents a frame.
tools.write(assets / 'leaves.webp', tools.read(plaza / 'atlas.png'), 81)
tools.write(assets / 'sky.webp', tools.resize(tools.read(plaza / 'sky.png'), 2048), 84)
cover = tools.viewport(tools.read(plaza / 'pano-8192/spring.png'), tools.VIEWS[0], 960, 600)
tools.write(assets / 'cover.webp', cover, 80)
