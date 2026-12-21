"""Build local WebP sprite sheets and a file://-safe preview catalog."""
import argparse
import json
import math
import base64
from io import BytesIO
from pathlib import Path
from PIL import Image

from theme import FPS, OUTFITS, catalog, select
from compose import compose, shrink, RESAMPLE
from icons import svg

COLUMNS = 8
CARD = 256
HERO = 480
FRONT = 240
ROTATION = 48
REPRESENTATIVE = {
    'arrow': .031, 'link': .435, 'text': .22, 'precision': .43, 'move': .205, 'wait': .316,
    'unavailable': .366, 'help': .456, 'ns': .474, 'grabbing': .438, 'zoom-in': .502,
    'zoom-out': .44, 'progress': .11, 'pen': .314, 'alternate': .474,
    'person': .432, 'copy': .489, 'alias': .48, 'cell': .166, 'col': .18, 'picker': .27,
    'shiver': 11/48, 'sneeze': .625, 'yawn': .51, 'stretch': .45, 'clap': .52, 'laugh': .49,
    'surprise': .30, 'idea': .62, 'cry': .45, 'pout': .44, 'sigh': .59, 'love': .63,
    'sparkle': .49, 'sweep': 8/48, 'water': 17/48, 'snack': 15/40
}


def atlas(images, edge, path, quality=91):
    sheet = Image.new('RGBA', (edge*COLUMNS, math.ceil(len(images)/COLUMNS)*edge))
    for i, frame in enumerate(images):
        sheet.paste(frame, ((i % COLUMNS)*edge, (i//COLUMNS)*edge))
    sheet.save(path, quality=quality, method=4, lossless=False)


def transparent_loop(frames, path):
    """A separate animated image lets the browser schedule the full grid.

    Keep the UI's high-resolution, scrubbable sheets independent. Download
    links and the play-all view share these transparent 192 px WebPs.
    """
    path.parent.mkdir(parents=True,exist_ok=True)
    down=[shrink(frame,192) for frame in frames]
    down[0].save(path,format='WEBP',save_all=True,append_images=down[1:],
                 duration=1000//FPS,loop=0,background=(0,0,0,0),
                 quality=91,method=4)
    with Image.open(path) as result:
        assert result.n_frames==len(frames),path


def front_sheet(count):
    return Image.new('RGBA',(COLUMNS*FRONT,math.ceil(count/COLUMNS)*FRONT))


def front_frame(sheet,image,i):
    sheet.paste(image.resize((FRONT,FRONT),RESAMPLE),((i%COLUMNS)*FRONT,(i//COLUMNS)*FRONT))


def save_front(sheet,dest,wardrobe,key):
    # A script and data URL keep the canvas readable on opaque file:// origins.
    with BytesIO() as out:
        sheet.save(out,format='WEBP',quality=90,method=4)
        payload=base64.b64encode(out.getvalue()).decode('ascii')
    (dest/'front').mkdir(parents=True,exist_ok=True)
    (dest/'front'/(key+'.js')).write_text(
        f'window.Snowberry.front.add("{wardrobe}/{key}","{payload}");\n',encoding='ascii')


def reaction_front(source,dest,clip,wardrobe):
    """The extra companion actions have no cursor tool of their own."""
    flat=front_sheet(clip['frames'])
    for i in range(clip['frames']):
        with Image.open(source/clip['id']/f'{i:03}.png') as im:
            front_frame(flat,im,i)
    save_front(flat,dest,wardrobe,clip['id'])


def single(source, dest, state, wardrobe=''):
    key = state['id']
    n = state['frames']
    hero, frames = [], []
    if wardrobe:
        flat=front_sheet(n)
    for i in range(n):
        with Image.open(source/key/f'{i:03}.png') as im:
            if key == 'arrow':
                hero.append(im.resize((HERO, HERO), RESAMPLE))
            if wardrobe:
                front_frame(flat,im,i)
            combined = compose(key, i/n, im)
            frames.append(shrink(combined, CARD))
    still = int(n*REPRESENTATIVE.get(key, 0))
    frames[still].save(dest/'stills'/(key+'.png'), optimize=True)
    atlas(frames, CARD, dest/'clips'/(key+'.webp'))
    if wardrobe:
        transparent_loop(frames,dest/'loops'/(key+'.webp'))
        save_front(flat,dest,wardrobe,key)
    if key == 'arrow':
        atlas(hero, HERO, dest/'wave.webp', 94)
        hero[0].save(dest/'hello.webp', quality=95, method=6)


def static_files(dest):
    data = dict(catalog(), columns=COLUMNS, card=CARD, hero=HERO, turn=ROTATION)
    for state in data['states']:
        state['still'] = int(state['frames']*REPRESENTATIVE.get(state['id'], 0))
    dest.mkdir(parents=True, exist_ok=True)
    (dest/'data.js').write_text('window.Snowberry = '+json.dumps(data, ensure_ascii=False,
                                                               separators=(',', ':'))+';\n',
                               encoding='utf-8')
    (dest/'cursor.svg').write_text(svg('arrow', isolated=True).replace('0 0 100 100', '0 0 44 45'),
                                   encoding='utf-8')
    for part in ('stills', 'clips'):
        (dest/part).mkdir(exist_ok=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--garden', type=Path)
    parser.add_argument('--states', nargs='+')
    parser.add_argument('--spin', action='store_true', help='include all three model rotations')
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--common', action='store_true', help='only shared graphics and catalog')
    parser.add_argument('--outfit',choices=OUTFITS,default='')
    args = parser.parse_args()
    dest = args.output
    static_files(dest)
    if args.garden:
        for name in ('stage', 'berry', 'flower'):
            with Image.open(args.garden/(name+'.png')) as image:
                image.save(dest/(name+'.webp'), quality=95, method=6)
    if args.common:
        return
    for state in select(args.states):
        k = state['id']
        if (args.resume and (dest/'clips'/(k+'.webp')).exists()
                and (dest/'stills'/(k+'.png')).exists()
                and (not args.outfit or ((dest/'front'/(k+'.js')).exists()
                     and (dest/'loops'/(k+'.webp')).exists()))
                and (k != 'arrow' or ((dest/'wave.webp').exists() and (dest/'hello.webp').exists()))):
            continue
        print('Rendering sheet', k, flush=True)
        single(args.source, dest, state, args.outfit)
    if args.spin:
        for mode in ('spin','clay','wire'):
            images = []
            for i in range(ROTATION):
                with Image.open(args.source/mode/f'{i:03}.png') as im:
                    images.append(im.resize((HERO, HERO), RESAMPLE))
            atlas(images, HERO, dest/(mode+'.webp'), 95 if mode == 'wire' else 93)


if __name__ == '__main__':
    main()
