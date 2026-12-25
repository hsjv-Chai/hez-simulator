"""End-to-end byte checks. Read only from both the original and the output folder."""
from pathlib import Path
from hashlib import sha256
import base64
import gzip
import json
import struct
import sys
import zipfile

root=Path(__file__).resolve().parents[2]
dst=root/'滨江校区·离线查看器'
project=root/'Campus-3D'
assets=dst/'assets'
def payload(path):
    return base64.b64decode(path.read_bytes().split(b'"')[1],validate=True)
def checksum(p):
    with p.open('rb') as f:
        h=sha256()
        for block in iter(lambda:f.read(1048576),b''):
            h.update(block)
        return h.hexdigest()

for name,file in (('mesh','滨江校区.glb'),('district','reference/街区环境.glb')):
    assert gzip.decompress(payload(assets/f'{name}.js'))==(project/file).read_bytes()
pngs=list((assets/'prints').glob('*.png'))
assert len(pngs)==45
for png in pngs:
    assert checksum(png)==checksum(project/'renders'/png.name)
    assert checksum(assets/'thumbs'/(png.stem+'.jpg'))==checksum(project/'viewer/thumbs'/(png.stem+'.jpg'))
panos=list((assets/'pano').glob('*.js'))
assert len(panos)==10
for pano in panos:
    data=payload(pano)
    assert data.startswith(b'\xff\xd8') and data.endswith(b'\xff\xd9')
    assert b'/Users/' not in data
    p=data.index(b'\xff\xc0')
    assert struct.unpack_from('>HH',data,p+5)==(4096,8192)
raw=gzip.decompress(payload(assets/'native.js'))
n=struct.unpack_from('<I',raw)[0]
table=json.loads(raw[4:4+n])
assert len(table)==36 and sum(a['count'] for a in table.values())==1892
assert sum(a['count']*a['faces'] for a in table.values())==33872024
html=(dst/'打开校园.html').read_text()
assert '/*CODE*/' not in html and '/Users/' not in html and '../Campus-3D' not in html
assert not any(f for f in dst.rglob('*') if f.suffix.lower() in {'.mp4','.blend','.glb'} or 'frames' in f.parts)
print('Checked original GLBs, 45 identical PNGs, thumbnails, 10 full 8K JPEGs and 1,892 native plant instances.')
if '--archive' in sys.argv:
    archive=dst.with_suffix('.zip')
    with zipfile.ZipFile(archive) as z:
        names={str(p.relative_to(root)):p for p in dst.rglob('*') if p.is_file() and not p.name.startswith('.')}
        assert set(z.namelist())==set(names)
        for name,file in names.items():
            assert sha256(z.read(name)).hexdigest()==checksum(file),name
    print('Verified every packed file:',len(names),'bytes:',archive.stat().st_size)
