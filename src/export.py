"""Pack cursor files from completed render sequences."""
import argparse
import json
from pathlib import Path
from PIL import Image

from theme import FPS, SIZES, catalog, points, select
from formats import cur, ani
from compose import variants
from icons import svg


def build_one(source, output, state, small=None):
    key, count = state["id"], state["frames"]
    frames = []
    for i in range(count):
        with Image.open(source/key/f"{i:03}.png") as image:
            sized = variants(key, i/count, image, [n for n in SIZES if small is None or n>48])
        if small is not None:
            with Image.open(small/key/f"{i:03}.png") as image:
                sized.update(variants(key, i/count, image, [n for n in SIZES if n<=48]))
            sized = {n:sized[n] for n in SIZES}
        frames.append(cur(sized, points(key)))
    (output/'animated'/f'{key}.ani').write_bytes(ani(frames, 60//FPS))
    (output/'static'/f'{key}.cur').write_bytes(frames[0])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--states', nargs='+')
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--small',type=Path,help='Optional second render for 32 and 48 px')
    parser.add_argument('--vectors', type=Path)
    args = parser.parse_args()
    for directory in ('animated', 'static'):
        (args.output/directory).mkdir(parents=True, exist_ok=True)
    (args.output/'catalog.json').write_text(json.dumps(catalog(), ensure_ascii=False, indent=2),
                                            encoding='utf-8')
    for state in select(args.states):
        key = state['id']
        if args.vectors:
            args.vectors.mkdir(parents=True, exist_ok=True)
            (args.vectors/(key+'.svg')).write_text(svg(key), encoding='utf-8')
        if args.resume and all((args.output/d/f'{key}.{ext}').exists()
                               for d, ext in [('static', 'cur'), ('animated', 'ani')]):
            continue
        print('Packing', key, flush=True)
        build_one(args.source, args.output, state,args.small)


if __name__ == '__main__':
    main()
