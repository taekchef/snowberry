"""Build the optional portable Windows companion from rendered frame sequences.

Run from the checkout with Python 3.10+, requirements.txt and MinGW-w64.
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
OUTFITS = ('berry', 'daisy')
EXE = 'Snowberry-Companion.exe'
ARCHIVE = 'Snowberry-Companion-Windows.zip'


def catalog():
    """The two JSON lists also specify the order of the tray action gallery."""
    result = []
    for spec, folder in [('states', 'finished'), ('reactions', 'reactions')]:
        states = json.loads((ROOT/'art'/f'{spec}.json').read_text('utf-8'))
        for state in states:
            key, frames = state['id'], state['frames']
            if not re.fullmatch('[a-z]+(-[a-z]+)*', key) or not 1 <= frames <= 128:
                raise ValueError(f'Invalid action metadata for {key!r}')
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
        lines.append(f'    {{{s["frames"]}, {group}, {wide(s["action"])}}},')
    lines += [
        '};',
        'static const wchar_t *const groups[] = {',
        *[f'    {wide(name)},' for name in groups],
        '};',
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


def write_assets(work, build, clips):
    from PIL import Image
    sys.path.insert(0, str(ROOT/'src'))
    shutil.copyfile(HERE/'manifest.xml', work/'manifest.xml')
    rc = ['1 24 "manifest.xml"', '101 ICON "berry.ico"', '102 ICON "daisy.ico"']
    for outfit, name in enumerate(OUTFITS):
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
                if not layer.getbbox():
                    raise ValueError(f'Empty frame at {path}')
                atlas.paste(layer, (0, n*EDGE))
                if key == 'arrow' and n == 0:
                    portrait = tray_icon(layer)
                    portrait.save(work/f'{name}.ico',
                                  sizes=[(n, n) for n in (16, 20, 24, 32, 40, 48, 64)])
            rid = 1000+outfit*len(clips)+index
            atlas.save(work/f'{rid}.png', compress_level=7)
            rc.append(f'{rid} RCDATA "{rid}.png"')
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
    """Copy only the optional, checked pointer package. Never run an installer."""
    folder = folder.resolve()
    names = {'Install.cmd', 'Uninstall.cmd', 'Test-Windows.ps1', 'catalog.json', '先读我.txt'}
    for clip in clips:
        if clip['folder'] == 'finished':
            names.add(f'animated/{clip["id"]}.ani')
            names.add(f'static/{clip["id"]}.cur')
    files = {}
    for name in sorted(names | {'SHA256SUMS.txt'}):
        path = folder/name
        if path.is_symlink() or not path.resolve().is_relative_to(folder):
            raise ValueError(f'Invalid path in pointer package: {name}')
        files[name] = path.read_bytes()
    if json.loads(files['catalog.json']).get('variant') != 'pointer':
        raise ValueError('Choose the character-free package built by src/pointer.py')
    expected = [f'{sha256(files[name]).hexdigest()}  {name}' for name in sorted(names)]
    if files['SHA256SUMS.txt'].decode('utf-8-sig').splitlines() != expected:
        raise ValueError('Unexpected pointer files or hashes. Rebuild with src/pointer.py.')
    return [('Snowberry-Strawberry/'+name, content) for name, content in files.items()]


def package(work, dist, pointers=()):
    def windows_file(path):
        content = path.read_text('utf-8').replace('\n', '\r\n')
        return content.encode('utf-8-sig')

    content = [
        (EXE, (work/EXE).read_bytes()),
        ('Readme.txt', windows_file(HERE/'Readme.txt')),
        ('LICENSE.txt', windows_file(ROOT/'LICENSE')),
        ('NOTICE.txt', windows_file(ROOT/'art/NOTICE.txt')),
        *pointers,
    ]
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
                         help='include optional character-free tools (default: build/pointer if present)')
    pairing.add_argument('--no-pointers', action='store_true',
                         help='package only the app and its documentation')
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
    include = not args.no_pointers and (args.pointers or folder.is_dir())
    pointers = pointer_files(folder, clips) if include else []
    with TemporaryDirectory(prefix='companion-', dir=build) as tmp:
        work = Path(tmp)
        write_header(work, clips)
        write_assets(work, build, clips)
        compile_windows(work, str(Path(shutil.which(args.cc)).resolve()),
                        str(Path(shutil.which(args.windres)).resolve()), args.smoke)
        if args.smoke:
            shutil.copyfile(work/'smoke.exe', build/'companion-smoke.exe')
        package(work, dist, pointers)
    print(f'Wrote {dist/ARCHIVE}')


if __name__ == '__main__':
    main()
