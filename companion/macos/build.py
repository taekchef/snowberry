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
sys.path.insert(0, str(ROOT/'src'))
from compose import companion, shrink

NAME = 'Snowberry-Companion-macOS'
FILES = ('Motion.swift', 'Snowberry.swift', 'Info.plist', 'README.md')
POINTERS = 'Snowberry-Pointers-macOS.zip'
EDGE, COLS, FPS, MENU_EDGE = 192, 8, 20, 48
OUTFITS = ('berry', 'daisy')
AUTOMATIC = frozenset(('arrow grab grabbing person context walk run brake joy shy nap curious dance '
                       'inspect sing rise dive climb glide tug land').split())
# One key pose per action, picked after props and expressions are visible.
# The menu opens a single small image, never all 48 animation sheets.
POSTERS = {
    'walk': 6, 'run': 4, 'brake': 4, 'joy': 9, 'shy': 13, 'nap': 20,
    'curious': 12, 'dance': 18, 'inspect': 24, 'sing': 41, 'rise': 4, 'dive': 7,
    'climb': 4, 'glide': 5, 'tug': 6, 'land': 4, 'arrow': 11, 'link': 16,
    'text': 19, 'precision': 19, 'move': 4, 'wait': 22, 'unavailable': 15, 'help': 22,
    'ew': 0, 'ns': 17, 'nwse': 0, 'nesw': 0, 'grab': 2, 'grabbing': 17,
    'zoom-in': 19, 'zoom-out': 11, 'progress': 10, 'pen': 8, 'alternate': 19,
    'location': 23, 'person': 22, 'copy': 20, 'alias': 17, 'context': 11,
    'vertical-text': 14, 'cell': 14, 'col': 4, 'row': 2, 'scroll': 13,
    'no-drop': 18, 'picker': 8, 'erase': 12,
}
MAX_BYTES = 95 * 1024**2


def catalog():
    entries = {}
    for registry, folder in (('reactions', 'reactions'), ('states', 'finished')):
        for clip in json.loads((ROOT/'art'/(registry+'.json')).read_text(encoding='utf-8')):
            name = clip['id']
            if name in entries or not 0 <= POSTERS[name] < clip['frames']:
                raise ValueError(f'Invalid menu pose for {name}')
            entries[name] = dict(frames=clip['frames'], action=clip['action'], folder=folder,
                                 group=clip.get('group', '跟随'), rgbStep=1 if name in AUTOMATIC else 3,
                                 icon=len(entries), poster=POSTERS[name])
    if len(entries) != 48 or not AUTOMATIC.issubset(entries):
        raise ValueError('Expected 32 cursor gestures plus 16 movement reactions')
    return entries


def sheet(folder, clip):
    count = clip['frames']
    rows = (count+COLS-1)//COLS
    atlas = Image.new('RGBA', (EDGE*COLS, EDGE*rows))
    for i in range(count):
        file = folder/f'{i:03d}.png'
        with Image.open(file) as image:
            if image.mode != 'RGBA' or image.width != image.height:
                raise ValueError(f'Invalid source image in {file}')
            bounds = image.getchannel('A').getbbox()
            if not bounds or min(bounds[:2]) == 0 or max(bounds[2:]) == image.width:
                raise ValueError(f'Clipped source frame in {file}')
            sprite = companion(image, edge=2*EDGE, ratio=.936, cx=.5, cy=.5)
            tile = shrink(sprite, EDGE)
            bounds = tile.getchannel('A').getbbox()
            if not bounds or min(bounds[:2]) == 0 or max(bounds[2:]) == EDGE:
                raise ValueError(f'Clipped sprite in {file}')
            atlas.paste(tile, (i%COLS*EDGE, i//COLS*EDGE))
    if clip['rgbStep'] == 3:
        # Keep the full Retina grid, original timing and every alpha value.
        # On menu-only clips each RGB sample changes by at most 1 in 255.
        rgb = [3*((i+1)//3) for i in range(256)]
        atlas = atlas.point(rgb*3 + list(range(256)))
    data = BytesIO()
    atlas.save(data, format='PNG', compress_level=7)
    return data.getvalue()


def menu(folder, clips):
    side = MENU_EDGE
    atlas = Image.new('RGBA', (side*COLS, side*((len(clips)+COLS-1)//COLS)))
    for name, clip in clips.items():
        file = folder/clip['folder']/name/f"{clip['poster']:03d}.png"
        slot = clip['icon']
        with Image.open(file) as image:
            sprite = companion(image, edge=4*side, ratio=.84, cx=.5, cy=.495, tiny=True)
            tile = shrink(sprite, side, tiny=True)
        bounds = tile.getchannel('A').getbbox()
        if not bounds or min(bounds[:2]) == 0 or max(bounds[2:]) == side:
            raise ValueError(f'Clipped menu image in {file}')
        atlas.paste(tile, (slot%COLS*side, slot//COLS*side))
    data = BytesIO()
    atlas.save(data, format='PNG', compress_level=7)
    return data.getvalue()


def icon(path):
    with Image.open(path) as image:
        art = companion(image, edge=1024, cx=.5, cy=.5, ratio=.9)
    data = BytesIO()
    art.save(data, format='ICNS')
    return data.getvalue()


def package(build, dist, pointers=None):
    """Stage a reproducible ZIP and replace the output on success only."""
    clips = catalog()
    index = dict(fps=FPS, edge=EDGE, menuEdge=MENU_EDGE, columns=COLS, clips=clips)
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
                add(f'Resources/assets/{outfit}/menu.png', menu(build/outfit, clips))
                for name, clip in clips.items():
                    print(f'  {outfit}/{name}', flush=True)
                    frames = build/outfit/clip['folder']/name
                    add(f'Resources/assets/{outfit}/{name}.png', sheet(frames, clip))
            add('SHA256SUMS', ''.join(checksums).encode())
        if path.stat().st_size >= MAX_BYTES:
            raise ValueError(f'Companion archive exceeds the 95 MiB budget ({path.stat().st_size} bytes)')
        path.replace(target)
    print(target, target.stat().st_size, 'bytes')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--build', type=Path, default=ROOT/'build')
    cli.add_argument('--dist', type=Path, default=ROOT/'dist')
    cli.add_argument('--pointers', type=Path, help='Bundle a separate, optional strawberry pointer ZIP')
    opts = cli.parse_args()
    package(opts.build, opts.dist, opts.pointers)
