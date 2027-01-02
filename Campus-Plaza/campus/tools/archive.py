"""Package only the visitor build, its server, instructions and the same-view comparisons."""

import hashlib
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from render import all_stations

campus = Path(__file__).resolve().parents[1]
build = campus / 'dist'
work = campus.parents[1] / '.test' / 'campus'
name = '滨江校区·全校漫游测试版'
files = {
    '使用说明.txt': campus / '使用说明.txt',
    '打开全校漫游.command': campus / '打开全校漫游.command',
    '同机位画质对比.html': work / 'qa' / '同机位画质对比.html',
    '同机位材质对比.html': work / 'qa' / '同机位材质对比.html',
    'tools/server.mjs': campus.parent / 'tools' / 'server.mjs',
}
public = re.compile(
    r'(?:(?:index\.html|tour-[0-9a-f]{12}\.js)(?:\.br|\.gz)?|credits\.txt|'
    r'plaza-[0-9a-f]{12}/[a-z0-9-]+\.(?:webp|(?:glb|json)(?:\.br|\.gz)?))'
)
for path in sorted(build.rglob('*')):
    if path.is_symlink():
        raise ValueError(path)
    if path.is_file() and path.name != 'ready.txt':
        rel = path.relative_to(build).as_posix()
        if not public.fullmatch(rel) or 'swim' in rel or 'aquatic' in rel:
            raise ValueError(rel)
        files['campus/dist/' + rel] = path

# Each destination has one thumbnail captured from its live walk view.
expected = {'thumb-' + s['id'] + '.webp' for s in all_stations()}
actual = [Path(key).name for key in files if Path(key).name.startswith('thumb-')]
if len(actual) != len(expected) or set(actual) != expected:
    raise ValueError('Incomplete station thumbnails')
for study in json.loads((campus / 'assets/studies.json').read_text()):
    for part in study['details']:
        expected_file = '/' + part['file'] + '.glb'
        if sum(key.endswith(expected_file) for key in files) != 1:
            raise ValueError('Missing detail ' + expected_file)
    for suffix in ['.glb', '.webp']:
        name_in_build = '/study-' + study['id'] + suffix
        if sum(key.endswith(name_in_build) for key in files) != 1:
            raise ValueError('Missing local model asset ' + name_in_build)

# Keep the last complete package if writing or verification fails.
temp = work / (name + '.part')
with ZipFile(temp, 'w') as archive:
    for rel, path in files.items():
        info = ZipInfo.from_file(path, name + '/' + rel)
        info.create_system = 3
        info.external_attr = (0o100755 if path.suffix == '.command' else 0o100644) << 16
        method = ZIP_STORED if path.suffix in {'.br', '.gz', '.webp'} else ZIP_DEFLATED
        archive.writestr(info, path.read_bytes(), compress_type=method, compresslevel=9)

with ZipFile(temp) as archive:
    for rel, path in files.items():
        if archive.read(name + '/' + rel) != path.read_bytes():
            raise ValueError(rel)

dest = temp.with_suffix('.zip')
temp.replace(dest)
digest = hashlib.sha256()
with dest.open('rb') as source:
    for block in iter(lambda: source.read(1024 * 1024), b''):
        digest.update(block)
print(dest, len(files), 'files, SHA256', digest.hexdigest())
