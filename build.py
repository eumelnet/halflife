"""Fetch only the pinned JS runtime, never the retail game data."""
from pathlib import Path
import hashlib
import io
import shutil
import tarfile
import urllib.request

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
REV = 'b500297e6b2917fa5dae85e247ff5b4752edf2af'
SHA256 = 'e4fe7b3d22ca3ee3dd9695bd887d6fbd8ba3857a79fb7c41cdf176d647d2616b'


def build():
    url = f'https://codeload.github.com/steren/hl-engine-js/tar.gz/{REV}'
    with urllib.request.urlopen(url, timeout=90) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError('Unerwartete Engine-Prüfsumme')
    (DIST / 'lib').mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as source:
        for name in ('browserfs.min.js', 'lib/hl-engine.js', 'lib/xash.js', 'lib/xash.html.mem',
                     'lib/client.js', 'lib/server.js', 'lib/menu.js'):
            (DIST / name).write_bytes(source.extractfile(f'hl-engine-js-{REV}/{name}').read())
    for name in ('index.html', 'game.js'):
        shutil.copy(ROOT / name, DIST)


if __name__ == '__main__':
    build()
