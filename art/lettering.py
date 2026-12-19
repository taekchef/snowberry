"""Round-stroke display lettering and the Snowberry signature.

Source strokes are in a 100-unit design grid. No fonts or outlines from
another work are needed by the browser or the release poster.
"""
from pathlib import Path

LETTERS = [
    # stroke paths, angle, baseline shift, relative scale
    ('M20 10 Q54 8 81 9 M50 11 V47 M9 42 Q9 34 10 25 Q50 23 90 24 V40 '
     'M24 35 H34 M25 47 H35 M66 35 H76 M65 47 H74 '
     'M18 61 Q54 58 82 60 L81 92 M22 76 L78 75 M16 92 Q55 90 81 91', -5, 0, .99),
    ('M31 7 L36 15 M69 6 L64 16 M17 22 Q48 20 83 21 M50 24 V50 '
     'M22 37 H79 M11 52 Q49 51 89 51 M14 68 L86 67 M49 53 Q49 82 13 92 '
     'M52 69 Q69 88 88 91', 3, 1, .97),
    ('M28 9 L23 23 M9 25 L43 24 L43 84 L10 85 Z M13 54 L40 53 '
     'M67 8 Q62 25 53 35 M65 24 Q78 22 91 23 Q93 69 88 83 Q86 94 69 88 '
     'M60 48L69 59', -4, 9, .805),
    ('M9 17 Q47 15 91 16 M29 7 L30 25 M71 6 L69 24 M19 35 Q48 33 81 34 '
     'L81 63 L19 64 Z M22 49 L78 48 M50 64 V95 M9 79 L92 78', 3, -2, 1),
    ('M8 15 Q42 14 91 15 M29 6 L30 22 M70 5 L69 22 M28 29 Q22 39 13 46 '
     'M27 35 L85 33 M28 47 Q55 45 79 46 Q79 74 75 89 Q74 96 60 93 '
     'M28 47 L20 80 L87 79 M8 63 L93 62 M49 51 L53 56 M46 69 L50 74', -3, 1, 1),
    ('M8 30 L36 28 M24 9 L24 85 Q23 94 13 88 M7 63 L36 50 '
     'M48 10 L48 31 Q47 42 60 41 L80 40 Q92 40 89 28 M50 27 Q74 22 85 14 '
     'M47 55 L86 54 L86 91 L46 92 Z M50 73 L84 72', 4, 1, .982),
    ('M27 7 Q21 25 9 36 M22 20 L41 19 M15 41 L41 40 M9 60 L42 59 '
     'M27 41 L26 90 L42 80 M51 43 Q73 42 93 42 M72 9 L71 94', -4, 0, 1),
]
X = [15, 121, 229, 322, 429, 536, 642]
BROWN = '#59362F'
BERRY = '#ef4158'


def headline():
    layers = []
    for fill, width, extra_y in [('#efb39f', 21.4, 5.2), ('#fffefa', 21.7, 0), (None, 10., 0)]:
        for i, (d, angle, dy, scale) in enumerate(LETTERS):
            color = fill or (BROWN if i < 3 else BERRY)
            w = width-(1.69 if i == 4 else .0)
            if not fill and i in (1, 2, 6):
                w += .53
            layers.append(f'<path d="{d}" stroke="{color}" stroke-width="{w}" '
                          f'transform="translate({X[i]} {32+dy+extra_y}) scale({scale}) rotate({angle} 50 50)"/>')
    leaves = '''<path fill="#65b369" d="M477 31Q456 32 449 9 Q473 4 477 31Z"/>
      <path fill="#429760" d="M477 31Q483 6 509 7 Q505 30 477 31Z"/>'''
    # A white keyline ties the leaves to the cream outline.
    layers.append('<g stroke="#fffefa" stroke-width="8">'+leaves+'</g>'+leaves)
    return ('''<svg xmlns="http://www.w3.org/2000/svg" width="761" height="147" viewBox="0 0 761 147"
       fill="none" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="雪美的草莓指针">'''
            +''.join(layers)+'</svg>')


def signature():
    paths = [
        (3, 'M24 11 C21 3 5 5 4 14 C3 23 26 18 25 29 C24 38 7 39 3 31'),
        (34, 'M4 16 V36 M4 25 Q5 14 14 15 Q21 15 21 24 V36'),
        (61, 'M13 15 C26 15 26 36 13 36 C0 36 0 15 13 15Z'),
        (89, 'M3 16 L8 34 Q9 38 12 34 L17 22 L21 34 Q23 38 25 34 L31 16'),
        (125, 'M4 6 V36 M4 25 C6 11 23 11 23 25 C23 40 6 38 4 27'),
        (153, 'M4 25 H21 C21 10 2 12 3 26 Q4 40 20 34'),
        (180, 'M4 16 V36 M4 26 Q5 15 15 15'),
        (200, 'M4 16 V36 M4 26 Q5 15 15 15'),
        (219, 'M3 16 L13 35 M22 16 L12 39 Q9 47 3 45'),
    ]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="250" height="54" viewBox="0 0 250 54"',
           ' stroke="#58372f" stroke-width="7.08" fill="none" stroke-linecap="round"',
           ' stroke-linejoin="round" role="img" aria-label="Snowberry">']
    for offset, d in paths:
        out.append(f'<path transform="translate({offset} 1)" d="{d}"/>')
    return ''.join(out)+'</svg>'


if __name__ == '__main__':
    web = Path(__file__).resolve().parents[1]/'web'
    web.mkdir(exist_ok=True)
    (web/'title.svg').write_text(headline(), encoding='utf-8')
    (web/'logo.svg').write_text(signature(), encoding='utf-8')
