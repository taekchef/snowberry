"""Verify real X11 rendering in a private Xvfb with no connection to the desktop.

XFixes can expose a 1×1 placeholder for animated cursors. Instead read the
actual Xvfb XWD framebuffer where the X server has composited the cursor.
"""
import argparse
from contextlib import contextmanager
import ctypes as C
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import time

import numpy as np

from check_linux import Images, SIZES, fixtures


def bind(lib, name, result, *args):
    function = getattr(lib, name)
    function.argtypes, function.restype = args, result
    return function


@contextmanager
def xvfb(exe):
    with tempfile.TemporaryDirectory() as temp:
        # A private Xauthority cookie valid for this server only. Let Xvfb
        # choose a free display and return its number via the pipe.
        cookie = Path(temp)/'test.Xauthority'
        record = struct.pack('>H', 65535)
        for field in (b'', b'', b'MIT-MAGIC-COOKIE-1', os.urandom(16)):
            record += struct.pack('>H', len(field)) + field
        cookie.write_bytes(record)
        os.environ['XAUTHORITY'] = str(cookie)
        command = [exe, '-displayfd', '1', '-nolisten', 'tcp', '-noreset', '-auth', str(cookie),
                   '-screen', '0', '640x480x24', '-fbdir', temp]
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
            try:
                number = process.stdout.readline().strip()
                if not number.isdigit():
                    raise RuntimeError('Xvfb failed. Check local socket permissions and -displayfd support.')
                path = Path(temp)/'Xvfb_screen0'
                with path.open('rb') as source:
                    head = struct.unpack('>25I', source.read(100))
                assert head[4:6] == (640, 480) and head[11] == 32 and head[7] == 0
                frame = np.memmap(path, mode='r', dtype='<u4', offset=head[0]+12*head[19], shape=(480, 640))
                yield b':' + number, frame
            finally:
                process.terminate()


def wait_frame(area, expected, previous=None):
    # Xvfb updates its framebuffer asynchronously. Give the renderer time
    # to finish a complete frame, then check all pixels against the source.
    deadline = time.monotonic() + 1
    while time.monotonic() < deadline:
        pixels = (area & 0xffffff).tobytes()
        if pixels in expected and pixels != previous:
            return pixels
        time.sleep(.008)
    raise AssertionError('No matching cursor frame appeared')


def probe(display_name, frame, root, cases):
    os.environ['XCURSOR_PATH'] = str(root.resolve())
    xlib = C.CDLL('libX11.so.6')
    cursor = C.CDLL('libXcursor.so.1')
    ptr, name, integer, xid = C.c_void_p, C.c_char_p, C.c_int, C.c_ulong
    display = bind(xlib, 'XOpenDisplay', ptr, name)(display_name)
    assert display
    window = bind(xlib, 'XDefaultRootWindow', xid, ptr)(display)
    assert bind(cursor, 'XcursorSupportsARGB', integer, ptr)(display)
    assert bind(cursor, 'XcursorSupportsAnim', integer, ptr)(display)
    set_theme = bind(cursor, 'XcursorSetTheme', integer, ptr, name)
    set_size = bind(cursor, 'XcursorSetDefaultSize', integer, ptr, integer)
    load = bind(cursor, 'XcursorLibraryLoadImages', C.POINTER(Images), name, name, integer)
    dispose = bind(cursor, 'XcursorImagesDestroy', None, C.POINTER(Images))
    create = bind(cursor, 'XcursorLibraryLoadCursor', xid, ptr, name)
    use = bind(xlib, 'XDefineCursor', integer, ptr, xid, xid)
    release = bind(xlib, 'XFreeCursor', integer, ptr, xid)
    sync = bind(xlib, 'XSync', integer, ptr, integer)
    bind(xlib, 'XSetWindowBackground', integer, ptr, xid, xid)(display, window, 0)
    bind(xlib, 'XClearWindow', integer, ptr, xid)(display, window)
    warp = bind(xlib, 'XWarpPointer', integer, ptr, xid, xid, *(integer,)*6)
    warp(display, 0, window, 0, 0, 0, 0, 200, 200)
    checked = changes = 0
    for label, _, states in cases:
        for still in (True, False):
            theme = ('Snowberry-' + label + ('-Still' if still else '')).encode()
            assert set_theme(display, theme)
            for n in SIZES:
                assert set_size(display, n)
                for state, _, hotspots, _ in states:
                    key = state.encode()
                    images = load(key, theme, n)
                    assert images
                    expected = set()
                    for i in range(images.contents.count):
                        pixels = images.contents.images[i].contents.pixels
                        # Premultiplied ARGB over black leaves RGB unchanged.
                        expected.add((np.ctypeslib.as_array(pixels, shape=(n, n)) & 0xffffff).tobytes())
                    dispose(images)
                    handle = create(display, key)
                    assert handle
                    use(display, window, handle)
                    sync(display, 0)
                    x, y = hotspots[n]
                    area = frame[200-y:200-y+n, 200-x:200-x+n]
                    try:
                        first = wait_frame(area, expected)
                        checked += 1
                        if not still and len(expected) > 1:
                            wait_frame(area, expected, first)
                            changes += 1
                    except AssertionError as exc:
                        raise AssertionError((theme, key, n)) from exc
                    finally:
                        release(display, handle)
            print('Checked with Xvfb', theme.decode(), flush=True)
    bind(xlib, 'XCloseDisplay', integer, ptr)(display)
    print(f'OK X11 · {checked} exact on-screen readbacks · {changes} on-screen animation changes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--xvfb', default='Xvfb')
    parser.add_argument('--windows', type=Path)
    parser.add_argument('--name', default='Custom')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Tests require Python assertions')
    with xvfb(args.xvfb) as display:
        probe(*display, args.folder, fixtures(args.windows, args.name))
