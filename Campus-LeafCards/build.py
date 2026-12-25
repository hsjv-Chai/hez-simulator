"""Build and check the independent campus fork without opening the originals for writing."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from hashlib import file_digest
import argparse
import json
import os
import shutil
import subprocess
import sys

from paths import (ROOT, WORK, OUT, INPUT, BLEND, CAMPUS, DISTRICT, KIT, OPT_BLEND, originals,
                   digest, write_json)
from portable import extract_trees

HERE = Path(__file__).resolve().parent
SOURCE = ROOT/'Campus-3D'
ARCHIVE = ROOT/(OUT.name+'.zip')
BASELINE = WORK/'original.json'
ISOLATED = WORK/'isolated/check.blend'
PREVIEWS = {'gym':('君复体育馆',2080,40), 'entry':('南门',2080,36),
            'hero':('校区鸟瞰',2400,32), 'lake':('碎心湖',2080,32)}


def run(*args, **kwargs):
    print('+', ' '.join(map(str,args)), flush=True)
    subprocess.run(args, check=True, **kwargs)


def blender(script, scene=None, extra=()):
    binary = os.getenv('BLENDER') or shutil.which('blender') or '/Applications/Blender.app/Contents/MacOS/Blender'
    home = WORK/'home'
    (home/'.thumbnails/large').mkdir(parents=True, exist_ok=True)
    args = [binary, '-b', '--factory-startup', '--disable-autoexec', '-noaudio']
    if scene:
        args.append(scene)
    args.extend(['--python-exit-code','1','--python',HERE/script])
    if extra:
        args.extend(['--', *extra])
    run(*args, cwd=WORK, env={**os.environ,'HOME':str(home)})


def protected_inputs():
    # This file layout and the selected parent branches belong to the v1.0.0 model.
    released = {name:h for h,name in (row.split('  ',1) for row in
                (SOURCE/'SHA256SUMS.txt').read_text().splitlines())}
    for name in (BLEND,CAMPUS,DISTRICT):
        if digest(SOURCE/name) != released[name]:
            raise ValueError('原始发布文件与清单不符，未执行构建。'+name)
    expected = originals()
    if not all('Campus-3D/'+name in expected for name in (BLEND,CAMPUS,DISTRICT)):
        raise ValueError('原始文件校验记录缺少模型，未执行构建。')
    if BASELINE.exists():
        if expected != json.loads(BASELINE.read_text()):
            raise ValueError('原版目录与已保存的校验记录不同，未执行写入。')
    else:
        write_json(BASELINE, expected)
    for name in (BLEND, CAMPUS, DISTRICT):
        copy = INPUT/name
        copy.parent.mkdir(parents=True,exist_ok=True)
        if not copy.exists():
            shutil.copyfile(SOURCE/name, copy)
            copy.chmod(0o444)
        if copy.samefile(SOURCE/name) or digest(copy) != released[name]:
            raise ValueError('请检查工作区中的独立副本。'+name)


def build(rebuild):
    if OUT.exists() and any(OUT.iterdir()) and not rebuild:
        raise FileExistsError('叶簇副本已存在。如需重新生成，请先保存对副本的编辑，再加 --rebuild。')
    if not (HERE/'node_modules/three').is_dir():
        raise FileNotFoundError('请先执行 npm ci --prefix Campus-LeafCards。')
    protected_inputs()
    for folder in (OUT/'验证',OUT/'预览',OUT/'reference',WORK/'qa',ISOLATED.parent):
        folder.mkdir(parents=True,exist_ok=True)
    blender('bake.py',INPUT/BLEND)
    blender('optimize.py',INPUT/BLEND)
    extract_trees()
    run('node', HERE/'build.mjs', cwd=ROOT)
    for name, key in ((CAMPUS,'glTF'),(DISTRICT,'glTF-district'),(KIT,'glTF-templates')):
        run('node',SOURCE/'source/validate-glb.mjs', HERE, name, '验证/'+key+'.json', cwd=OUT)
    shutil.copyfile(OPT_BLEND, ISOLATED)
    blender('tests/native_compare.py')
    blender('tests/readback.py')
    cameras = [f'{key},{w},{s}' for key,(_,w,s) in PREVIEWS.items()]
    blender('tests/blender.py',ISOLATED,cameras)
    for key,(title,_,_) in PREVIEWS.items():
        shutil.copyfile(WORK/'qa'/('cycles-'+key+'.png'), OUT/'预览'/(title+'.png'))
    run(sys.executable, HERE/'tests/verify.py')
    print('模型与预览图通过校验。浏览器测试由 node Campus-LeafCards/tests/suite.mjs 运行。')


def release_files():
    for p in sorted(OUT.rglob('*')):
        if p.is_file() and p.name not in {'.DS_Store','SHA256SUMS.txt'}:
            yield p


def manifest():
    return ''.join(f'{digest(p)}  {p.relative_to(OUT).as_posix()}\n' for p in release_files())


def check_zip(path):
    # Compare decompressed bytes directly, covering the CRCs and file list too.
    files = [*release_files(), OUT/'SHA256SUMS.txt']
    with ZipFile(path,'r') as package:
        assert sorted(package.namelist()) == sorted(p.relative_to(ROOT).as_posix() for p in files)
        for p in files:
            with package.open(p.relative_to(ROOT).as_posix()) as stream:
                assert file_digest(stream,'sha256').hexdigest() == digest(p),p
        print('压缩包逐文件回读通过',len(files),'个文件')


def source_archive(path):
    # The build scripts are small and depend on the existing release inputs.
    patterns = ('*.py','*.mjs','package*.json','README.md','使用说明.md','web/*.js','web/*.css','web/*.html',
                'tests/*.py','tests/*.mjs')
    with ZipFile(path,'w',compression=ZIP_DEFLATED,compresslevel=9) as f:
        for pattern in patterns:
            for p in sorted(HERE.glob(pattern)):
                f.write(p, p.relative_to(ROOT).as_posix())
    with ZipFile(path,'r') as f:
        assert f.testzip() is None and 'Campus-LeafCards/build.py' in f.namelist()


def package(rebuild):
    if ARCHIVE.exists() and not rebuild:
        raise FileExistsError('压缩包已存在。可用 --verify 直接核验。')
    if digest(ISOLATED)!=digest(OPT_BLEND):
        raise ValueError('工程与完成渲染验证的文件不同。')
    for key,(title,_,_) in PREVIEWS.items():
        assert digest(WORK/'qa'/('cycles-'+key+'.png'))==digest(OUT/'预览'/(title+'.png'))
    report = json.loads((OUT/'验证/浏览器总检.json').read_text())
    for name,h in report['sha256'].items():
        assert digest(OUT/name) == h,name
    run(sys.executable,HERE/'tests/verify.py')
    shutil.copyfile(HERE/'使用说明.md',OUT/'使用说明.md')
    with TemporaryDirectory(dir=WORK) as folder:
        temp = Path(folder)
        src = temp/'复建源码.zip'
        source_archive(src)
        src.replace(OUT/src.name)
        (OUT/'SHA256SUMS.txt').write_text(manifest(),encoding='utf-8')
        path = temp/ARCHIVE.name
        with ZipFile(path,'w',compression=ZIP_DEFLATED,compresslevel=6) as f:
            for p in [*release_files(), OUT/'SHA256SUMS.txt']:
                mode = ZIP_STORED if p.suffix.lower() in {'.png','.jpg','.jpeg','.blend','.zip'} else ZIP_DEFLATED
                f.write(p,p.relative_to(ROOT).as_posix(),compress_type=mode)
        check_zip(path)
        path.replace(ARCHIVE)
    print('已打包', ARCHIVE.name, ARCHIVE.stat().st_size, 'bytes')


def verify():
    assert manifest() == (OUT/'SHA256SUMS.txt').read_text(), '副本内容与校验清单不符。'
    if BASELINE.exists():
        assert originals() == json.loads(BASELINE.read_text()), '原版目录与初始记录不同。'
    if ARCHIVE.exists():
        check_zip(ARCHIVE)
    print('文件清单核验完毕。')


def main():
    if sys.flags.optimize:
        raise RuntimeError('请勿使用 -O 关闭数据检查。')
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group()
    group.add_argument('--package',action='store_true',help='核对浏览器报告，生成清单和独立压缩包')
    group.add_argument('--verify', action='store_true',help='只读核验已交付的副本和压缩包')
    ap.add_argument('--rebuild',action='store_true',help='允许替换现有的叶簇副本产物')
    args=ap.parse_args()
    for root in [OUT,WORK,ARCHIVE]:
        if root.resolve()!=root:
            raise ValueError('输出或缓存指向了其他目录。')
    for root in [OUT,WORK]:
        if root.exists():
            for p in root.rglob('*'):
                if p.is_symlink() or (p.is_file() and p.stat().st_nlink>1):
                    raise ValueError('隔离目录中包含链接。'+str(p))
    if args.verify:
        verify()
        return
    WORK.mkdir(parents=True,exist_ok=True)
    if args.package:
        package(args.rebuild)
    else:
        build(args.rebuild)


if __name__=='__main__':
    main()
