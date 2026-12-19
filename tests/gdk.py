"""Independent OS loader smoke test on Linux. Requires libgdk-pixbuf and ANI."""
from ctypes import (CDLL, Structure, c_long, c_int, c_char_p, c_void_p,
                    POINTER, byref, string_at)
from hashlib import sha256
import json
from pathlib import Path
import sys


class TimeVal(Structure):
    _fields_ = [('seconds',c_long), ('useconds',c_long)]


lib = CDLL("libgdk_pixbuf-2.0.so.0")
gobject = CDLL("libgobject-2.0.so.0")


def bind(name, result, *arguments):
    f = getattr(lib, 'gdk_pixbuf_'+name)
    f.restype = result
    f.argtypes = arguments
    return f


P, I = c_void_p, c_int
load = bind('animation_new_from_file', P, c_char_p, P)
still = bind('animation_is_static_image', I, P)
iterator = bind('animation_get_iter', P, P, POINTER(TimeVal))
delay = bind('animation_iter_get_delay_time', I, P)
advance = bind('animation_iter_advance', I, P, POINTER(TimeVal))
frame = bind('animation_iter_get_pixbuf', P, P)
height = bind('get_height', I, P)
width = bind('get_width', I, P)
pixels = bind('get_pixels', P, P)
stride = bind('get_rowstride', I, P)
channels = bind('get_n_channels', I, P)
release = gobject.g_object_unref
release.argtypes = [P]
release.restype = None


def check(path, n, ms, sizes):
    reference = load(bytes(path), None)
    if not reference:
        raise ValueError(f'GdkPixbuf cannot load {path}')
    assert bool(still(reference)) == (n == 1)
    stamp = TimeVal(120,0)
    it = iterator(reference,byref(stamp))
    assert delay(it) == (ms if n>1 else -1)
    digests = []
    for i in range(n+1):
        if i:
            usec = (i*ms+1)*1000
            stamp.seconds, stamp.useconds = 120+usec//1000000, usec%1000000
            advance(it,byref(stamp))
        pic = frame(it)
        assert width(pic) == height(pic) and width(pic) in sizes
        assert channels(pic) == 4
        length = stride(pic)*(height(pic)-1)+width(pic)*channels(pic)
        digests.append(sha256(string_at(pixels(pic), length)).digest())
    release(it)
    release(reference)
    assert digests[-1] == digests[0], (path,'not looping')
    assert len(set(digests)) >= n*.9, (path, 'frames did not advance')
    return digests[0]


if __name__ == '__main__':
    root = Path(sys.argv[1])
    meta = json.loads((root/'catalog.json').read_text(encoding='utf-8'))
    total = 0
    for state in meta['states']:
        k = state['id']
        a = root/'animated'/(k+'.ani')
        if not a.exists() and '--partial' in sys.argv:
            continue
        first = check(a,state['frames'],1000//meta['fps'],meta['sizes'])
        static = check(root/'static'/(k+'.cur'),1,0,meta['sizes'])
        assert first == static, k
        total += 1
    print(f"GdkPixbuf decoded {total} ANI loops and {total} CUR images. First frames match.")
