"""Verify an extracted Campus-Clock v1.1.0 release with Python 3.10+."""
from pathlib import Path
import hashlib
import json
ROOT=Path(__file__).resolve().parents[1]

def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()

def main():
    manifest=ROOT/'SHA256SUMS.txt'
    if not manifest.is_file():
        raise SystemExit('请先下载并解压 Releases 中的 Campus-Clock.zip。')
    files={}
    for line in manifest.read_text(encoding='utf8').splitlines():
        key,label=line.split('  ',1)
        p=(ROOT/label).resolve()
        if not p.is_relative_to(ROOT) or p in files or not p.is_file() or digest(p)!=key:
            raise SystemExit('文件缺失或已改动 '+label)
        files[p]=key
    def read(name):
        file=ROOT/'validation'/(name+'.json')
        if file not in files:raise ValueError(name)
        return json.loads(file.read_text(encoding='utf8'))
    model=read('model')
    offline=read('offline-test')
    views=read('seam-views')
    path=ROOT/'Binjiang-Campus.blend'
    if not files[path]==model['sha256']==offline['sha256']==views['native']:
        raise ValueError('模型与检查记录不对应')
    if not (model['bytes']==path.stat().st_size and model['content']['scenes']==22
            and model['cameraBackgrounds']==0 and not offline['externalImageFilesFound']
            and len(offline['renders'])==8 and len(views['scenes'])==19
            and len(views['projected'])==368 and views['largestProjectedGapPx']<.01):
        raise ValueError('检查记录不完整')
    print('核对完成，共 %d 个文件，22 个场景，368 个接缝观察机位。'%len(files))

if __name__=='__main__':main()
