"""Compile this revision's sky at its startup size."""

from render import CAMPUS, WORK, script

tools = script('textures')
entry = WORK / 'entry'
assets = CAMPUS / 'assets'
tools.write(assets / 'sky.webp', tools.resize(tools.read(entry / 'sky.png'), 2048), 84)
