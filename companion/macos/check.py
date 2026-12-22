"""Check the Mac package. For 3.7 use --build to compare the five GLBs
and --frames to compare all 325 PNGs, the frame catalog and the app icon.
For the legacy package --build still compares each Blender render.
"""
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

from PIL import Image, ImageChops, ImageStat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = 'Snowberry-Companion-macOS'
SOURCE = {
    'finished': ('arrow link text precision move wait unavailable help ew ns nwse nesw grab grabbing '
                 'zoom-in zoom-out progress pen alternate location person copy alias context '
                 'vertical-text cell col row scroll no-drop picker erase').split(),
    'reactions': ('walk run brake joy shy nap curious dance inspect sing rise dive climb glide tug land '
                  'shiver sneeze yawn stretch clap laugh surprise idea cry pout sigh love sparkle sweep water snack').split(),
}
OUTFITS = json.loads((ROOT/'art/outfits.json').read_text('utf-8'))


def verify_capes(read, pointers):
    """Check that every path selected by the Swift menu is importable."""
    sources = {}
    if pointers:
        with ZipFile(pointers) as archive:
            sources = {p.removeprefix('Snowberry-macOS/'): archive.read(p)
                       for p in archive.namelist() if p.endswith('.cape')}
        assert len(sources) == 8
    for folder, tahoe in [('macOS-15-and-earlier', False), ('macOS-26-and-later', True)]:
        for style in ('Animated', 'Static'):
            for points in (32, 48):
                path = f'{folder}/{style}/Strawberry-{points}pt.cape'
                data = read('Resources/Pointers/'+path)
                if pointers:
                    assert data == sources.pop(path)
                theme = plistlib.loads(data)
                assert theme['Identifier'].startswith('io.github.taekchef.snowberry.strawberry.')
                assert theme['Version'] == 2 and theme['HiDPI'] and not theme['Cloud']
                cursors = theme['Cursors']
                assert ('com.apple.coregraphics.ArrowS' in cursors) == tahoe
                assert ('com.apple.coregraphics.IBeamS' in cursors) == tahoe
                assert len(cursors) == (44 if tahoe else 42)
                assert (max(c['FrameCount'] for c in cursors.values()) > 1) == (style == 'Animated')
                for cursor in cursors.values():
                    assert 1 <= cursor['FrameCount'] <= 24 and len(cursor['Representations']) == 2
                    assert cursor['PointsWide'] == cursor['PointsHigh'] == points
    assert not sources


def verify_frames(index, read, build, live=False):
    if live:
        from render_frames import thumbnail
    if build:
        sys.path.insert(0, str(ROOT/'src'))
        from compose import companion, shrink
    assert (index['edge'], index['columns'], index['fps']) == (192, 8, 20)
    assert index['outfits'] == [dict(id=key, title=value) for key, value in OUTFITS.items()]
    assert len(OUTFITS) == 5
    assert index['menuEdge'] == 48
    assert set(index['clips']) == set(SOURCE['finished'] + SOURCE['reactions'])
    groups = Counter(s['group'] for s in index['clips'].values())
    assert groups == {'跟随': 16, '表情': 16, '常用': 11, '调整': 8, '拖放': 5, '工具': 8}
    assert len({s['action'] for s in index['clips'].values()}) == 64
    assert {s['icon'] for s in index['clips'].values()} == set(range(64))
    menus = {}
    for outfit in OUTFITS:
        data = read(f'Resources/assets/{outfit}/menu.png')
        with Image.open(BytesIO(data)) as menu:
            assert menu.format == 'PNG' and menu.mode == 'RGBA' and menu.size == (384, 384)
            menus[outfit] = menu.copy()
    checked, worst = 0, 0.
    for folder, names in SOURCE.items():
        registry = 'states' if folder == 'finished' else 'reactions'
        actions = json.loads((ROOT/'art'/(registry+'.json')).read_text('utf-8'))
        for name in names:
            clip = index['clips'][name]
            ref = next(item for item in actions if item['id'] == name)
            assert clip['frames'] == ref['frames'] and clip['folder'] == folder
            group = '表情' if name in SOURCE['reactions'][16:] else ref.get('group', '跟随')
            assert clip['action'] == ref['action'] and clip['group'] == group
            count = ref['frames']
            assert 0 <= clip['poster'] < count
            for outfit in OUTFITS:
                x, y = clip['icon']%8*48, clip['icon']//8*48
                poster = menus[outfit].crop((x, y, x+48, y+48))
                bounds = poster.getchannel('A').getbbox()
                assert bounds and min(bounds[:2]) > 0 and max(bounds[2:]) < 48
                data = read(f'Resources/assets/{outfit}/{name}.png')
                with Image.open(BytesIO(data)) as encoded:
                    assert encoded.format == 'PNG' and encoded.size == (192*8, 192*((count+7)//8))
                    assert encoded.mode == 'RGBA' or (encoded.mode == 'P' and 'transparency' in encoded.info)
                    sheet = encoded.convert('RGBA')
                    if live:
                        expected = thumbnail(sheet, clip)
                        assert expected.tobytes() == poster.crop((2,2,46,46)).tobytes(), (outfit, name)
                    frames = set()
                    for i in range(((count+7)//8)*8):
                        x, y = i%8*192, i//8*192
                        tile = sheet.crop((x, y, x+192, y+192))
                        bounds = tile.getchannel('A').getbbox()
                        if i >= count:
                            assert bounds is None
                            continue
                        assert bounds and min(bounds[:2]) > 0 and max(bounds[2:]) < 192
                        frames.add(sha256(tile.tobytes()).digest())
                        if build:
                            original = build/outfit/folder/name/f'{i:03d}.png'
                            with Image.open(original) as frame:
                                if i == clip['poster']:
                                    key = companion(frame, edge=192, ratio=.84, cx=.5, cy=.495, tiny=True)
                                    assert poster.tobytes() == shrink(key, 48, tiny=True).tobytes(), original
                                sprite = companion(frame, edge=384, ratio=.936, cx=.5, cy=.5)
                                reference = shrink(sprite, 192)
                                # Compare composited colors. Palette quantizers
                                # may differ between platforms, never let them
                                # put color outside the character silhouette.
                                alpha = reference.getchannel('A')
                                actual = tile.getchannel('A')
                                empty = alpha.point([255]+[0]*255)
                                assert not ImageChops.multiply(actual, empty).getbbox(), original
                                diff = ImageChops.difference(reference.convert('RGBa'), tile.convert('RGBa'))
                                mae = sum(ImageStat.Stat(diff, mask=alpha).mean)/4
                                assert mae <= 3.2, (original, mae)
                                worst = max(worst, mae)
                        checked += 1
                    assert len(frames) > 1, (outfit, name, 'frozen animation')
    assert checked == 12680, checked
    return checked, worst


def verify_swift(swiftc, manifest, sample=None, live=False):
    if not swiftc:
        print('Swift compiler not available. Package checks only.')
        return
    all_sources = [HERE/'Motion.swift', HERE/'Snowberry.swift']
    flags = [swiftc, '-swift-version', '5', '-parse-as-library']
    if live:
        all_sources.insert(1, HERE/'Stage.swift')
        flags += ['-D', 'SNOWBERRY_LIVE']
    native = sys.platform == 'darwin'
    subprocess.run(flags + ['-typecheck' if native else '-parse'] + all_sources, check=True)
    with TemporaryDirectory() as directory:
        path = Path(directory)
        (path/'frames.json').write_bytes(manifest)
        if not native and shutil.which('ld.lld'):
            flags += ['-use-ld=lld']
        subprocess.run(flags + [all_sources[0], HERE/'tests/MotionTests.swift',
                                '-o', path/'motion-tests'], check=True)
        command = [path/'motion-tests', path/'frames.json']
        if native and sample:
            (path/'arrow.png').write_bytes(sample)
            command.append(path/'arrow.png')
        subprocess.run(command, check=True)
    if not native:
        print('AppKit parsed only. Window behavior needs macOS.')


def check(dist, build, pointers, swiftc, frames=None):
    package = dist/(NAME+'.zip')
    assert package.stat().st_size < 95 * 1024**2
    with ZipFile(package) as archive:
        prefix = NAME+'/'
        live = prefix+'Stage.swift' in archive.namelist()
        if live:
            from live_build import launcher, stage, index_data
            from render_icon import check_icon
        else:
            assert frames is None, '--frames requires the 3.7 companion'
        checksums = archive.read(prefix+'SHA256SUMS').decode().splitlines()
        hashes = {name: value for value, name in (s.split('  ', 1) for s in checksums)}
        seen = set()

        def read(name):
            info = archive.getinfo(prefix+name)
            assert info.external_attr >> 16 == (0o100755 if name == 'Snowberry.command' else 0o100644)
            data = archive.read(info)
            assert sha256(data).hexdigest() == hashes[name]
            if frames and (name.startswith('Resources/assets/') or
                           name in ('Resources/frames.json', 'Resources/Snowberry.icns')):
                assert data == (frames/name.removeprefix('Resources/')).read_bytes(), name
            seen.add(name)
            return data

        local_path = str(ROOT).encode('utf-8')
        for name in ('Motion.swift', 'Snowberry.swift', 'README.md'):
            data = read(name)
            assert data == (HERE/name).read_bytes() and local_path not in data
        if live:
            assert read('Stage.swift') == (HERE/'Stage.swift').read_bytes()
            for look in OUTFITS:
                data = read(f'Resources/Stage/{look}.html')
                assert b'@engine@' not in data and local_path not in data
                assert b"connect-src 'none'" in data and b'window.drawSnow=' in data
                assert b'window.Snowberry=' in data and b'app.motionPlayer(model)' in data
                if build:
                    assert data == stage(look, build/'model'), look
        assert read('LICENSE') == (ROOT/'LICENSE').read_bytes()
        assert read('NOTICE.txt') == (ROOT/'art/NOTICE.txt').read_bytes()
        script = read('Snowberry.command')
        guide = read('Snowberry-Guide.png')
        assert guide == (ROOT/'docs/guide-macOS.png').read_bytes()
        with Image.open(BytesIO(guide)) as image:
            assert image.format == 'PNG' and min(image.size) >= 480
            image.verify()
        if live:
            assert script == launcher()
        else:
            assert script == (HERE/'script/build_and_run.sh').read_bytes().replace(b'\r\n', b'\n')
        assert script.startswith(b'#!/bin/bash\n') and b'\r' not in script and local_path not in script
        if shutil.which('bash'):
            subprocess.run(['bash', '-n'], input=script, check=True)
            if Path('/usr/bin/shasum').is_file():
                options = ['--live'] if live else []
                subprocess.run([sys.executable, HERE/'tests/LauncherTests.py', *options], check=True)
        config = plistlib.loads(read('Info.plist'))
        assert config['CFBundleExecutable'] == 'Snowberry'
        assert config['LSUIElement'] and config['LSMinimumSystemVersion'] == '12.0'
        expected = plistlib.loads((HERE/'Info.plist').read_bytes())
        if live:
            expected.update(CFBundleShortVersionString='3.7.0', CFBundleVersion='30700.2')
        else:
            assert read('Info.plist') == (HERE/'Info.plist').read_bytes()
        assert config == expected
        assert config['CFBundlePackageType'] == 'APPL'
        icon_data = read('Resources/'+config['CFBundleIconFile'])
        if live:
            check_icon(icon_data)
        with Image.open(BytesIO(icon_data)) as icon:
            assert icon.format == 'ICNS' and icon.size == (1024, 1024)
            icon.load()
        verify_capes(read, pointers)
        source = read('Snowberry.swift').decode()
        assert set(re.findall(r'NSEvent\.(\w+)', source)) == {'mouseLocation', 'pressedMouseButtons'}
        assert 'panel.ignoresMouseEvents = true' in source and '.nonactivatingPanel' in source
        assert 'for group in art.catalog.groups' in source and 'for clip in group.clips' in source
        assert 'value: clip.rawValue' in source and 'perform.isEnabled = !still && !paused' in source
        assert 'art.previews(in: outfit)' in source and 'choice.image = NSImage(' in source
        assert 'for option in art.catalog.outfits' in source and 'value: option.id' in source
        assert 'com.alexzielenski.Mousecape' in source and 'withApplicationAt: app' in source
        assert 'activateFileViewerSelecting' in source and '导入到 Mousecape' in source
        assert 'rememberSettings = false' in source and 'if rememberSettings { saveSettings() }' in source
        assert 'UserDefaults.standard.removeObject(forKey: Self.settingsKey)' in source
        for option in ('CompanionSize', 'Spacing', 'Sensitivity'):
            assert f'for option in {option}.allCases' in source
        manifest = read('Resources/frames.json')
        sample = read('Resources/assets/berry/arrow.png')
        if live:
            assert manifest == index_data()
        total, worst = verify_frames(json.loads(manifest), read, None if live else build, live)
        assert seen == set(hashes) and len(seen) == len(checksums)
        assert sorted(archive.namelist()) == sorted(prefix+name for name in [*seen, 'SHA256SUMS'])
    print(f'OK · guide, 8 capes · 5 outfits × 64 clips · 320 menu icons · {total:,} frames · '
          f'{package.stat().st_size/1024**2:.2f} MiB', flush=True)
    if live:
        print('5 offline stages checked. All menu icons exact.', flush=True)
    elif build:
        print(f'All menu icons exact, backgrounds clear. Worst visible RGBa MAE {worst:.3f}.', flush=True)
    verify_swift(swiftc, manifest, sample, live)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so assertions are enabled')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--dist', type=Path, default=ROOT/'dist')
    cli.add_argument('--build', type=Path, help='Folder containing model/ for 3.7, or the legacy render directory')
    cli.add_argument('--frames', type=Path, help='Compare native images and frame metadata to the supplied directory')
    cli.add_argument('--pointers', type=Path, help='Compare all eight embedded capes to the pointer ZIP')
    cli.add_argument('--swiftc', default=shutil.which('swiftc'))
    opts = cli.parse_args()
    check(opts.dist, opts.build, opts.pointers, opts.swiftc, opts.frames)
