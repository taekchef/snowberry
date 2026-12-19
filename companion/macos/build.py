"""Package a source-built, optional macOS companion. No network or Xcode needed here."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# Linux and macOS use the same atlas builder and frame registry.
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/'companion/linux'))
from companion.linux.build import EDGE, COLS, FPS, OUTFITS, catalog, sheet
from compose import companion

NAME = 'Snowberry-Companion-macOS'
FILES = ('Motion.swift', 'Snowberry.swift', 'Info.plist', 'README.md')
POINTERS = 'Snowberry-Pointers-macOS.zip'


def icon(path):
    with Image.open(path) as image:
        art = companion(image, edge=1024, cx=.5, cy=.5, ratio=.9)
    data = BytesIO()
    art.save(data, format='ICNS')
    return data.getvalue()


def package(build, dist, pointers=None):
    """Stage a reproducible ZIP and replace the output on success only."""
    clips = catalog()
    index = dict(fps=FPS, edge=EDGE, columns=COLS, clips=clips)
    checksums = []

    def add(path, payload, executable=False):
        entry = ZipInfo(NAME+'/'+path, (2026, 1, 1, 0, 0, 0))
        entry.create_system = 3
        entry.external_attr = (0o100755 if executable else 0o100644) << 16
        archive.writestr(entry, payload, compress_type=ZIP_DEFLATED, compresslevel=6)
        checksums.append(f'{sha256(payload).hexdigest()}  {path}\n')

    dist.mkdir(parents=True, exist_ok=True)
    target = dist/(NAME+'.zip')
    with TemporaryDirectory(dir=dist) as scratch:
        path = Path(scratch)/target.name
        with ZipFile(path, 'w') as archive:
            for name in FILES:
                add(name, (HERE/name).read_bytes())
            launcher = (HERE/'script/build_and_run.sh').read_bytes().replace(b'\r\n', b'\n')
            add('Snowberry.command', launcher, executable=True)
            add('LICENSE', (ROOT/'LICENSE').read_bytes())
            add('NOTICE.txt', (ROOT/'art/NOTICE.txt').read_bytes())
            add('Resources/frames.json', (json.dumps(index, ensure_ascii=False, indent=2)+'\n').encode())
            add('Resources/Snowberry.icns', icon(build/'berry/finished/arrow/000.png'))
            if pointers is not None:
                with ZipFile(pointers) as bundle:
                    capes = [p for p in bundle.namelist() if p.endswith('.cape')]
                    if len(capes) != 8 or not all('/Strawberry-' in p for p in capes) or bundle.testzip():
                        raise ValueError('Expected the separate Strawberry Mousecape pointer pack')
                add(POINTERS, pointers.read_bytes())
            for outfit in OUTFITS:
                for name, clip in clips.items():
                    print(f'  {outfit}/{name}', flush=True)
                    frames = build/outfit/clip['folder']/name
                    add(f'Resources/assets/{outfit}/{name}.png', sheet(frames, clip['frames']))
            add('SHA256SUMS', ''.join(checksums).encode())
        path.replace(target)
    print(target, target.stat().st_size, 'bytes')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--build', type=Path, default=ROOT/'build')
    cli.add_argument('--dist', type=Path, default=ROOT/'dist')
    cli.add_argument('--pointers', type=Path, help='Bundle a separate, optional strawberry pointer ZIP')
    opts = cli.parse_args()
    package(opts.build, opts.dist, opts.pointers)
