"""Package Snowberry with a live X11 pointer, Xcursor theme and five outfits."""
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
    from . import gallery
    from .motion import CURSORS, EMOTES, FPS, REACTIONS, POINTER_ROLES, TOOLS
    from .pointer_pack import POINTERS, read_theme, theme_id, theme_label
else:
    import gallery
    from motion import CURSORS, EMOTES, FPS, REACTIONS, POINTER_ROLES, TOOLS
    from pointer_pack import POINTERS, read_theme, theme_id, theme_label

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/'src'))
from compose import companion, shrink
from theme import LABELS, OUTFITS, SIZES, STATES, points

BUNDLE = 'Snowberry-Companion-Linux'
FILES = ('snowberry.py', 'motion.py', 'gestures.py', 'gallery.py', 'shape.py', 'cursor_names.py', 'live_pointer.py',
         'pointer_pack.py', 'preferences.py', 'README.md')
EDGE = 192
COLS = 8
MAX_BYTES = 99*1024**2
ANIMATED = ('arrow', 'link', 'wait', 'text', 'progress', 'grab', 'grabbing', 'move')


def catalog():
    entries = {}
    for path, folder in (('reactions', 'reactions'), ('states', 'finished')):
        data = json.loads((ROOT/'art'/(path+'.json')).read_text(encoding='utf-8'))
        for clip in data:
            group = '表情' if clip['id'] in EMOTES else clip.get('group', '跟随')
            entries[clip['id']] = dict(frames=clip['frames'], action=clip['action'],
                                       folder=folder, group=group)
    if set(entries) != set(CURSORS + TOOLS + REACTIONS):
        raise ValueError('Expected 32 cursor states, 16 reactions and 16 expressions')
    if tuple(gallery.FACES) != EMOTES or any(
            not 0 <= frame < entries[name]['frames'] for name, frame in gallery.FACES.items()):
        raise ValueError('Missing gallery frame')
    return entries


def names():
    """Keep exactly the same aliases as the distributed Xcursor themes."""
    from linux import ALIASES
    return {name: role for role in POINTER_ROLES for name in (role, *ALIASES.get(role, '').split())}


def native_cursor(folder, key, loops):
    """Keep the published timing, optical sizes and native click coordinates."""
    from ani import load
    from linux import xcursor
    animated = key in loops
    source = folder/'animated'/(key+'.ani') if animated else folder/'static'/(key+'.cur')
    canvas = load(source)
    frames = next(s['frames'] for s in STATES if s['id'] == key) if animated else 1
    delay = 1000//FPS if animated else 0
    anchors = points(key)
    if set(canvas) != set(SIZES) or any(
            len(pixels) != frames or position != anchors[size] or ms != delay
            for size, (pixels, position, ms) in canvas.items()):
        raise ValueError(f'Invalid native cursor {source}')
    return xcursor(canvas)


def native_theme(folder, outfit, loops):
    """A self-contained Xcursor theme for Wayland and standalone use."""
    prefix = theme_id(outfit)
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode='w:xz', preset=5, format=tarfile.USTAR_FORMAT) as archive:
        def file(name, data):
            info = tarfile.TarInfo(prefix+'/'+name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))

        file('index.theme', (
            f'[Icon Theme]\nName={theme_label(outfit)}\n'
            f'Name[zh_CN]={theme_label(outfit, LABELS[outfit])}\nInherits=Adwaita\n'
        ).encode('utf-8'))
        for name, key in names().items():
            if name == key:
                file('cursors/'+name, native_cursor(folder, key, loops))
            else:
                alias = tarfile.TarInfo(prefix+'/cursors/'+name)
                alias.type, alias.linkname, alias.mode = tarfile.SYMTYPE, key, 0o777
                archive.addfile(alias)
    return raw.getvalue()


def themes(root, budget):
    """Keep all 32 roles in all five outfits within a single download.

    Prefer complete loops in the most frequently used positions. The
    estimates only skip unpromising attempts. Measure sizes before accepting
    a tier. The independent X11 companion always has all 64 full animations.
    """
    tiers = [(8, 20), (5, 13), (3, 9), (2, 7), (1, 4), (0, 0)]
    for count, minimum_mib in tiers:
        if budget < minimum_mib*1024**2:
            continue
        loops = ANIMATED[:count]
        packages = {}
        for outfit in OUTFITS:
            packages[outfit] = native_theme(root/outfit/'windows', outfit, loops)
            if sum(map(len, packages.values())) > budget:
                break
        else:
            print('Standalone Xcursor animations:', ', '.join(loops) or 'static only', flush=True)
            return loops, packages
    raise ValueError('No room for the five Xcursor themes. Check the atlas size.')


def sheet(path, count):
    from wardrobe import png_bytes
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
    return png_bytes(atlas)


def thumbnail(atlas, name):
    """Use exactly the same final poses and outlines as desktop playback."""
    _, _, size, frame = gallery.TILES[name]
    row, col = divmod(frame, COLS)
    x, y = col*EDGE, row*EDGE
    image = atlas.crop((x, y, x+EDGE, y+EDGE)).convert('RGBA')
    return image.resize((size, size), Image.Resampling.LANCZOS)


def write_package(raw, build, pointers, native=None):
    from wardrobe import png_bytes
    entries = catalog()
    index = dict(fps=FPS, edge=EDGE, columns=COLS, outfits=LABELS, clips=entries, names=names())
    with gzip.GzipFile(fileobj=raw, mode='wb', filename='', mtime=0, compresslevel=1) as compressed, \
            tarfile.open(fileobj=compressed, mode='w|', format=tarfile.USTAR_FORMAT) as tar:
        checksums = []

        def add(path, data, mode=0o644):
            item = tarfile.TarInfo(f'{BUNDLE}/{path}')
            item.mode, item.size = mode, len(data)
            tar.addfile(item, io.BytesIO(data))
            checksums.append(f'{hashlib.sha256(data).hexdigest()}  {path}\n')

        for file in FILES:
            add(file, (HERE/file).read_bytes())
        add('Snowberry.sh', (HERE/'Snowberry.sh').read_bytes().replace(b'\r\n', b'\n'), 0o755)
        add('LICENSE', (ROOT/'LICENSE').read_bytes())
        add('NOTICE.txt', (ROOT/'art'/'NOTICE.txt').read_bytes())
        add('Snowberry-Guide.png', (ROOT/'docs/guide-Linux.png').read_bytes())
        read_theme(pointers, index['names'])
        add(POINTERS, pointers.read_bytes())
        for outfit in OUTFITS:
            menu = Image.new('RGBA', gallery.SIZE)
            for name, clip in entries.items():
                print(f'  {outfit}/{name}', flush=True)
                frames = build/outfit/clip['folder']/name
                data = sheet(frames, clip['frames'])
                add(f'assets/{outfit}/{name}.png', data)
                if name in gallery.TILES:
                    with Image.open(io.BytesIO(data)) as atlas:
                        menu.paste(thumbnail(atlas, name), gallery.TILES[name][:2])
            add(f'assets/{outfit}/menu.png', png_bytes(menu))
        # Leave space for tar headers, buffered output, manifest and hashes.
        compressed.flush()
        loops, packages = themes(native or build, MAX_BYTES-raw.tell()-96*1024)
        for outfit, payload in packages.items():
            add(f'assets/{outfit}/{theme_id(outfit)}.tar.xz', payload)
        index['nativeLoops'] = loops
        add('frames.json', (json.dumps(index, ensure_ascii=False, indent=2)+'\n').encode())
        add('SHA256SUMS', ''.join(checksums).encode('ascii'))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, default=ROOT/'build')
    parser.add_argument('--native', type=Path, help='Root of the native Windows cursor sets (default --build)')
    parser.add_argument('--dist', type=Path, default=ROOT/'dist')
    parser.add_argument('--pointers', type=Path, help='Path to '+POINTERS+' (default in --dist)')
    args = parser.parse_args()
    dest = args.dist/(BUNDLE+'.tar.gz')
    pointers = args.pointers or args.dist/POINTERS
    if not pointers.is_file():
        parser.error(f'Missing {pointers}. Run the pointers target before packaging.')
    dest.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=dest.parent) as stage:
        temp = Path(stage)/dest.name
        with temp.open('wb') as raw:
            write_package(raw, args.build, pointers, args.native)
        if temp.stat().st_size >= MAX_BYTES:
            raise ValueError('Linux bundle must be smaller than 99 MiB')
        os.replace(temp, dest)
    print(dest, dest.stat().st_size, 'bytes')


if __name__ == '__main__':
    main()
