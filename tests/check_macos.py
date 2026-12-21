"""Verify a release ZIP independently against its CUR and ANI source pixels.

Uses Pillow's raw BGRA decoder, not the exporter. macOS also runs plutil.
"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import plistlib
from struct import unpack_from
import subprocess
import sys
from zipfile import ZipFile

from PIL import Image

from validate import chunks


ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'Snowberry-macOS/'
PLATFORMS = ('macOS-15-and-earlier', 'macOS-26-and-later')


def expected_slots(tahoe):
    builtins = {
        'Arrow': 'arrow', 'IBeam': 'text', 'IBeamXOR': 'text', 'Copy': 'copy',
        'Alias': 'alias', 'Move': 'move', 'ArrowCtx': 'context',
    }
    if tahoe:
        builtins.update(ArrowS='arrow', IBeamS='text')
    result = {f'com.apple.coregraphics.{key}': val for key, val in builtins.items()}
    # Numeric CoreCursor slots by ID. Preserve hidden, camera, counting and
    # square-resize cursors, as well as the system Wait beach ball.
    ids = {
        2: 'alias', 3: 'unavailable', 4: 'wait', 5: 'copy', 7: 'precision', 8: 'precision',
        11: 'grabbing', 12: 'grab', 13: 'link', 17: 'col', 18: 'col', 19: 'col',
        20: 'precision' if tahoe else 'cell', 21: 'row', 22: 'row', 23: 'row',
        24: 'context', 25: 'erase', 26: 'vertical-text', 27: 'ew', 28: 'ew',
        29: 'nesw', 30: 'nesw', 31: 'ns', 32: 'ns', 33: 'nwse', 34: 'nwse',
        35: 'nwse', 36: 'ns', 37: 'nesw', 38: 'ew', 40: 'help', 41: 'cell',
        42: 'zoom-in', 43: 'zoom-out',
    }
    result.update({f'com.apple.cursor.{k}': v for k, v in ids.items()})
    assert len(result) == (44 if tahoe else 42) and len(set(result.values())) == 24
    return result


def source(folder, state, animated, fps):
    role = state['id']
    still = (folder/'static'/(role+'.cur')).read_bytes()
    if not animated:
        return [memoryview(still)], 1.0
    raw = (folder/'animated'/(role+'.ani')).read_bytes()
    assert raw.startswith(b'RIFF') and raw[8:12] == b'ACON'
    parts = dict(chunks(memoryview(raw)[12:]))
    count = state['frames']
    assert unpack_from('<9I', parts[b'anih']) == (36, count, count, 0, 0, 0, 0, 60//fps, 1)
    assert unpack_from(f'<{count}I', parts[b'rate']) == (60//fps,)*count
    data = parts[b'LIST']
    assert data[:4] == b'fram'
    items = [frame for name, frame in chunks(data[4:]) if name == b'icon']
    assert len(items) == count and items[0] == still
    return items, count/fps


def rgba(cur, n, point):
    assert unpack_from('<HHH', cur) == (0, 2, 4)
    for i in range(4):
        w, h, _, _, x, y, size, start = unpack_from('<4BHHII', cur, 6+i*16)
        if (w, h) == (n, n):
            assert [x, y] == point
            assert size >= 40+n*n*4 and start+size <= len(cur)
            assert unpack_from('<IiiHHI', cur, start) == (40, n, 2*n, 1, 32, 0)
            pixels = cur[start+40:start+40+n*n*4]
            return Image.frombytes('RGBA', (n, n), bytes(pixels), 'raw', 'BGRA', 0, -1)
    raise AssertionError(f'Missing {n}px source')


def verify_cursor(entry, pt, frames, seconds, role):
    count = entry['FrameCount']
    assert type(count) is int and count == min(24, len(frames))
    assert math.isclose(entry['FrameDuration'] * count, seconds, abs_tol=1e-10)
    assert entry['PointsWide'] == entry['PointsHigh'] == pt
    hotspot = entry['HotSpotX'], entry['HotSpotY']
    assert all(0 <= h < pt for h in hotspot)
    assert len(entry['Representations']) == 2
    for scale, blob in enumerate(entry['Representations'], 1):
        n = pt * scale
        point = role['hotspots'][str(n)]
        assert [math.floor(h*scale) for h in hotspot] == point
        if scale == 2:
            assert [h*2 for h in hotspot] == point
        with Image.open(BytesIO(blob)) as strip:
            assert strip.format == 'PNG' and strip.mode == 'RGBA'
            assert strip.size == (n, n*count) and strip.n_frames == 1
            for i in range(count):
                k = math.floor(i*len(frames)/count + .5)
                reference = rgba(frames[k], n, point)
                tile = strip.crop((0, i*n, n, (i+1)*n))
                assert tile.tobytes() == reference.tobytes(), (role['id'], n, i, k)
                assert tile.getpixel(tuple(point))[-1] >= 65, (role['id'], n, point)
    return count * 2


def verify_cape(data, name, tahoe, animated, pt, folder, ids):
    if sys.platform == 'darwin':
        subprocess.run(['/usr/bin/plutil', '-lint', '--', '-'], input=data, check=True)
    assert data.startswith(b'bplist00')
    doc = plistlib.loads(data)
    assert doc['HiDPI'] is True and doc['Cloud'] is False
    assert doc['Version'] == doc['MinimumVersion'] == 2.0 and doc['CapeVersion'] > 0
    assert name in doc['CapeName'] and doc['Author']
    assert ('Tahoe' if tahoe else 'Classic') in doc['CapeName']
    assert ('Animated' if animated else 'Static') in doc['CapeName']
    assert doc['Identifier'] and doc['Identifier'] not in ids
    ids.add(doc['Identifier'])

    slots = expected_slots(tahoe)
    assert doc['Cursors'].keys() == slots.keys()
    catalog = json.loads((folder/'catalog.json').read_text('utf-8'))
    states = {state['id']: state for state in catalog['states']}
    verified = {}
    checked = 0
    for ident, action in slots.items():
        entry = doc['Cursors'][ident]
        if action in verified:
            assert entry == verified[action], ident
            continue
        state = states[action]
        frames, seconds = source(folder, state, animated, catalog['fps'])
        checked += verify_cursor(entry, pt, frames, seconds, state)
        verified[action] = entry
    assert len(verified) == 24
    return checked


def check(path, sources, notice):
    ids = set()
    checked = 0
    with ZipFile(path) as archive:
        inventory = {'先读我.txt': (ROOT/'docs/MACOS.md').read_bytes()}
        if notice:
            inventory['NOTICE.txt'] = notice.read_bytes()
        sums = archive.read(PREFIX+'SHA256SUMS.txt').decode('utf-8').splitlines()
        hashes = {rel: digest for digest, rel in (line.split('  ', 1) for line in sums)}
        for name, folder in sources.items():
            for platform in PLATFORMS:
                for kind in ('Animated', 'Static'):
                    for pt in (32, 48):
                        rel = f'{platform}/{kind}/{name}-{pt}pt.cape'
                        data = archive.read(PREFIX+rel)
                        checked += verify_cape(data, name, platform == PLATFORMS[1],
                                               kind == 'Animated', pt, folder, ids)
                        assert hashes[rel] == sha256(data).hexdigest()
                        inventory[rel] = None
        for rel, expected in inventory.items():
            if expected is not None:
                assert archive.read(PREFIX+rel) == expected
                assert hashes[rel] == sha256(expected).hexdigest()
        assert hashes.keys() == inventory.keys() and len(hashes) == len(sums)
        assert sorted(archive.namelist()) == sorted(PREFIX+name for name in [*inventory, 'SHA256SUMS.txt'])
        assert all(item.external_attr >> 16 == 0o100644 for item in archive.infolist())
    print(f'OK · {len(ids)} Mousecape files · 24 actions each · {checked:,} exact RGBA frames')
    print('Checked aliases, 1×/2× hotspots, original loop durations, PNG strips, file list and hashes.')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so assertions are enabled')
    cli = argparse.ArgumentParser(description=__doc__)
    inputs = cli.add_mutually_exclusive_group()
    inputs.add_argument('--build', type=Path, default=ROOT/'build')
    inputs.add_argument('--windows', type=Path)
    cli.add_argument('--name', default='Local')
    cli.add_argument('--notice', type=Path)
    cli.add_argument('--archive', type=Path, default=ROOT/'dist/Snowberry-macOS.zip')
    opts = cli.parse_args()
    if opts.windows:
        check(opts.archive, {opts.name: opts.windows}, opts.notice)
    else:
        outfits = json.loads((ROOT/'art/outfits.json').read_text('utf-8'))
        roots = {name.title(): opts.build/name/'windows' for name in outfits}
        check(opts.archive, roots, opts.notice or ROOT/'art/NOTICE.txt')
