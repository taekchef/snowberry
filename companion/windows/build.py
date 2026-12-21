"""Build Snowberry for Windows from rendered frames and strawberry cursors.

Run from the checkout with Python 3.10+, requirements-render.txt and MinGW-w64.
No installer, downloads, runtime asset paths or background service.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EDGE = 144
LABELS = json.loads((ROOT/'art/outfits.json').read_text('utf-8'))
OUTFITS = tuple(LABELS)
if not 0 < len(OUTFITS) <= 10 or not all(re.fullmatch('[a-z]+', key) for key in OUTFITS):
    raise ValueError('Unexpected Windows wardrobe entries')
EXE = 'Snowberry.exe'
ARCHIVE = 'Snowberry-Companion-Windows.zip'
# Use a distinctive pose for each menu item instead of the neutral first frame.
EXPRESSION_FRAMES = {
    'shiver': 14, 'sneeze': 24, 'yawn': 22, 'stretch': 19,
    'clap': 22, 'laugh': 15, 'surprise': 9, 'idea': 23,
    'cry': 28, 'pout': 20, 'sigh': 24, 'love': 29,
    'sparkle': 16, 'sweep': 21, 'water': 24, 'snack': 12,
}
EXPRESSION_SIZES = (24, 30, 36, 48)


def catalog():
    """The two JSON lists also specify the order of the tray action gallery."""
    result = []
    for spec, folder in [('states', 'finished'), ('reactions', 'reactions')]:
        states = json.loads((ROOT/'art'/f'{spec}.json').read_text('utf-8'))
        for state in states:
            key, frames = state['id'], state['frames']
            if not re.fullmatch('[a-z]+(-[a-z]+)*', key) or not 1 <= frames <= 128:
                raise ValueError(f'Invalid action metadata for {key!r}')
            if spec == 'reactions' and key in EXPRESSION_FRAMES:
                if not 0 <= EXPRESSION_FRAMES[key] < frames:
                    raise ValueError(f'Invalid expression preview frame for {key!r}')
                state = dict(state, group='表情')
            result.append(dict(state, folder=folder,
                               symbol='SNOW_'+key.replace('-', '_').upper()))
    if len({s['id'] for s in result}) != len(result):
        raise ValueError('Duplicate actions in catalog')
    return result


def write_header(work, clips):
    groups = list(dict.fromkeys(s.get('group', '跟随') for s in clips))

    def wide(s):
        return 'L'+json.dumps(s.replace('&', '&&'), ensure_ascii=False)

    lines = [
        '/* Generated from art/states.json and art/reactions.json. */',
        '#pragma once',
        '#include <wchar.h>',
        f'#define ATLAS_EDGE {EDGE}',
        f'#define OUTFIT_COUNT {len(OUTFITS)}',
        '#define ICON_ID(outfit) (101 + (outfit))',
        '#define PREVIEW_ID(outfit) (201 + (outfit))',
        f'#define EXPRESSION_GROUP {groups.index("表情")}',
        '#define EXPRESSION_ID(outfit, clip) (3000 + (outfit)*SNOW_COUNT + (clip))',
        '#define STATIC_ID(clip) (5000 + (clip))',
        '#define ANIMATED_ID(clip) (6000 + (clip))',
        '#define FRAME_MS 50',
        '#define RESOURCE_ID(outfit, clip) (1000 + (outfit)*SNOW_COUNT + (clip))',
        'typedef enum {',
        *[f'    {s["symbol"]},' for s in clips],
        '    SNOW_COUNT',
        '} Clip;',
        'typedef struct {',
        '    unsigned frames, group;',
        '    const wchar_t *name;',
        '} ClipInfo;',
        'static const ClipInfo clips[SNOW_COUNT] = {'
    ]
    for s in clips:
        group = groups.index(s.get('group', '跟随'))
        label = s['name'] if s.get('group') == '表情' else s['action']
        lines.append(f'    {{{s["frames"]}, {group}, {wide(label)}}},')
    lines += [
        '};',
        'static const wchar_t *const groups[] = {',
        *[f'    {wide(name)},' for name in groups],
        '};',
        '#ifdef _WIN32',
        'static const wchar_t *const outfit_names[OUTFIT_COUNT] = {',
        *[f'    {wide(name)},' for name in LABELS.values()],
        '};',
        '#endif',
    ]
    (work/'catalog.h').write_text('\n'.join(lines)+'\n', encoding='utf-8')


def sprite(frame):
    """Preserve the rig's registration across poses, including jumps and leans."""
    from PIL import Image, ImageFilter
    from compose import companion, shrink
    base = companion(frame, edge=EDGE*2, ratio=.938, cx=.5, cy=.494)
    shadow = Image.new('RGBA', base.size, '#613046')
    alpha = base.getchannel('A').filter(ImageFilter.GaussianBlur(EDGE*.022))
    shadow.putalpha(alpha.point(lambda a: a*.28))
    out = Image.new('RGBA', base.size)
    out.paste(shadow, (0, round(EDGE*.018)))
    out.alpha_composite(base)
    return shrink(out, EDGE)


def tray_icon(frame):
    from PIL import Image, ImageChops, ImageDraw
    face = frame.crop((26, 0, 118, 92))
    # Continue the cheek contour instead of leaving a flat cut at the collar.
    matte = Image.new('L', (368, 368))
    pen = ImageDraw.Draw(matte)
    pen.rectangle((0, 0, 367, 228), fill=255)
    pen.ellipse((52, 96, 316, 360), fill=255)
    alpha = matte.resize(face.size, Image.Resampling.LANCZOS)
    face.putalpha(ImageChops.multiply(face.getchannel('A'), alpha))
    return face


def write_assets(work, build, clips, pointers=None):
    from PIL import Image
    sys.path.insert(0, str(ROOT/'src'))
    from compose import companion
    from wardrobe import png_bytes
    shutil.copyfile(HERE/'manifest.xml', work/'manifest.xml')
    rc = ['1 24 "manifest.xml"']
    for outfit, name in enumerate(OUTFITS):
        rc.append(f'{101+outfit} ICON "{name}.ico"')
        rc.append(f'{201+outfit} ICON "{name}-look.ico"')
        for index, clip in enumerate(clips):
            key = clip['id']
            folder = build/name/clip['folder']/key
            atlas = Image.new('RGBA', (EDGE, EDGE*clip['frames']))
            print(f'{name} · {key} × {clip["frames"]}', flush=True)
            for n in range(clip['frames']):
                path = folder/f'{n:03}.png'
                with Image.open(path) as frame:
                    if frame.width != frame.height or 'A' not in frame.getbands():
                        raise ValueError(f'Expected a square transparent frame at {path}')
                    layer = sprite(frame)
                    if EXPRESSION_FRAMES.get(key) == n:
                        rid = 3000+outfit*len(clips)+index
                        layer.save(work/f'{rid}.ico', sizes=[(x, x) for x in EXPRESSION_SIZES])
                        rc.append(f'{rid} ICON "{rid}.ico"')
                    if key == 'arrow' and n == 0:
                        # Explorer shows the entire outfit at large icon sizes.
                        # The smaller tray icon stays a legible close-up.
                        look = companion(frame, edge=384, ratio=.938, cx=.5, cy=.494)
                        face = tray_icon(layer)
                        look.save(work/f'{name}.ico', append_images=[face], sizes=[
                            (n, n) for n in (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)])
                        look.save(work/f'{name}-look.ico', sizes=[
                            (n, n) for n in (24, 28, 32, 36, 42, 48, 56, 64, 84)])
                if not layer.getbbox():
                    raise ValueError(f'Empty frame at {path}')
                atlas.paste(layer, (0, n*EDGE))
            rid = 1000+outfit*len(clips)+index
            (work/f'{rid}.png').write_bytes(png_bytes(atlas))
            rc.append(f'{rid} RCDATA "{rid}.png"')
    if pointers:
        for rid, (filename, data) in pointers.items():
            (work/filename).write_bytes(data)
            # 21 is RT_ANICURSOR. LoadImage chooses the best embedded DPI size.
            kind = '21' if filename.endswith('.ani') else 'CURSOR'
            rc.append(f'{rid} {kind} "{filename}"')
    rc.append((HERE/'version.rc').read_text('utf-8'))
    (work/'companion.rc').write_text('\n'.join(rc)+'\n', encoding='utf-8')


def compiler(env, default):
    value = os.environ.get(env)
    if value:
        return value
    return default if os.name == 'nt' else 'x86_64-w64-mingw32-'+default


def compile_windows(work, cc, windres, smoke):
    # windres invokes its own preprocessor. Pass a plain executable name so
    # a path containing spaces works even on older releases of binutils.
    env = os.environ.copy()
    env['PATH'] = str(Path(cc).parent) + os.pathsep + env.get('PATH', '')
    subprocess.run([windres, '--preprocessor='+Path(cc).name, '--preprocessor-arg=-E',
                    '--preprocessor-arg=-xc', '--preprocessor-arg=-DRC_INVOKED',
                    '-i', 'companion.rc', '-O', 'coff', '-o', 'companion.o'],
                   cwd=work, env=env, check=True)
    common = [cc, '-std=c11', '-Wall', '-Wextra', '-Wpedantic', '-O2',
              '-finput-charset=UTF-8', '-DUNICODE', '-D_UNICODE',
              '-D_WIN32_WINNT=0x0A00', '-DWINVER=0x0A00', '-DWIN32_LEAN_AND_MEAN',
              '-I.', '-I', str(HERE), '-Wl,--no-insert-timestamp', '-static-libgcc']
    libraries = ['companion.o', '-lole32', '-lwindowscodecs', '-luuid',
                 '-lshell32', '-lshcore', '-lgdi32', '-luser32']
    subprocess.run([*common, '-s', '-mwindows', '-municode', str(HERE/'main.c'),
                    *libraries, '-o', EXE], cwd=work, check=True)
    if smoke:
        subprocess.run([*common, str(ROOT/'tests/companion_win_smoke.c'),
                        *libraries, '-o', 'smoke.exe'], cwd=work, check=True)


def pointer_files(folder, clips):
    """Read only the checked artwork, never ship or invoke an installer."""
    folder = folder.resolve()
    def read(name):
        path = folder/name
        if path.is_symlink() or not path.resolve().is_relative_to(folder):
            raise ValueError(f'Invalid path in pointer package: {name}')
        return path.read_bytes()

    hashes = {}
    for line in read('SHA256SUMS.txt').decode('utf-8-sig').splitlines():
        digest, name = line.split('  ', 1)
        if name in hashes or not re.fullmatch(r'[a-f0-9]{64}', digest):
            raise ValueError('Unexpected pointer manifest')
        hashes[name] = digest

    def checked(name):
        data = read(name)
        if hashes.get(name) != sha256(data).hexdigest():
            raise ValueError(f'Unexpected pointer hash for {name}. Rebuild with src/pointer.py.')
        return data

    if json.loads(checked('catalog.json')).get('variant') != 'pointer':
        raise ValueError('Choose the character-free package built by src/pointer.py')
    assets = {}
    for index, clip in enumerate(clips):
        if not clip.get('role'):
            continue
        key = clip['id']
        assets[5000+index] = (key+'.cur', checked(f'static/{key}.cur'))
        if key in ('wait', 'progress'):
            assets[6000+index] = (key+'.ani', checked(f'animated/{key}.ani'))
    if len(assets) != 19:
        raise ValueError('Expected 17 system roles and 2 optional animations')
    return assets


def package(work, dist, paired=True):
    def windows_file(path):
        content = path.read_text('utf-8').replace('\n', '\r\n')
        return content.encode('utf-8-sig')

    content = [
        (EXE, (work/EXE).read_bytes()),
        ('Readme.txt', windows_file(HERE/('Readme.txt' if paired else 'Readme-follow.txt'))),
        ('LICENSE.txt', windows_file(ROOT/'LICENSE')),
        ('NOTICE.txt', windows_file(ROOT/'art/NOTICE.txt')),
    ]
    if paired:
        content.insert(1, ('Snowberry-Guide.png', (ROOT/'docs/guide-Windows.png').read_bytes()))
    with ZipFile(dist/ARCHIVE, 'w') as output:
        for name, data in content:
            entry = ZipInfo('Snowberry-Companion/'+name, (2026, 1, 1, 0, 0, 0))
            entry.create_system = 0
            entry.external_attr = 0x20
            output.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=6)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, default=ROOT/'build')
    parser.add_argument('--dist', type=Path, default=ROOT/'dist')
    parser.add_argument('--cc', default=compiler('MINGW_CC', 'gcc'))
    parser.add_argument('--windres', default=compiler('MINGW_WINDRES', 'windres'))
    pairing = parser.add_mutually_exclusive_group()
    pairing.add_argument('--pointers', type=Path,
                         help='embed character-free strawberry tools (default: build/pointer)')
    pairing.add_argument('--no-pointers', action='store_true',
                         help='build the character alone without changing the system pointer')
    parser.add_argument('--smoke', action='store_true',
                        help='also build the separate, local test executable in build/')
    args = parser.parse_args()
    for tool in (args.cc, args.windres):
        if shutil.which(tool) is None:
            parser.error(f'MinGW-w64 program not found: {tool}')
    build, dist = args.build.resolve(), args.dist.resolve()
    build.mkdir(parents=True, exist_ok=True)
    dist.mkdir(parents=True, exist_ok=True)
    clips = catalog()
    folder = args.pointers or build/'pointer'
    pointers = None if args.no_pointers else pointer_files(folder, clips)
    with TemporaryDirectory(prefix='companion-', dir=build) as tmp:
        work = Path(tmp)
        write_header(work, clips)
        write_assets(work, build, clips, pointers)
        compile_windows(work, str(Path(shutil.which(args.cc)).resolve()),
                        str(Path(shutil.which(args.windres)).resolve()), args.smoke)
        if args.smoke:
            shutil.copyfile(work/'smoke.exe', build/'companion-smoke.exe')
        package(work, dist, paired=bool(pointers))
    print(f'Wrote {dist/ARCHIVE}')


if __name__ == '__main__':
    main()
