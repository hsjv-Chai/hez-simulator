"""Fixed destinations for the leaf-card fork. No writer targets the production model."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.test/leaf-cards'
INPUT = WORK / 'input'
OUT = ROOT / '滨江校区·叶簇优化版'
BLEND = '杭州二中·滨江校区.blend'
CAMPUS = '滨江校区.glb'
DISTRICT = 'reference/街区环境.glb'
KIT = '五种乔木.glb'
ATLAS = OUT / '枝叶图集.png'
OPT_BLEND = OUT / '滨江校区·叶簇优化版.blend'


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + '\n', encoding='utf8')


def require_copy(filepath):
    local = INPUT / BLEND
    if not filepath or Path(filepath).resolve() != local or local.samefile(ROOT / 'Campus-3D' / BLEND):
        raise RuntimeError('Blender 只允许加载工作目录中的独立副本。')
    if OUT.resolve() != OUT or OUT.samefile(ROOT / 'Campus-3D'):
        raise RuntimeError('输出路径须与原模型隔离。')


def digest(path):
    from hashlib import file_digest
    with path.open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def originals():
    files = {}
    ignored = {'.test', '__pycache__', 'node_modules'}
    for folder in ('Campus-3D', 'campus-viewer', '滨江校区·离线查看器',
                   '杭州二中滨江校区-建模工程.zip', '滨江校区·离线查看器.zip'):
        source = ROOT / folder
        for f in [source] if source.is_file() else source.rglob('*'):
            # An isolated rebuild may itself be below a .test directory. Only
            # ignore caches *inside* the project being inventoried.
            relative = f.relative_to(ROOT)
            if f.is_file() and f.name != '.DS_Store' and ignored.isdisjoint(relative.parts):
                files[relative.as_posix()] = digest(f)
    return files
