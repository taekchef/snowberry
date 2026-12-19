"""Verify the portable Linux release and optionally every original rendered frame."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import tarfile

from PIL import Image, ImageChops

from build import BUNDLE, COLS, EDGE, FPS, HERE, OUTFITS, POINTERS, ROOT, TOOLS, catalog, names
from compose import companion, shrink


def check(archive, build=None, pointers=None):
    clips = catalog()
    assert len(clips) == 48 and archive.stat().st_size < 95 * 1024**2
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
    for script in ('snowberry.py', 'motion.py', 'shape.py', 'cursor_names.py', 'README.md'):
        assert parts.pop(script) == (HERE/script).read_bytes(), script
    assert parts.pop('Snowberry.sh') == (HERE/'Snowberry.sh').read_bytes().replace(b'\r\n', b'\n')
    assert parts.pop('LICENSE') == (ROOT/'LICENSE').read_bytes()
    assert parts.pop('NOTICE.txt') == (ROOT/'art'/'NOTICE.txt').read_bytes()
    assert json.loads(parts.pop('frames.json')) == dict(fps=FPS, edge=EDGE, columns=COLS,
                                                        clips=clips, names=names())
    if POINTERS in parts or pointers is not None:
        nested = parts.pop(POINTERS)
        if pointers is not None:
            assert nested == pointers.read_bytes()
        with tarfile.open(fileobj=BytesIO(nested), mode='r:gz') as tar:
            assert 'Snowberry-Pointers-Linux/Snowberry-Strawberry/index.theme' in tar.getnames()
    checked = 0
    for outfit in OUTFITS:
        for name, clip in clips.items():
            label = f'assets/{outfit}/{name}.png'
            with Image.open(BytesIO(parts.pop(label))) as atlas:
                n = clip['frames']
                rows = (n+COLS-1)//COLS
                assert atlas.size == (EDGE*COLS, EDGE*rows) and atlas.mode == 'RGBA', label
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
                            if name in TOOLS:
                                extrema = ImageChops.difference(expected, tile).getextrema()
                                assert extrema[3] == (0, 0) and max(v for _, v in extrema[:3]) <= 1, path
                            else:
                                assert expected.tobytes() == tile.tobytes(), path
                    checked += 1
                assert len(versions) > 1, f'Frozen animation {label}'
    assert not parts, sorted(parts)
    print(f'OK • {checked} frames, {len(clips)} clips, {len(OUTFITS)} outfits, all checksums'
          + (', source pixels verified' if build is not None else ''))


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('archive', type=Path)
    cli.add_argument('--build', type=Path, help='verify the pixels against the rendered frame cache')
    cli.add_argument('--pointers', type=Path, help='check the bundled strawberry theme byte for byte')
    args = cli.parse_args()
    check(args.archive, args.build, args.pointers)
