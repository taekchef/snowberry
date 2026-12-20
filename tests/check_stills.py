"""Check that the 1600 px renders from the saved Blender files match the animations."""
from argparse import ArgumentParser
from pathlib import Path
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from stills import STILLS
from theme import STATES


def compare(still, sequence, number):
    """Match antialiased alpha and premultiplied colour at source frame size."""
    with Image.open(sequence/f'{number:03}.png') as src, Image.open(still) as image:
        if image.size != (1600,1600) or image.mode != 'RGBA':
            raise ValueError(f'{still.name}: expected 1600 px RGBA')
        alpha = image.getchannel('A')
        if alpha.getextrema() != (0,255):
            raise ValueError(f'{still.name}: invalid alpha')
        left, top, right, bottom = alpha.getbbox()
        if min(left, top, image.width-right, image.height-bottom) == 0:
            raise ValueError(f'{still.name}: clipped silhouette')
        target = np.asarray(image.convert('RGBa').resize(src.size, Image.Resampling.LANCZOS), np.float32)
    mask = target[:,:,3] >= 128
    matches = []
    for path in sorted(sequence.glob('*.png')):
        with Image.open(path) as frame:
            raster = np.asarray(frame.convert('RGBa'), np.float32)
        other = raster[:,:,3] >= 128
        union = mask | other
        overlap = (mask & other).sum() / union.sum()
        rgb_error = np.abs(target[:,:,:3]-raster[:,:,:3])[union].mean()
        matches.append((overlap, rgb_error, int(path.stem)))
    current = next(row for row in matches if row[2] == number)
    overlap, error, _ = current
    best = max(matches, key=lambda row: row[0])
    print(f'{still.name}  frame {number+1}  IoU {overlap:.5f}  mean RGB error {error:.2f}/255')
    if overlap < .998 or error > 6 or overlap < best[0]:
        raise ValueError(f'{still.name}: expected frame {number+1}, closest outline is {best[2]+1}')


def check(cache, dist):
    system = {state['id'] for state in STATES}
    for name, look, clip, number in STILLS:
        group = 'finished' if clip in system else 'reactions'
        compare(dist/(name+'.png'), cache/look/group/clip, number)


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--cache', type=Path, default=ROOT/'build')
    cli.add_argument('--dist', type=Path, default=ROOT/'dist')
    args = cli.parse_args()
    check(args.cache, args.dist)
