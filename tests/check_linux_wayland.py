"""Exercise libwayland-cursor in a private client/server over socketpair.

Use through tests/check_linux.py --wayland. The test binds only wl_shm. It
does not connect to a running display, present windows or change any settings.
"""
import argparse
from contextlib import contextmanager
import ctypes as C
import os
from pathlib import Path
import socket
import sys
from threading import Thread

from check_linux import ALIASES, SIZES, fixtures

ptr, string, uint, integer = C.c_void_p, C.c_char_p, C.c_uint32, C.c_int


def bind(lib, name, result, *args):
    fn = getattr(lib, name)
    fn.restype, fn.argtypes = result, args
    return fn


@contextmanager
def shared_memory():
    server = C.CDLL('libwayland-server.so.0')
    client = C.CDLL('libwayland-client.so.0')
    display = bind(server, 'wl_display_create', ptr)()
    assert display and bind(server, 'wl_display_init_shm', integer, ptr)(display) == 0
    local, peer = socket.socketpair()
    assert bind(server, 'wl_client_create', ptr, ptr, integer)(display, local.detach())
    conn = bind(client, 'wl_display_connect_to_fd', ptr, integer)(peer.detach())
    assert conn
    worker = Thread(target=bind(server, 'wl_display_run', None, ptr), args=(display,), daemon=True)
    worker.start()
    try:
        # Inline protocol wrappers for wl_display.get_registry and wl_registry.bind.
        request = bind(client, 'wl_proxy_marshal_flags', ptr, ptr, uint, ptr, uint, uint)
        roundtrip = bind(client, 'wl_display_roundtrip', integer, ptr)
        registry_api = C.addressof(C.c_byte.in_dll(client, 'wl_registry_interface'))
        shm_api = C.addressof(C.c_byte.in_dll(client, 'wl_shm_interface'))
        registry = request(conn, 1, registry_api, 1, 0, ptr())
        names = {}
        global_cb = C.CFUNCTYPE(None, ptr, ptr, uint, string, uint)
        remove_cb = C.CFUNCTYPE(None, ptr, ptr, uint)
        listeners = (ptr*2)(
            C.cast(global_cb(lambda _, obj, key, name, ver: names.update({name: key})), ptr),
            C.cast(remove_cb(lambda *_: None), ptr))
        assert not bind(client, 'wl_proxy_add_listener', integer, ptr, ptr, ptr)(registry, listeners, None)
        assert roundtrip(conn) >= 0
        shm = request(registry, 0, shm_api, 1, 0, uint(names[b'wl_shm']), string(b'wl_shm'), uint(1), ptr())
        assert shm and roundtrip(conn) >= 0
        yield shm, lambda: roundtrip(conn)
        destroy = bind(client, 'wl_proxy_destroy', None, ptr)
        destroy(shm)
        destroy(registry)
    finally:
        bind(client, 'wl_display_disconnect', None, ptr)(conn)
        bind(server, 'wl_display_terminate', None, ptr)(display)
        worker.join(timeout=5)
        assert not worker.is_alive()
        bind(server, 'wl_display_destroy_clients', None, ptr)(display)
        bind(server, 'wl_display_destroy', None, ptr)(display)


class Image(C.Structure):
    _fields_ = [(n, uint) for n in ('width', 'height', 'xhot', 'yhot', 'delay')]


class Cursor(C.Structure):
    _fields_ = [('count', uint), ('images', C.POINTER(C.POINTER(Image))), ('name', string)]


def check(path, cases):
    os.environ['XCURSOR_PATH'] = str(path)
    lib = C.CDLL('libwayland-cursor.so.0')
    load = bind(lib, 'wl_cursor_theme_load', ptr, string, integer, ptr)
    lookup = bind(lib, 'wl_cursor_theme_get_cursor', C.POINTER(Cursor), ptr, string)
    buffer = bind(lib, 'wl_cursor_image_get_buffer', ptr, C.POINTER(Image))
    frame_at = bind(lib, 'wl_cursor_frame', integer, C.POINTER(Cursor), uint)
    destroy = bind(lib, 'wl_cursor_theme_destroy', None, ptr)
    buffers = lookups = 0
    with shared_memory() as (shm, sync):
        for label, _, states in cases:
            for still in (True, False):
                name = 'Snowberry-' + label + ('-Still' if still else '')
                for n in SIZES:
                    theme = load(name.encode(), n, shm)
                    assert theme, (name, n)
                    try:
                        for key, length, hotspots, ms in states:
                            count = 1 if still else length
                            delay = 0 if still else ms
                            hot = hotspots[n]
                            for alias in [key, *ALIASES.get(key, '').split()]:
                                ptr_cursor = lookup(theme, alias.encode())
                                assert ptr_cursor, (name, alias, n)
                                cursor = ptr_cursor.contents
                                assert cursor.count == count and cursor.name == alias.encode(), (name, alias, n)
                                lookups += 1
                                for i in range(count):
                                    image = cursor.images[i].contents
                                    assert (image.width, image.height, image.xhot, image.yhot, image.delay) == (n, n, *hot, delay)
                                    if not still:
                                        assert frame_at(ptr_cursor, i*delay) == i
                                    if alias == key:
                                        assert buffer(cursor.images[i])
                                        buffers += 1
                                assert frame_at(ptr_cursor, count*delay) == 0
                        assert sync() >= 0
                    finally:
                        destroy(theme)
                    assert sync() >= 0
                print('Checked with libwayland-cursor', name, flush=True)
    print(f'OK Wayland · {lookups:,} shape lookups · {buffers:,} wl_buffers')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Tests require Python assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--windows', type=Path)
    parser.add_argument('--name', default='Custom')
    args = parser.parse_args()
    check(args.folder.resolve(), fixtures(args.windows, args.name))
