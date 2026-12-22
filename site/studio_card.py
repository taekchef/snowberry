"""The studio's social preview, with the same wardrobe icons as the viewer."""
from io import BytesIO
import sys

from PIL import Image, ImageDraw
import resvg_py

from theme import ROOT
from compose import shrink
from model_view import WARDROBE_ICONS
from showcase import brand, center, gingham, put, scallop, shadow, sparkle

sys.path.insert(0, str(ROOT/'art'))
from lettering import LETTERS, BERRY, BROWN, X


def title():
    """Stack the shared 雪美的 strokes over new lettering for 3D 工坊."""
    lines = [(X[i]+33, 16, *glyph, BROWN) for i, glyph in enumerate(LETTERS[:3])]
    lines += [
        (0, 134, 'M19 25 C24 7 71 6 69 31 Q68 48 40 48 '
                 'C88 47 77 90 44 90 Q23 91 14 75', -5, 2, 1, BERRY),
        (83, 134, 'M14 87 V13 C94 2 100 99 14 87 Z', 3, 1, 1, BERRY),
        (178, 132, 'M16 16 Q45 15 84 16 M50 18 V84 M8 85 Q56 83 92 84', -3, 0, 1, BERRY),
        (286, 132, 'M8 35 L38 34 M24 10 L24 74 M7 81 L40 69 '
                   'M59 8 L66 19 M42 30 Q66 28 93 28 M60 32 Q60 74 39 91 '
                   'M60 48 L85 48 Q85 81 79 89 Q77 93 63 89', 3, 0, 1, BERRY)
    ]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="395" height="253" '
             'viewBox="0 0 395 253" fill="none" stroke-linecap="round" stroke-linejoin="round">']
    for ink, width, base in [('#da9b82', 23, 5), ('#fffefa', 23, 0), (None, 11, 0)]:
        for x, y, path, angle, shift, scale, color in lines:
            parts.append(f'<path d="{path}" stroke="{ink or color}" stroke-width="{width}" '
                         f'transform="translate({x} {y+base+shift}) scale({scale}) rotate({angle} 50 50)"/>')
    return ''.join(parts)+'</svg>'


def vector(svg, width):
    data = resvg_py.svg_to_bytes(svg_string=svg, width=width, skip_system_fonts=True)
    with Image.open(BytesIO(data)) as image:
        return image.convert('RGBA')


def paint(cache, dest):
    card = gingham(1200, 630, '#abe6d5', '#fff0ce', 37)
    draw = ImageDraw.Draw(card)
    draw.ellipse((586, 31, 1146, 591), '#fff7e5')
    for angle in range(0, 360, 4):
        draw.arc((601, 46, 1131, 576), angle, angle+2, '#ffdab9', 3)
    scallop(card, 613, 26)
    brand(card, 118, 112, 216)
    label = vector(title(), 480).rotate(3, resample=Image.Resampling.BICUBIC, expand=True)
    center(card, label, (306, 332))
    for index, icon in enumerate(WARDROBE_ICONS):
        put(card, icon, 59, (151+76*index, 533-3*index), 5 if index%2==0 else -4)
    for x, y, size, color in [(86, 222, 23, '#fffdfb'), (114, 190, 10, '#ffae64'),
                               (500, 229, 16, '#fff9e7'), (465, 191, 9, '#f58a98'),
                               (594, 106, 17, '#ffb428'), (562, 143, 10, '#fffdfb'),
                               (1129, 189, 21, '#ffaf2b'), (1143, 228, 9, '#f39480')]:
        sparkle(card, x, y, size, color)
    for look, path, clip, frame, edge, xy in [
            ('daisy', 'finished', 'spin', 44, 515, (974, 291)),
            ('berry', 'reactions', 'joy', 9, 438, (705, 351))]:
        shadow(card, xy, edge, clip, frame, folder=cache/look)
        with Image.open(cache/look/path/clip/f'{frame:03}.png') as image:
            center(card, shrink(image, edge), xy)
    orbit = vector("""<svg xmlns="http://www.w3.org/2000/svg" width="677" height="168"
      viewBox="0 0 677 168" stroke-linecap="round" stroke-linejoin="round" fill="none">
      <path d="M76 13C-90 79 107 126 337 126C573 126 777 69 612 29" stroke="#fffef9" stroke-width="13"/>
      <path d="M76 13C-90 79 107 126 337 126C573 126 777 69 612 29" stroke="#389b76" stroke-width="6"/>
      <path d="M303 103L341 126 303 149" stroke="#fffef9" stroke-width="23"/>
      <path d="M303 103L341 126 303 149" stroke="#389b76" stroke-width="10"/></svg>""", 643)
    center(card, orbit, (841, 529))
    card.save(dest, quality=93, subsampling=0, optimize=True)
