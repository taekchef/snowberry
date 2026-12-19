"""Standalone strawberry tools to pair with a reactive companion.

No character is drawn here. The cursor itself is controlled by the OS at all
times, so the floating companion may ease into a stop without delaying a click.
"""
from argparse import ArgumentParser
from io import BytesIO
import json
from pathlib import Path

from PIL import Image
import resvg_py

from compose import shrink
from formats import ani, cur
from icons import TOOL_POINTS, svg
from package_windows import archive, finish
from theme import catalog, ROOT, SIZES

ORIGIN = -2
SIDE = 59
MOVING = {'wait','progress'}


def hotspot(key, size):
    return tuple(int((v-ORIGIN)*size/SIDE) for v in TOOL_POINTS[key])


def vector(key, phase=0., compact=False):
    box = f'viewBox="{ORIGIN} {ORIGIN} {SIDE} {SIDE}"'
    return svg(key, phase, compact, isolated=True).replace('viewBox="0 0 100 100"', box)


def raster(key, phase, compact):
    data = resvg_py.svg_to_bytes(svg_string=vector(key, phase, compact),
                                 width=384, height=384, skip_system_fonts=True)
    with Image.open(BytesIO(data)) as src:
        return src.convert('RGBA')


def frame(key, phase):
    images = {}
    for compact in (True, False):
        high = raster(key, phase, compact)
        for n in SIZES:
            if (n<=48) == compact:
                images[n] = shrink(high, n, tiny=compact)
    return cur(images, {n: hotspot(key, n) for n in SIZES})


def build(dest):
    for name in ('animated','static'):
        (dest/name).mkdir(parents=True, exist_ok=True)
    info = catalog()
    # Solo tools use their own 59-unit viewBox. The paired layout's 100-unit
    # anchors are not valid here. Store only the per-resolution hotspots.
    info.pop('anchors')
    info['variant'] = 'pointer'
    for state in info['states']:
        key = state['id']
        # Both shapes repeat after half a turn. Store only that period.
        count = 20 if key in MOVING else 2
        state['frames'] = count
        state['hotspots'] = {str(n): hotspot(key,n) for n in SIZES}
        state['action'] = state['name']
        state.pop('cue', None)
        first = frame(key, 0.)
        # Match the animated/static scheme layout even for a stationary tool.
        frames = ([first] + [frame(key, i/(2*count)) for i in range(1, count)]
                  if key in MOVING else [first]*count)
        (dest/'static'/(key+'.cur')).write_bytes(first)
        (dest/'animated'/(key+'.ani')).write_bytes(ani(frames))
    (dest/'catalog.json').write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding='utf-8')
    finish(dest, 'Strawberry', '草莓工具',
           '此套指针只有工具图标，可与桌面跟随程序搭配使用。\n'+
           (ROOT/'LICENSE').read_text(encoding='utf-8'), icons_only=True)


if __name__=='__main__':
    parser = ArgumentParser()
    parser.add_argument('--windows', type=Path, default=ROOT/'build/pointer')
    parser.add_argument('--out', type=Path, default=ROOT/'dist/Snowberry-Pointers-Windows.zip')
    opts = parser.parse_args()
    build(opts.windows)
    archive(opts.windows, opts.out, 'Snowberry-Strawberry/')
    print(opts.out)
