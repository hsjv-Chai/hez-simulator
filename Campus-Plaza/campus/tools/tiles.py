"""Convert each new panorama to a lightweight preview, a thumbnail and 32 padded WebP tiles."""

import argparse

from render import CAMPUS, WORK, script, stations

parser = argparse.ArgumentParser()
parser.add_argument('ids', nargs='*')
parser.add_argument('--draft', action='store_true')
args = parser.parse_args()
tools = script('textures')
tools.OUT = WORK / 'draft' if args.draft else CAMPUS / 'assets'
for station in stations():
    if not args.ids or station['id'] in args.ids:
        tools.pano(station, args.draft)
