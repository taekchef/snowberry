"""Verify the portable Linux release and optionally every original rendered frame."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from struct import unpack_from
import tarfile

from PIL import Image, ImageChops, ImageStat

from build import (ANIMATED, BUNDLE, COLS, EDGE, FILES, FPS, HERE, LABELS, MAX_BYTES, OUTFITS,
                   POINTERS, ROOT, SIZES, catalog, gallery, names, native_cursor, points,
                   read_theme, theme_id, theme_label, thumbnail)
from compose import companion, shrink


def compare(image, reference, label):
    # Compare displayed colors, not the RGB below transparent pixels.
    mask = ImageChops.lighter(reference.getchannel('A'), image.getchannel('A'))
    clear = reference.getchannel('A').point(lambda a: 0 if a else 255)
    assert not ImageChops.multiply(image.getchannel('A'), clear).getbbox(), label
    diff = ImageChops.difference(reference.convert('RGBa'), image.convert('RGBa'))
    mae = sum(ImageStat.Stat(diff, mask=mask).mean)/4
    assert mae <= 3.2, (label, mae)
    return mae


def check(archive, build=None, pointers=None, native=None):
    clips = catalog()
    assert len(clips) == 64 and archive.stat().st_size < MAX_BYTES
    assert sum(clip['group'] == '表情' for clip in clips.values()) == 16
    with tarfile.open(archive, 'r:gz') as tar:
        parts = {}
        for member in tar:
            assert member.name.startswith(BUNDLE+'/') and member.isfile(), member.name
            name = member.name[len(BUNDLE)+1:]
            assert name not in parts and member.mtime == 0
            assert member.mode == (0o755 if name == 'Snowberry.sh' else 0o644)
            parts[name] = tar.extractfile(member).read()
    expected = ''.join(f'{sha256(data).hexdigest()}  {name}\n'
                       for name, data in parts.items() if name != 'SHA256SUMS')
    assert parts.pop('SHA256SUMS') == expected.encode('ascii')
    for script in FILES:
        assert parts.pop(script) == (HERE/script).read_bytes(), script
    assert parts.pop('Snowberry.sh') == (HERE/'Snowberry.sh').read_bytes().replace(b'\r\n', b'\n')
    assert parts.pop('LICENSE') == (ROOT/'LICENSE').read_bytes()
    assert parts.pop('NOTICE.txt') == (ROOT/'art'/'NOTICE.txt').read_bytes()
    guide = parts.pop('Snowberry-Guide.png')
    assert guide == (ROOT/'docs/guide-Linux.png').read_bytes()
    with Image.open(BytesIO(guide)) as image:
        assert image.format == 'PNG' and min(image.size) >= 400
        image.verify()
    index = json.loads(parts.pop('frames.json'))
    loops = tuple(index.pop('nativeLoops'))
    assert loops == ANIMATED[:len(loops)]
    assert index == dict(fps=FPS, edge=EDGE, columns=COLS, outfits=LABELS, clips=clips, names=names())
    assert tuple(index['outfits']) == OUTFITS and len(OUTFITS) == 5
    nested = parts.pop(POINTERS)
    if pointers is not None:
        assert nested == pointers.read_bytes()
    with tarfile.open(fileobj=BytesIO(nested), mode='r:gz') as tar:
        prefix = 'Snowberry-Pointers-Linux/Snowberry-Strawberry/'
        assert prefix+'index.theme' in tar.getnames()
        for alias, role in names().items():
            info = tar.getmember(prefix+'cursors/'+alias)
            if alias == role:
                assert info.isfile() and tar.extractfile(info).read(4) == b'Xcur'
            else:
                assert info.issym() and info.linkname == role
    checked = 0
    worst = worst_menu = 0.
    for outfit in OUTFITS:
        theme = parts.pop(f'assets/{outfit}/{theme_id(outfit)}.tar.xz')
        header, images, _ = read_theme(BytesIO(theme), names(), outfit)
        assert ('Name='+theme_label(outfit)).encode('utf-8') in header.splitlines()
        assert ('Name[zh_CN]='+theme_label(outfit, LABELS[outfit])).encode('utf-8') in header.splitlines()
        for key, data in images.items():
            count = clips[key]['frames'] if key in loops else 1
            assert unpack_from('<I', data, 12)[0] == len(SIZES)*count
            for i, size in enumerate(SIZES):
                for j in range(count):
                    kind, side, offset = unpack_from('<3I', data, 16+12*(i*count+j))
                    assert kind == 0xfffd0002 and side == size
                    assert unpack_from('<5I', data, offset+16) == (
                        size, size, *points(key)[size], 50 if key in loops else 0)
            if native or build:
                assert data == native_cursor((native or build)/outfit/'windows', key, loops)
        with Image.open(BytesIO(parts.pop(f'assets/{outfit}/menu.png'))) as image:
            assert image.format == 'PNG' and image.size == gallery.SIZE
            menu = image.convert('RGBA')
        for name, clip in clips.items():
            label = f'assets/{outfit}/{name}.png'
            with Image.open(BytesIO(parts.pop(label))) as encoded:
                n = clip['frames']
                rows = (n+COLS-1)//COLS
                assert encoded.format == 'PNG' and encoded.size == (EDGE*COLS, EDGE*rows), label
                assert encoded.mode == 'RGBA' or (encoded.mode == 'P' and 'transparency' in encoded.info)
                atlas = encoded.convert('RGBA')
                if name in gallery.TILES:
                    x, y, side, _ = gallery.TILES[name]
                    icon = menu.crop((x, y, x+side, y+side))
                    worst_menu = max(worst_menu, compare(icon, thumbnail(atlas, name), label))
                versions = set()
                for i in range(COLS*rows):
                    x, y = i%COLS*EDGE, i//COLS*EDGE
                    tile = atlas.crop((x, y, x+EDGE, y+EDGE))
                    bounds = tile.getchannel('A').getbbox()
                    if i >= n:
                        assert not bounds, (label, i)
                        continue
                    assert bounds and min(bounds[:2]) > 0 and max(bounds[2:]) < EDGE, (label, i)
                    versions.add(sha256(tile.tobytes()).digest())
                    if build is not None:
                        path = build/outfit/clip['folder']/name/f'{i:03d}.png'
                        with Image.open(path) as source:
                            frame = companion(source, edge=2*EDGE, ratio=.936, cx=.5, cy=.5)
                            expected = shrink(frame, EDGE)
                            worst = max(worst, compare(tile, expected, path))
                    checked += 1
                assert len(versions) > 1, f'Frozen animation {label}'
    assert not parts, sorted(parts)
    print(f'OK • {checked} frames, {len(clips)} clips, {len(OUTFITS)} outfits, all checksums'
          + f', Xcursor loops {loops}, worst thumbnail RGBa MAE {worst_menu:.3f}'
          + (f', worst visible RGBa MAE {worst:.3f}' if build is not None else ''))


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('archive', type=Path)
    cli.add_argument('--build', type=Path, help='verify the pixels against the rendered frame cache')
    cli.add_argument('--native', type=Path, help='verify native cursor sets (default --build)')
    cli.add_argument('--pointers', type=Path, help='check the bundled strawberry theme byte for byte')
    args = cli.parse_args()
    if not __debug__:
        cli.error('Tests require Python assertions')
    check(args.archive, args.build, args.pointers, args.native)
