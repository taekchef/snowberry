"""Package the optional X11 companion after rendering both outfits."""
from argparse import ArgumentParser
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tarfile
from tempfile import TemporaryDirectory

from PIL import Image
if __package__:
    from .motion import CURSORS, FPS, OUTFITS, REACTIONS, NAMED, TOOLS
else:
    from motion import CURSORS, FPS, OUTFITS, REACTIONS, NAMED, TOOLS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/'src'))
from compose import companion, shrink

BUNDLE = 'Snowberry-Companion-Linux'
POINTERS = 'Snowberry-Pointers-Linux.tar.gz'
EDGE = 192
COLS = 8


def catalog():
    entries = {}
    for path, folder in (('reactions', 'reactions'), ('states', 'finished')):
        data = json.loads((ROOT/'art'/(path+'.json')).read_text(encoding='utf-8'))
        for clip in data:
            entries[clip['id']] = dict(frames=clip['frames'], action=clip['action'],
                                       folder=folder, group=clip.get('group', '跟随'))
    if set(entries) != set(CURSORS + TOOLS + REACTIONS):
        raise ValueError('Expected 32 cursor states and 16 reactions')
    return entries


def names():
    """Keep exactly the same aliases as the distributed Xcursor themes."""
    from linux import ALIASES
    return {name: role for role in NAMED for name in (role, *ALIASES.get(role, '').split())}


def sheet(path, count, *, compact=False):
    rows = (count+COLS-1)//COLS
    atlas = Image.new('RGBA', (EDGE*COLS, EDGE*rows))
    for i in range(count):
        file = path/f'{i:03d}.png'
        with Image.open(file) as image:
            if image.mode != 'RGBA' or image.width != image.height:
                raise ValueError(f'Invalid transparent frame in {file}')
            raw = image.getchannel('A').getbbox()
            if not raw or min(raw[:2]) == 0 or max(raw[2:]) == image.width:
                raise ValueError(f'Clipped source frame in {file}')
            # Use a fixed center and the same two-color outline as the native cursors.
            sprite = companion(image, edge=2*EDGE, ratio=.936, cx=.5, cy=.5)
            tile = shrink(sprite, EDGE)
            bounds = tile.getchannel('A').getbbox()
            if not bounds or min(bounds[:2]) == 0 or max(bounds[2:]) == EDGE:
                raise ValueError(f'Clipped sprite in {file}')
            atlas.paste(tile, (i%COLS*EDGE, i//COLS*EDGE))
    if compact:
        # Retain 2× resolution and exact alpha. Quantize each color by at most
        # one 8-bit level on the 27 extra clips to keep the download compact.
        levels = [3*((v+1)//3) for v in range(256)]
        atlas = atlas.point(levels*3+list(range(256)))
    buf = io.BytesIO()
    atlas.save(buf, format='PNG', compress_level=8 if compact else 6)
    return buf.getvalue()


def write_package(raw, build, pointers=None):
    entries = catalog()
    index = dict(fps=FPS, edge=EDGE, columns=COLS, clips=entries, names=names())
    with gzip.GzipFile(fileobj=raw, mode='wb', filename='', mtime=0, compresslevel=1) as compressed, \
            tarfile.open(fileobj=compressed, mode='w|', format=tarfile.USTAR_FORMAT) as tar:
        checksums = []

        def add(path, data, mode=0o644):
            item = tarfile.TarInfo(f'{BUNDLE}/{path}')
            item.mode, item.size = mode, len(data)
            tar.addfile(item, io.BytesIO(data))
            checksums.append(f'{hashlib.sha256(data).hexdigest()}  {path}\n')

        for file in ('snowberry.py', 'motion.py', 'shape.py', 'cursor_names.py', 'README.md'):
            add(file, (HERE/file).read_bytes())
        add('Snowberry.sh', (HERE/'Snowberry.sh').read_bytes().replace(b'\r\n', b'\n'), 0o755)
        add('LICENSE', (ROOT/'LICENSE').read_bytes())
        add('NOTICE.txt', (ROOT/'art'/'NOTICE.txt').read_bytes())
        add('frames.json', (json.dumps(index, ensure_ascii=False, indent=2)+'\n').encode())
        if pointers is not None:
            with tarfile.open(pointers, 'r:gz') as archive:
                needed = {'Snowberry-Pointers-Linux/install.py',
                          'Snowberry-Pointers-Linux/Snowberry-Strawberry/index.theme'}
                if not needed.issubset(archive.getnames()):
                    raise ValueError('Expected the separate Snowberry-Strawberry pointer package')
            add(POINTERS, pointers.read_bytes())
        for outfit in OUTFITS:
            for name, clip in entries.items():
                print(f'  {outfit}/{name}', flush=True)
                frames = build/outfit/clip['folder']/name
                add(f'assets/{outfit}/{name}.png', sheet(frames, clip['frames'], compact=name in TOOLS))
        add('SHA256SUMS', ''.join(checksums).encode('ascii'))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, default=ROOT/'build')
    parser.add_argument('--dist', type=Path, default=ROOT/'dist')
    parser.add_argument('--pointers', type=Path, help='Include the optional Snowberry-Pointers-Linux.tar.gz')
    args = parser.parse_args()
    dest = args.dist/(BUNDLE+'.tar.gz')
    dest.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=dest.parent) as stage:
        temp = Path(stage)/dest.name
        with temp.open('wb') as raw:
            write_package(raw, args.build, args.pointers)
        if temp.stat().st_size >= 95*1024**2:
            raise ValueError('Linux companion must be smaller than 95 MiB')
        os.replace(temp, dest)
    print(dest, dest.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
