"""Pack a portable copy with relative paths only. Do not traverse the source project."""
import os
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED

ROOT = Path(__file__).resolve().parent.parent
package = ROOT / '滨江校区·离线查看器'
files = sorted(p for p in package.rglob('*') if p.is_file() and not any(part.startswith('.') for part in p.relative_to(package).parts))
assert all(p.resolve().is_relative_to(package) and not p.is_symlink() for p in files)
assert len(files)==110, len(files)
assert len([p for p in files if p.parent.name=='pano'])==10
assert len([p for p in files if p.parent.name=='prints'])==45
assert not any(p.suffix in {'.blend','.mp4','.glb','.npz'} for p in files)
tmp = ROOT / '.test' / 'campus-viewer' / 'offline.zip.tmp'
with ZipFile(tmp, 'w', compression=ZIP_DEFLATED, compresslevel=3) as archive:
    for file in files:
        codec=ZIP_STORED if file.suffix in {'.png','.jpg'} else ZIP_DEFLATED
        archive.write(file, file.relative_to(ROOT), compress_type=codec)
final=package.with_suffix('.zip')
os.replace(tmp,final)
print(f'{final.name} {final.stat().st_size:,} bytes')
