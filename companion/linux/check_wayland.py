"""Load every bundled outfit through libwayland-cursor on a private socketpair.

Uses only the wl_shm test harness. No running desktop, theme installation,
display connection, user configuration or synthetic input is involved.
"""
from argparse import ArgumentParser
from contextlib import ExitStack
import ctypes as C
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from pointer_pack import theme_files, theme_id, theme_path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tests'))
from check_linux_wayland import ALIASES, Cursor, Image, bind, integer, ptr, shared_memory, string, uint
from theme import FPS, OUTFITS, SIZES, STATES, points


def verify(root):
    info = json.loads((root/'frames.json').read_text(encoding='utf-8'))
    loops = set(info['nativeLoops'])
    assert tuple(info['outfits']) == OUTFITS and loops <= {s['id'] for s in STATES}
    lib = C.CDLL('libwayland-cursor.so.0')
    load = bind(lib, 'wl_cursor_theme_load', ptr, string, integer, ptr)
    lookup = bind(lib, 'wl_cursor_theme_get_cursor', C.POINTER(Cursor), ptr, string)
    buffer = bind(lib, 'wl_cursor_image_get_buffer', ptr, C.POINTER(Image))
    frame_at = bind(lib, 'wl_cursor_frame', integer, C.POINTER(Cursor), uint)
    destroy = bind(lib, 'wl_cursor_theme_destroy', None, ptr)
    lookups = buffers = 0
    with TemporaryDirectory() as temp, ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ, HOME=temp, XCURSOR_PATH=temp, XDG_RUNTIME_DIR=temp))
        for outfit in OUTFITS:
            directory = stack.enter_context(theme_files(theme_path(root, outfit), outfit=outfit))
            (Path(temp)/directory.name).symlink_to(directory, target_is_directory=True)
        shm, sync = stack.enter_context(shared_memory())
        for outfit in OUTFITS:
            for n in SIZES:
                theme = load(theme_id(outfit).encode(), n, shm)
                assert theme, (outfit, n)
                try:
                    for state in STATES:
                        key = state['id']
                        count = state['frames'] if key in loops else 1
                        delay = 1000//FPS if key in loops else 0
                        for name in (key, *ALIASES.get(key, '').split()):
                            cursor = lookup(theme, name.encode())
                            assert cursor and cursor.contents.name == name.encode(), (outfit, n, name)
                            assert cursor.contents.count == count
                            lookups += 1
                            for i in range(count):
                                image = cursor.contents.images[i]
                                data = image.contents
                                assert (data.width, data.height, data.xhot, data.yhot, data.delay) == (
                                    n, n, *points(key)[n], delay), (outfit, n, name, i)
                                assert frame_at(cursor, i*delay) == i
                                if name == key:
                                    assert buffer(image)
                                    buffers += 1
                            assert frame_at(cursor, count*delay) == 0
                    assert sync() >= 0
                finally:
                    destroy(theme)
                assert sync() >= 0
    print(f'OK • Wayland • {lookups} cursor names and sizes, {buffers} wl_buffers, '
          f'{len(loops)} animated roles per outfit')


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('package', type=Path, help='unpacked companion directory')
    if not __debug__:
        cli.error('Tests require Python assertions')
    verify(cli.parse_args().package.resolve())
