"""Exercise the actual unpacked ZIP under an unrelated, non-ASCII file URL."""
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile

tests = Path(__file__).resolve().parent
root = tests.parents[1]
folder = '滨江校区·离线查看器'
with tempfile.TemporaryDirectory(prefix='校园 portable # ') as temp:
    with ZipFile(root / (folder + '.zip')) as pack:
        items = pack.infolist()
        assert len(items) == 110
        assert all(
            f.filename.startswith(folder + '/') and '..' not in Path(f.filename).parts
            for f in items
        )
        pack.extractall(temp)
    viewer = Path(temp) / folder / '打开校园.html'
    assert viewer.is_file()
    print('Unpacked to a separate directory. Running offline checks.', flush=True)
    subprocess.run(
        ['node', str(tests / 'suite.mjs'), 'chromium-check', 'webkit-check', 'chromium-fallback'],
        env=dict(os.environ, PAGE=str(viewer)),
        cwd=temp, check=True,
    )
