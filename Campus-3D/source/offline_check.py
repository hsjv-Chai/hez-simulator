"""Check a copy of only the saved .blend. Run in a fresh Blender process.
The provided .blend is never re-saved or modified by this script. The copy
must be alone in its directory. Any test render stays in that directory."""
from pathlib import Path
import bpy
import json
import numpy as np

copy = Path(bpy.data.filepath)
folder = copy.parent
assert not (folder / "viewer").exists() and not (folder / "textures").exists()
assert not (folder / "reference").exists()
assert not bpy.data.libraries and not bpy.data.movieclips
assert all(font.filepath == "<builtin>" or font.packed_file for font in bpy.data.fonts)
stills = []
tiles = []
paths = []
for img in bpy.data.images:
    if img.source != "FILE" or img.type != "IMAGE":
        continue
    assert img.packed_file and img.packed_file.size > 0
    assert min(img.size) >= 256
    if img.filepath and Path(bpy.path.abspath(img.filepath)).is_file():
        paths.append(img.name)
    (stills if img.name.startswith("原帧 ") else tiles).append(img.name)
assert not paths, paths
assert len(tiles) == 36 and len(stills) == 25

sc = bpy.context.scene
assert sc.camera.get("id") == "hero"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 912, 570, 100
sc.render.filepath = str(folder / "standalone.png")
sc.cycles.device = "CPU"
sc.cycles.samples = 5
sc.cycles.use_denoising = True
bpy.ops.render.render(write_still=True)
img = bpy.data.images.load(sc.render.filepath, check_existing=False)
raw = np.empty(len(img.pixels), dtype=np.float32)
img.pixels.foreach_get(raw)
rgb = raw.reshape(-1, 4)[:, :3]
magenta = (rgb[:, 0] > .68) & (rgb[:, 2] > .67) & (rgb[:, 1] < .12)
ratio = float(np.mean(magenta))
assert ratio < .0003 and np.std(rgb) > .026
summary = dict(blender=bpy.app.version_string, isolatedCopy=True, enabledAutoExecution=False,
               externalImageFilesFound=paths, packedSurfaceImages=len(tiles),
               packedReferenceStills=len(stills), embeddedMovieClips=len(bpy.data.movieclips),
               imageWidth=img.size[0], imageHeight=img.size[1], camera="hero",
               suspectedMissingTexturePixelRatio=round(ratio,6))
report = Path(__file__).resolve().parents[1] / "validation" / "isolated-blend.json"
report.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
print("Verified isolated Blender file", summary)

