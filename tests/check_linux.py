"""Verify an extracted and installed Linux archive with native libXcursor.

Add --wayland for a private in-process wl_shm client/server test and --xvfb
for an X11 screen readback. No running desktop or live session is used.
"""
import argparse
import ctypes as C
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from ani import load
from linux import ALIASES, FOLDER, THEMES
from theme import FPS, SIZES, STATES, points

# All shape names in cursor-shape-v1 v2, in protocol order.
SHAPES = """
default context-menu help pointer progress wait cell crosshair text vertical-text
alias copy move no-drop not-allowed grab grabbing e-resize n-resize ne-resize
nw-resize s-resize se-resize sw-resize w-resize ew-resize ns-resize nesw-resize
nwse-resize col-resize row-resize all-scroll zoom-in zoom-out dnd-ask all-resize
""".split()


def fixtures(windows=None, name='Custom', build=ROOT/'build'):
    """Generate expectations independently from the Linux encoder."""
    if windows is not None:
        catalog = json.loads((windows/'catalog.json').read_text('utf-8'))
        states = []
        for state in catalog['states']:
            key, count, delay = state['id'], state['frames'], round(1000 / catalog['fps'])
            if catalog.get('variant') == 'pointer' and count == 2:
                sources = load(windows/'animated'/f'{key}.ani')
                assert all(len(frames) == 2 and step == delay for frames, _, step in sources.values())
                if all(frames[0].tobytes() == frames[1].tobytes() for frames, _, _ in sources.values()):
                    count, delay = 1, 0
            states.append((key, count, {n: tuple(state['hotspots'][str(n)]) for n in SIZES}, delay))
        yield name, windows, states
    else:
        states = [(s['id'], s['frames'], points(s['id']), 1000 // FPS) for s in STATES]
        for outfit, (label, _) in THEMES.items():
            yield label, build/outfit/'windows', states


class Image(C.Structure):
    _fields_ = [(n, C.c_uint32) for n in ('version', 'size', 'width', 'height', 'xhot', 'yhot', 'delay')]
    _fields_ += [('pixels', C.POINTER(C.c_uint32))]


class Images(C.Structure):
    _fields_ = [('count', C.c_int), ('images', C.POINTER(C.POINTER(Image))), ('name', C.c_char_p)]


def native_check(base, cases):
    os.environ['XCURSOR_PATH'] = str(base)
    lib = C.CDLL('libXcursor.so.1')
    read = lib.XcursorLibraryLoadImages
    read.restype, read.argtypes = C.POINTER(Images), (C.c_char_p, C.c_char_p, C.c_int)
    free = lib.XcursorImagesDestroy
    free.restype, free.argtypes = None, (C.POINTER(Images),)
    total = aliases = pixels = 0
    for label, windows, states in cases:
        for still in (False, True):
            name = 'Snowberry-' + label + ('-Still' if still else '')
            for key, count, hotspots, delay in states:
                path = windows/('static' if still else 'animated')/(key + ('.cur' if still else '.ani'))
                data = load(path)
                assert set(data) == set(SIZES)
                for n, (rgba, hot, ms) in data.items():
                    if not still and count == 1 and delay == 0:
                        assert len(rgba) == 2 and np.array_equal(rgba[0], rgba[1])
                        rgba, ms = rgba[:1], 0
                    assert len(rgba) == (1 if still else count)
                    assert ms == (0 if still else delay)
                    assert hot == hotspots[n]
                    # Compute ARGB integers independently of the writer's
                    # little-endian BGRA byte packing, including alpha-zero edges.
                    r, g, b, a = np.moveaxis(rgba.astype(np.uint32), -1, 0)
                    expect = (a << 24) | (((r*a + 127)//255) << 16) | (((g*a + 127)//255) << 8) | ((b*a + 127)//255)
                    for file in [key, *ALIASES.get(key, '').split()]:
                        images = read(file.encode(), name.encode(), n)
                        assert images, (name, file, n)
                        try:
                            assert images.contents.count == len(rgba), (name, file, n)
                            for i in range(len(rgba)):
                                frame = images.contents.images[i].contents
                                assert (frame.version, frame.size, frame.width, frame.height) == (1, n, n, n)
                                assert (frame.xhot, frame.yhot, frame.delay) == (*hot, ms)
                                argb = np.ctypeslib.as_array(frame.pixels, shape=(n, n))
                                assert np.array_equal(argb, expect[i]), (name, file, n, i)
                        finally:
                            free(images)
                        if file == key:
                            total += len(rgba)
                            pixels += n*n*len(rgba)
                        else:
                            aliases += 1
            print('Checked with libXcursor', name, flush=True)
    print(f'OK libXcursor · {total:,} frames · {pixels:,} pixels · {aliases:,} alias lookups')


def unpack(target, archive, cases, custom, notice):
    names = [label for label, _, _ in cases]
    prefix = FOLDER
    if custom:
        catalog = json.loads((cases[0][1]/'catalog.json').read_text('utf-8'))
        prefix = 'Snowberry-Pointers-Linux' if catalog.get('variant') == 'pointer' else f'Snowberry-{names[0]}-Linux'
    keys = {s['id'] for s in STATES}
    aliases = {a: k for k in ALIASES for a in ALIASES[k].split()}
    assert len(keys) == 32 and not keys.intersection(aliases)
    assert set(SHAPES).issubset(keys | set(aliases))
    assert {s['css'] for s in STATES} - {'auto'} <= keys | set(aliases)
    with tarfile.open(archive) as package:
        members = package.getmembers()
        assert len(members) == len({m.name for m in members})
        for entry in members:
            assert entry.isdir() or entry.isfile() or entry.issym()
            assert entry.name.split('/')[0] == prefix and '..' not in entry.name.split('/')
            assert entry.uid == entry.gid == entry.mtime == 0
            if entry.issym():
                assert entry.linkname in keys
                assert aliases[Path(entry.name).name] == entry.linkname
        package.extractall(target, filter='data')
    root = target/prefix
    recorded = (root/'themes.txt').read_text(encoding='ascii').splitlines()
    assert recorded == [f'Snowberry-{label}{suffix}' for label in names for suffix in ('', '-Still')]
    for label in names:
        for suffix in ('', '-Still'):
            folder = root/('Snowberry-' + label + suffix)
            assert (folder/'index.theme').read_text('utf-8').startswith('[Icon Theme]\n')
            cursors = folder/'cursors'
            assert {p.name for p in cursors.iterdir()} == keys | set(aliases)
            assert all((cursors/k).is_file() and not (cursors/k).is_symlink() for k in keys)
            assert all(os.readlink(cursors/a) == k for a, k in aliases.items())
    for path, source in [('install.py', 'linux/install.py'), ('LICENSE', 'LICENSE')]:
        assert not (root/path).is_symlink()
        assert (root/path).read_bytes() == (ROOT/source).read_bytes()
    if not custom:
        assert (root/'README.md').read_bytes() == (ROOT/'docs/LINUX.md').read_bytes()
    else:
        assert all(name in (root/'README.md').read_text('utf-8') for name in recorded)
    if notice or not custom:
        assert (root/'NOTICE.txt').read_bytes() == (notice or ROOT/'art/NOTICE.txt').read_bytes()
    else:
        assert (root/'NOTICE.txt').stat().st_size > 0
    listed = {}
    for line in (root/'SHA256SUMS').read_text('ascii').splitlines():
        digest, name = line.split('  ')
        listed[name] = digest
    actual = {p.relative_to(root).as_posix(): sha256(p.read_bytes()).hexdigest() for p in root.rglob('*')
              if p.is_file() and not p.is_symlink() and p.name != 'SHA256SUMS'}
    assert actual == listed
    return root


def install_for_test(root, home):
    home.mkdir()
    names = (root/'themes.txt').read_text('ascii').splitlines()
    data = home/'user data'
    env = dict(os.environ, HOME=str(home), XDG_DATA_HOME=str(data))
    script = [sys.executable, '-I', str(root/'install.py')]

    def run(*args, ok):
        result = subprocess.run([*script, *args], env=env, text=True, encoding='utf-8', capture_output=True)
        assert (result.returncode == 0) == ok, result

    if not os.geteuid():
        run(ok=False)
        print('Installer correctly refused root. Reading extracted files instead.')
        return root
    run('../invalid', ok=False)
    assert not list(home.iterdir())
    run(names[-1], ok=True)
    icons = data/'icons'
    assert [p.name for p in icons.iterdir()] == [names[-1]]
    marker = icons/names[-1]/'index.theme'
    original = marker.read_bytes()
    marker.write_bytes(b'local settings')
    run(ok=False)
    assert marker.read_bytes() == b'local settings' and len(list(icons.iterdir())) == 1
    marker.write_bytes(original)
    run(*names[:-1], ok=True)
    for folder in icons.iterdir():
        assert (home/'.icons'/folder.name).samefile(folder)
        assert (folder/'cursors'/'left_ptr').is_symlink()
    print('OK unprivileged install, compatibility links and non-overwrite checks')
    return home/'.icons'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, default=ROOT/'build')
    parser.add_argument('--windows', type=Path)
    parser.add_argument('--name', default='Custom')
    parser.add_argument('--notice', type=Path)
    parser.add_argument('--archive', type=Path, default=ROOT/'dist/Snowberry-Linux.tar.gz')
    parser.add_argument('--wayland', action='store_true')
    parser.add_argument('--xvfb', nargs='?', const='Xvfb', metavar='EXECUTABLE')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Tests require Python assertions')
    with TemporaryDirectory(prefix='snowberry-test-') as temp:
        folder = Path(temp)
        cases = list(fixtures(args.windows, args.name, args.build))
        themes = unpack(folder, args.archive, cases, args.windows is not None, args.notice)
        installed = install_for_test(themes, folder/'test home')
        native_check(installed, cases)
        custom = ['--windows', str(args.windows), '--name', args.name] if args.windows else []
        if args.xvfb:
            subprocess.run([sys.executable, str(Path(__file__).with_name('check_linux_x11.py')), str(installed),
                            '--xvfb', args.xvfb, *custom], check=True, timeout=180)
        if args.wayland:
            subprocess.run([sys.executable, str(Path(__file__).with_name('check_linux_wayland.py')), str(installed), *custom],
                           env=dict(os.environ, XDG_RUNTIME_DIR=temp), check=True, timeout=180)
