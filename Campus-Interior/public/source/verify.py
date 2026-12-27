"""Verify a v1.2.0 download with Python 3. No network access needed."""
from pathlib import Path
import hashlib, json, sys

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as stream:
        for chunk in iter(lambda:stream.read(2**20),b''):h.update(chunk)
    return h.hexdigest()

def verify(root):
    manifest=root/'SHA256SUMS.txt'
    if not manifest.is_file():
        raise ValueError('请在解压后的模型包中运行此脚本。')
    names=set()
    for row in manifest.read_text(encoding='utf-8').splitlines():
        expected,name=row.split('  ',1)
        file=(root/name).resolve()
        if name in names or root not in file.parents or not file.is_file() or sha(file)!=expected:
            raise ValueError('文件缺失或不一致 '+name)
        names.add(name)
    models=[root/n for n in names if n.endswith('.blend')]
    if {p.name for p in models}not in ({'Binjiang-Campus.blend','Interior-Rooms.blend'},{'Campus-Ten-Views.blend'}):
        raise ValueError('未识别的模型清单')
    for f in models:
        report=json.loads((root/'validation'/(f.stem+'.json')).read_text(encoding='utf-8'))
        if report['sha256']!=sha(f) or report['background_slots'] or report['linked_libraries']:
            raise ValueError('模型清单与文件不符 '+f.name)
    print('Verified',len(names),'files,',len(models),'Blender projects')

if __name__=='__main__':
    try:verify(Path(__file__).resolve().parents[1])
    except (OSError,ValueError,KeyError) as error:sys.exit(str(error))
