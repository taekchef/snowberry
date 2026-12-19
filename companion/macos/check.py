"""Check the packaged companion. Add --build to compare every source pixel."""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = 'Snowberry-Companion-macOS'
SOURCE = {
    'finished': ('arrow link text precision move wait unavailable help ew ns nwse nesw grab grabbing '
                 'zoom-in zoom-out progress pen alternate location person copy alias context '
                 'vertical-text cell col row scroll no-drop picker erase').split(),
    'reactions': 'walk run brake joy shy nap curious dance inspect sing rise dive climb glide tug land'.split(),
}
EXACT = set(SOURCE['reactions'] + ['arrow', 'grab', 'grabbing', 'context', 'person'])


def verify_frames(index, read, build):
    if build:
        sys.path.insert(0, str(ROOT/'src'))
        from compose import companion, shrink
    assert (index['edge'], index['columns'], index['fps']) == (192, 8, 20)
    assert index['menuEdge'] == 48
    assert set(index['clips']) == set(SOURCE['finished'] + SOURCE['reactions'])
    groups = Counter(s['group'] for s in index['clips'].values())
    assert groups == {'跟随': 16, '常用': 11, '调整': 8, '拖放': 5, '工具': 8}
    assert len({s['action'] for s in index['clips'].values()}) == 48
    assert {s['icon'] for s in index['clips'].values()} == set(range(48))
    menus = {}
    for outfit in ('berry', 'daisy'):
        data = read(f'Resources/assets/{outfit}/menu.png')
        with Image.open(BytesIO(data)) as menu:
            assert menu.format == 'PNG' and menu.mode == 'RGBA' and menu.size == (384, 288)
            menus[outfit] = menu.copy()
    checked = 0
    for folder, names in SOURCE.items():
        registry = 'states' if folder == 'finished' else 'reactions'
        actions = json.loads((ROOT/'art'/(registry+'.json')).read_text('utf-8'))
        for name in names:
            clip = index['clips'][name]
            ref = next(item for item in actions if item['id'] == name)
            assert clip['frames'] == ref['frames'] and clip['folder'] == folder
            assert clip['action'] == ref['action'] and clip['group'] == ref.get('group', '跟随')
            assert clip['rgbStep'] == (1 if name in EXACT else 3)
            count = ref['frames']
            assert 0 <= clip['poster'] < count
            for outfit in ('berry', 'daisy'):
                x, y = clip['icon']%8*48, clip['icon']//8*48
                poster = menus[outfit].crop((x, y, x+48, y+48))
                bounds = poster.getchannel('A').getbbox()
                assert bounds and min(bounds[:2]) > 0 and max(bounds[2:]) < 48
                data = read(f'Resources/assets/{outfit}/{name}.png')
                with Image.open(BytesIO(data)) as sheet:
                    assert sheet.mode == 'RGBA' and sheet.format == 'PNG'
                    assert sheet.size == (192*8, 192*((count+7)//8))
                    for i in range(((count+7)//8)*8):
                        x, y = i%8*192, i//8*192
                        tile = sheet.crop((x, y, x+192, y+192))
                        bounds = tile.getchannel('A').getbbox()
                        if i >= count:
                            assert bounds is None
                            continue
                        assert bounds and min(bounds[:2]) > 0 and max(bounds[2:]) < 192
                        if build:
                            original = build/outfit/folder/name/f'{i:03d}.png'
                            with Image.open(original) as frame:
                                if i == clip['poster']:
                                    key = companion(frame, edge=192, ratio=.84, cx=.5, cy=.495, tiny=True)
                                    assert poster.tobytes() == shrink(key, 48, tiny=True).tobytes(), original
                                sprite = companion(frame, edge=384, ratio=.936, cx=.5, cy=.5)
                                reference = shrink(sprite, 192)
                                if name in EXACT:
                                    assert tile.tobytes() == reference.tobytes(), original
                                else:
                                    extrema = ImageChops.difference(tile, reference).getextrema()
                                    assert extrema[3] == (0, 0), original
                                    assert max(high for low, high in extrema[:3]) <= 1, original
                        checked += 1
    assert checked == 3712, checked
    return checked


def verify_swift(swiftc, manifest):
    if not swiftc:
        print('Swift compiler not available. Package checks only.')
        return
    all_sources = [HERE/'Motion.swift', HERE/'Snowberry.swift']
    flags = [swiftc, '-swift-version', '5', '-parse-as-library']
    native = sys.platform == 'darwin'
    subprocess.run(flags + ['-typecheck' if native else '-parse'] + all_sources, check=True)
    with TemporaryDirectory() as directory:
        path = Path(directory)
        (path/'frames.json').write_bytes(manifest)
        if not native and shutil.which('ld.lld'):
            flags += ['-use-ld=lld']
        subprocess.run(flags + [all_sources[0], HERE/'tests/MotionTests.swift',
                                '-o', path/'motion-tests'], check=True)
        subprocess.run([path/'motion-tests', path/'frames.json'], check=True)
    if not native:
        print('AppKit parsed only. Window behavior needs macOS.')


def check(dist, build, pointers, swiftc):
    package = dist/(NAME+'.zip')
    assert package.stat().st_size < 95 * 1024**2
    with ZipFile(package) as archive:
        prefix = NAME+'/'
        checksums = archive.read(prefix+'SHA256SUMS').decode().splitlines()
        hashes = {name: value for value, name in (s.split('  ', 1) for s in checksums)}
        seen = set()

        def read(name):
            info = archive.getinfo(prefix+name)
            assert info.external_attr >> 16 == (0o100755 if name == 'Snowberry.command' else 0o100644)
            data = archive.read(info)
            assert sha256(data).hexdigest() == hashes[name]
            seen.add(name)
            return data

        local_path = str(ROOT).encode('utf-8')
        for name in ('Motion.swift', 'Snowberry.swift', 'Info.plist', 'README.md'):
            data = read(name)
            assert data == (HERE/name).read_bytes() and local_path not in data
        assert read('LICENSE') == (ROOT/'LICENSE').read_bytes()
        assert read('NOTICE.txt') == (ROOT/'art/NOTICE.txt').read_bytes()
        script = read('Snowberry.command')
        assert script == (HERE/'script/build_and_run.sh').read_bytes().replace(b'\r\n', b'\n')
        assert script.startswith(b'#!/bin/bash\n') and b'\r' not in script and local_path not in script
        if shutil.which('bash'):
            subprocess.run(['bash', '-n'], input=script, check=True)
        config = plistlib.loads(read('Info.plist'))
        assert config['CFBundleExecutable'] == 'Snowberry'
        assert config['LSUIElement'] and config['LSMinimumSystemVersion'] == '12.0'
        assert config['CFBundleShortVersionString'] == '3.0.0'
        assert config['CFBundlePackageType'] == 'APPL'
        with Image.open(BytesIO(read('Resources/'+config['CFBundleIconFile']))) as icon:
            assert icon.format == 'ICNS' and icon.size == (1024, 1024)
            icon.load()
        if pointers:
            assert read('Snowberry-Pointers-macOS.zip') == pointers.read_bytes()
        source = read('Snowberry.swift').decode()
        assert set(re.findall(r'NSEvent\.(\w+)', source)) == {'mouseLocation', 'pressedMouseButtons'}
        assert 'panel.ignoresMouseEvents = true' in source and '.nonactivatingPanel' in source
        assert 'for group in art.catalog.groups' in source and 'for clip in group.clips' in source
        assert 'value: clip.rawValue' in source and 'perform.isEnabled = !still && !paused' in source
        assert 'art.previews(in: outfit)' in source and 'choice.image = NSImage(' in source
        for option in ('CompanionSize', 'Spacing', 'Sensitivity'):
            assert f'for option in {option}.allCases' in source
        manifest = read('Resources/frames.json')
        total = verify_frames(json.loads(manifest), read, build)
        assert seen == set(hashes) and len(seen) == len(checksums)
        assert sorted(archive.namelist()) == sorted(prefix+name for name in [*seen, 'SHA256SUMS'])
    print(f'OK · 2 outfits × 48 clips · 96 menu icons · {total:,} frames · '
          f'{package.stat().st_size/1024**2:.2f} MiB', flush=True)
    if build:
        print('Automatic clips exact. Menu-only RGB error ≤ 1/255. All alpha planes exact.', flush=True)
    verify_swift(swiftc, manifest)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so assertions are enabled')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--dist', type=Path, default=ROOT/'dist')
    cli.add_argument('--build', type=Path, help='Compare every frame to the supplied render directory')
    cli.add_argument('--pointers', type=Path, help='Expected optional pointer ZIP')
    cli.add_argument('--swiftc', default=shutil.which('swiftc'))
    opts = cli.parse_args()
    check(opts.dist, opts.build, opts.pointers, opts.swiftc)
