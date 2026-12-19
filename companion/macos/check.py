"""Check the packaged companion. Add --build to compare every source pixel."""
import argparse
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

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = 'Snowberry-Companion-macOS'
SOURCE = {
    'finished': 'arrow grab grabbing person context'.split(),
    'reactions': 'walk run brake joy shy nap curious dance inspect sing'.split(),
}


def verify_frames(index, read, build):
    if build:
        sys.path.insert(0, str(ROOT/'src'))
        from compose import companion, shrink
    assert (index['edge'], index['columns'], index['fps']) == (192, 8, 20)
    assert set(index['clips']) == set(SOURCE['finished'] + SOURCE['reactions'])
    checked = 0
    for folder, names in SOURCE.items():
        registry = 'states' if folder == 'finished' else 'reactions'
        actions = json.loads((ROOT/'art'/(registry+'.json')).read_text('utf-8'))
        for name in names:
            clip = index['clips'][name]
            ref = next(item for item in actions if item['id'] == name)
            assert clip['frames'] == ref['frames'] and clip['folder'] == folder
            count = ref['frames']
            for outfit in ('berry', 'daisy'):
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
                                sprite = companion(frame, edge=384, ratio=.936, cx=.5, cy=.5)
                                assert tile.tobytes() == shrink(sprite, 192).tobytes(), original
                        checked += 1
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
    with ZipFile(dist/(NAME+'.zip')) as archive:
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
        manifest = read('Resources/frames.json')
        total = verify_frames(json.loads(manifest), read, build)
        assert seen == set(hashes) and len(seen) == len(checksums)
        assert sorted(archive.namelist()) == sorted(prefix+name for name in [*seen, 'SHA256SUMS'])
    print('OK · 2 outfits × 15 clips ·', total, 'frames · package, app metadata, icon and hashes', flush=True)
    if build:
        print('All rendered tiles match the source RGBA pixels.', flush=True)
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
