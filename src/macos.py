"""Export deterministic Mousecape 2.0 files from Snowberry's Windows frames.

The Windows input is just a portable source of RGBA pixels and timing. No
Windows or macOS API is needed at build time. See docs/MACOS.md for references.
"""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import plistlib
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from PIL import Image

from ani import load
from theme import OUTFITS


ROOT = Path(__file__).resolve().parents[1]
POINTS = (32, 48)
FRAME_LIMIT = 24  # mousecloak/apply.m rejects the whole cape beyond 24.
PLATFORMS = ('macOS-15-and-earlier', 'macOS-26-and-later')

# Strings refer to com.apple.coregraphics.*, numbers to com.apple.cursor.*.
# Preserve the system's Wait beach ball, invisible cursor, camera and other
# specialized tools without a good equivalent. Busy (4) carries the nap.
SLOTS = {
    'arrow': ('Arrow',),
    'link': (13,),
    'text': ('IBeam', 'IBeamXOR'),
    'precision': (7, 8),
    'move': ('Move',),
    'wait': (4,),
    'unavailable': (3,),
    'help': (40,),
    'ew': (27, 28, 38),
    'ns': (31, 32, 36),
    'nwse': (33, 34, 35),
    'nesw': (29, 30, 37),
    'grab': (12,),
    'grabbing': (11,),
    'zoom-in': (42,),
    'zoom-out': (43,),
    'copy': ('Copy', 5),
    'alias': ('Alias', 2),
    'context': ('ArrowCtx', 24),
    'vertical-text': (26,),
    'cell': (41,),
    'col': (17, 18, 19),
    'row': (21, 22, 23),
    'erase': (25,),
}


def identifiers(tahoe):
    """One logical action may be requested under several system names."""
    mapping = {}
    for action, keys in SLOTS.items():
        for key in keys:
            family = 'cursor' if isinstance(key, int) else 'coregraphics'
            mapping[f'com.apple.{family}.{key}'] = action
    # Slot 20 is Cell XOR on older systems and can act as a crosshair on 26.
    mapping['com.apple.cursor.20'] = 'precision' if tahoe else 'cell'
    if tahoe:
        mapping['com.apple.coregraphics.ArrowS'] = 'arrow'
        mapping['com.apple.coregraphics.IBeamS'] = 'text'
    return mapping


def sample_indices(length):
    """Nearest frame at each evenly spaced phase, preserving frame zero."""
    count = min(length, FRAME_LIMIT)
    if count < 1:
        raise ValueError('A cursor must have at least one frame')
    return [(2*i*length + count) // (2*count) for i in range(count)]


def cursor(images, points):
    """Return a v2 cursor with two vertical RGBA PNG strips at 1× and 2×."""
    base, point, step = images[points]
    retina, pixel, step2 = images[2*points]
    if len(retina) != len(base) or step != step2 or (len(base) > 1 and step <= 0):
        raise ValueError('The two representations must share one timebase')
    if tuple(v//2 for v in pixel) != point:
        raise ValueError('The two representations disagree on the hotspot')
    indices = sample_indices(len(base))
    reps = []
    for n, frames in ((points, base), (points*2, retina)):
        strip = frames[indices].reshape(len(indices)*n, n, 4)
        buffer = BytesIO()
        Image.fromarray(strip).save(buffer, format='PNG', compress_level=8)
        reps.append(buffer.getvalue())
    # The source ANI timebase is an integer number of 1/60-second ticks.
    # Recover it from rounded milliseconds so a 30 fps custom kit won't drift.
    ticks = round(step*60/1000)
    # Fractional points preserve the original 2× hotspot exactly. At 1×
    # each coordinate lies in the same pixel as the standard representation.
    return {
        'FrameCount': len(indices),
        'FrameDuration': len(base)*ticks/(60*len(indices)) if ticks else 1.0,
        'HotSpotX': pixel[0]/2,
        'HotSpotY': pixel[1]/2,
        'PointsWide': float(points),
        'PointsHigh': float(points),
        'Representations': reps,
    }


def representations(folder, animated):
    """Encode each distinct action once, even when several aliases share it."""
    catalog = json.loads((folder/'catalog.json').read_text('utf-8'))
    roles = {item['id']: item for item in catalog['states']}
    source, ext = ('animated', '.ani') if animated else ('static', '.cur')
    results = {pt: {} for pt in POINTS}
    for name in SLOTS:
        path = folder/source/(name+ext)
        images = load(path)
        role = roles[name]
        for n in (32, 48, 64, 96):
            frames, point, delay = images[n]
            if list(point) != role['hotspots'][str(n)]:
                raise ValueError(f'{path}: {n}px hotspot differs from catalog')
            if animated:
                if len(frames) != role['frames'] or delay != round(1000/catalog['fps']):
                    raise ValueError(f'{path}: animation differs from catalog')
            elif len(frames) != 1 or delay:
                raise ValueError(f'{path}: expected a still cursor')
        for pt in POINTS:
            results[pt][name] = cursor(images, pt)
    return results


def cape(art, name, author, points, animated, tahoe):
    """A binary Apple property list deduplicates strips shared by aliases."""
    style = 'Animated' if animated else 'Static'
    system = 'Tahoe' if tahoe else 'Classic'
    key = f'{name}.{style}.{system}.p{points}'.lower()
    data = {
        'Author': author,
        'CapeName': f'Snowberry {name} · {points} pt · {style} · {system}',
        'CapeVersion': 1.0,
        'Identifier': 'io.github.taekchef.snowberry.'+key,
        'Cloud': False,
        'HiDPI': True,
        'MinimumVersion': 2.0,
        'Version': 2.0,
        'Cursors': {ident: art[role] for ident, role in identifiers(tahoe).items()},
    }
    return plistlib.dumps(data, fmt=plistlib.FMT_BINARY)


def package(sources, out, author, notice):
    prefix = 'Snowberry-macOS/'
    hashes = []

    def add(path, data):
        entry = ZipInfo(prefix+path, (2026, 1, 1, 0, 0, 0))
        entry.create_system = 3
        entry.external_attr = 0o100644 << 16
        archive.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=8)
        hashes.append(f'{hashlib.sha256(data).hexdigest()}  {path}\n')

    if out.suffix.lower() != '.zip':
        raise ValueError('Choose a .zip file for the macOS package')
    out.parent.mkdir(parents=True, exist_ok=True)
    # A failed export never replaces the previous complete archive.
    with TemporaryDirectory(dir=out.parent) as work:
        path = Path(work)/'macos.zip'
        with ZipFile(path, 'w') as archive:
            add('先读我.txt', (ROOT/'docs/MACOS.md').read_bytes())
            if notice:
                add('NOTICE.txt', notice.read_bytes())
            for name, folder in sources.items():
                if not re.fullmatch(r'[A-Za-z][A-Za-z0-9-]{0,31}', name):
                    raise ValueError('Use a short ASCII theme name')
                for animated in (True, False):
                    style = 'Animated' if animated else 'Static'
                    for pt, art in representations(folder, animated).items():
                        for platform in PLATFORMS:
                            data = cape(art, name, author, pt, animated, platform == PLATFORMS[1])
                            add(f'{platform}/{style}/{name}-{pt}pt.cape', data)
            add('SHA256SUMS.txt', ''.join(hashes).encode('utf-8'))
        path.replace(out)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    inputs = cli.add_mutually_exclusive_group()
    inputs.add_argument('--build', type=Path, default=ROOT/'build',
                        help='Root containing one windows directory for each outfit')
    inputs.add_argument('--windows', type=Path, help='Single folder with catalog.json, static and animated')
    cli.add_argument('--name', default='Local', help='ASCII theme name for --windows')
    cli.add_argument('--author', help='Display credit in Mousecape')
    cli.add_argument('--notice', type=Path, help='Optional artwork notice for a custom theme')
    cli.add_argument('--out', type=Path, default=ROOT/'dist/Snowberry-macOS.zip')
    opts = cli.parse_args()
    if opts.windows:
        sources = {opts.name: opts.windows}
        author, notice = opts.author or opts.name, opts.notice
    else:
        sources = {key.title(): opts.build/key/'windows' for key in OUTFITS}
        author = opts.author or 'Snowberry contributors'
        notice = opts.notice or ROOT/'art/NOTICE.txt'
    package(sources, opts.out, author, notice)
    print(f'{opts.out} · {len(sources)*8} capes · {len(SLOTS)} actions each · 1× and 2×')


if __name__ == '__main__':
    main()
