"""Snowberry's five-outfit lineup and companion samples for the README.

Build portraits and motion frames first.
    python src/looks.py --cache build --out docs/looks.png
    python src/looks.py --cache build --mobile --out docs/looks-mobile.png

Uses the same camera for every outfit. The mobile layout keeps the pairs
at the same ratio and doubles their size so the tools stay legible.
"""
from argparse import ArgumentParser, RawDescriptionHelpFormatter
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageOps

from compose import companion, shrink
from pointer import hotspot, raster
from showcase import brand, center, font, gingham, put, scallop, shadow, sparkle, write
from theme import LABELS, OUTFITS, ROOT, STATES

PAPER = '#fffbf3'
# Outfit icon, label colour, system tool, companion animation and frame.
LOOKS = {
    'berry':  ('berry-hat.svg',  '#c72f4d', 'arrow',    'joy',    9),
    'daisy':  ('daisy-coat.svg', '#a73439', 'link',     'link',  16),
    'sailor': ('sailor.svg',     '#29669e', 'move',     'move',   4),
    'honey':  ('honey.svg',      '#985813', 'text',     'text',  19),
    'lilac':  ('lilac.svg',      '#844498', 'grabbing', 'tug',    6),
}


def pair(folder, tool, clip, frame, scale):
    kind = 'finished' if any(s['id'] == clip for s in STATES) else 'reactions'
    with Image.open(folder/kind/clip/f'{frame:03}.png') as image:
        sticker = companion(image, edge=256, ratio=.936, cx=.5, cy=.5)
    # Use the real 32 px hotspot, 64 px character canvas and 8 px gap.
    # A hanging pose sits directly below the grasping hand.
    sheet = Image.new('RGBA', (112*scale, 120*scale))
    left, top = (0, 50) if clip == 'tug' else (40, 40)
    sheet.alpha_composite(shrink(sticker, 64*scale), (left*scale, top*scale))
    pointer = shrink(raster(tool, 0, True), 32*scale, tiny=True)
    hx, hy = hotspot(tool, 32)
    sheet.alpha_composite(pointer, ((32-hx)*scale, (32-hy)*scale))
    return sheet.crop(sheet.getbbox())


def shelf(card, cache, outfits, cy, mobile):
    step, edge, size, scale = (350, 390, 41, 2) if mobile else (304, 382, 37, 1)
    label_y = cy + (236 if mobile else 245)
    for i, key in enumerate(outfits):
        x = round(card.width/2 + (i-(len(outfits)-1)/2)*step)
        folder = cache/key
        icon, color, tool, clip, frame = LOOKS[key]
        with Image.open(folder/'portrait/portrait.png') as portrait:
            shadow(card, (x, cy), edge, 'spin', 0, folder=folder)
            center(card, shrink(portrait, edge), (x, cy))
        width = font(size).getlength(LABELS[key])
        put(card, icon, 54, (x-width/2-8, label_y))
        write(card, (x+34, label_y-2), LABELS[key], size, color)
        sample = pair(folder, tool, clip, frame, scale)
        sample_y = label_y + (38+sample.height//2 if mobile else 84)
        center(card, sample, (x, sample_y))


def paint(cache, out, mobile=False):
    if set(LOOKS) != set(OUTFITS):
        raise ValueError('The fitting sheet needs a sample for each outfit in art/outfits.json')
    w, h = (1080, 1440) if mobile else (1600, 750)
    card = gingham(w, h, '#ffd3dd', '#fff3d5', 35)
    if mobile:
        # A second scalloped shelf gives all five names room to breathe.
        mask = Image.new('L', (w, 293))
        scallop(mask, 24, 24, 255)
        card.paste(PAPER, (0, 451, w, 451+mask.height), ImageChops.darker(mask, ImageOps.flip(mask)))
        scallop(card, 1108, 24, PAPER)
        shelf(card, cache, OUTFITS[:2], 293, True)
        shelf(card, cache, OUTFITS[2:], 913, True)
    else:
        scallop(card, 493, 25, PAPER)
        shelf(card, cache, OUTFITS, 298, False)
    cx = w//2
    brand(card, cx-278, 76, 201)
    d = ImageDraw.Draw(card)
    d.line((cx+10, 54, cx+10, 103), fill='#e8a69d', width=4)
    write(card, (cx+164, 76), '雪美的衣橱', 46, '#963d42')
    for x, y, r, color in [(112, 74, 19, '#fff8ea'), (145, 61, 10, '#fff5c1'),
                            (w-110, 54, 15, '#ffedb7'), (w-148, 77, 10, '#fff8ea')]:
        sparkle(card, x, y, r, color)
    rim = 50
    d.line((rim, h-62, w-rim, h-62), fill='#edccbc', width=3)
    size = 29 if mobile else 25
    write(card, (rim, h-34), 'taekchef.github.io/snowberry', size, '#795349', anchor='lm')
    write(card, (w-rim, h-34), '非官方同人作品', size, '#795349', anchor='rm')
    out.parent.mkdir(parents=True, exist_ok=True)
    card.save(out, optimize=True)


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__, formatter_class=RawDescriptionHelpFormatter)
    cli.add_argument('--cache', type=Path, default=ROOT/'build',
                     help='Parent of the five outfit folders, each with portrait and motion frames')
    cli.add_argument('--out', type=Path, required=True, help='Destination PNG')
    cli.add_argument('--mobile', action='store_true', help='1080 × 1440, two rows')
    args = cli.parse_args()
    paint(args.cache, args.out, args.mobile)
