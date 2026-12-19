"""Vector symbols in a 100 × 100 logical cursor. All paths are original.

The hotspot is a property of the tool. Moving highlights, sand, blades and
the companion never affect it. No external fonts, links or icon sets.
"""
from functools import lru_cache
from math import cos, sin, tau
from io import BytesIO

from PIL import Image
import resvg_py

INK, WHITE, MILK = '#4E2B2A', '#FFFDF7', '#FFF3CC'
JAM, RED, LIGHT = '#DA2744', '#FA415E', '#FF7789'
GREEN, MINT, GOLD = '#48A35D', '#B4E77D', '#FFCA54'
BERRY = 'url(#berry)'
LEAF = 'url(#mint)'

# The top-left pixel is centred at (0.5, 0.5). Values are in canvas units.
TOOL_POINTS = {
    'arrow': (4.6, 4.6), 'link': (13.3, 5.2), 'text': (22, 28),
    'precision': (24, 28), 'move': (24, 28), 'wait': (24, 28),
    'unavailable': (24, 28), 'help': (4.6, 4.6), 'ew': (24, 28),
    'ns': (24, 28), 'nwse': (24, 28), 'nesw': (24, 28),
    'grab': (22, 27), 'grabbing': (22, 27), 'zoom-in': (18.4, 20.4),
    'zoom-out': (18.4, 20.4), 'progress': (4.6, 4.6), 'pen': (4.7, 46.5),
    'alternate': (23, 6), 'location': (23, 48.6), 'person': (4.6, 4.6),
    'copy': (4.6, 4.6), 'alias': (4.6, 4.6), 'context': (4.6, 4.6),
    'vertical-text': (24, 28), 'cell': (24, 28), 'col': (24, 28),
    'row': (24, 28), 'scroll': (24, 28), 'no-drop': (22, 27),
    'picker': (4.9, 47), 'erase': (5, 39),
}


def original_position(name):
    """Map the vector's coordinates into the left side of the cursor."""
    # The pointer's tip must clear her hand even as she waves at the user.
    if name == 'arrow':
        return 1.033, .23, 16.1
    if name in ('progress', 'person', 'copy', 'context', 'alias', 'help'):
        return .858, .65, 17.5 if name == 'progress' else 21.5
    if name in ('text','ns','link','alternate'):
        return 1.075, .7, 18.2
    if name in ('location','precision','zoom-in','zoom-out','col'):
        return .9, .978, 19.45
    if name in ('ew', 'nwse', 'nesw', 'unavailable', 'wait', 'move', 'scroll'):
        return .931, .607, 19.15
    return .978, .622, 19.8


def position(name):
    """Keep the tip fixed while clearing the widest pose of both outfits."""
    scale, x, y = original_position(name)
    factor = {
        'link': .96, 'wait': .96, 'ns': .94, 'zoom-in': .98,
        'zoom-out': .98, 'progress': .96, 'pen': .90, 'alternate': .88,
        'alias': .94, 'picker': .90, 'erase': .92,
    }.get(name, 1.)
    u, v = TOOL_POINTS[name]
    delta = scale*(1.-factor)
    return scale*factor, x+delta*u, y+delta*v


def anchor(name):
    s, x, y = position(name)
    u, v = TOOL_POINTS[name]
    return round(x+u*s, 5), round(y+v*s, 5)


ANCHOR = {name:anchor(name) for name in TOOL_POINTS}


def hotspot(name, size):
    x, y = ANCHOR[name]
    return int(x*size/100), int(y*size/100)


def path(d, fill='none', stroke='none', width=0):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def dot(x, y, r, fill=WHITE, stroke='none', width=0):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def line(d, color=INK, w=2):
    return path(d, 'none', color, w)


def group(body, transform):
    return f'<g transform="{transform}">{body}</g>'


def pip(x, y, angle=0, color=MILK):
    return group(f'<ellipse rx="1.42" ry="2.02" fill="{color}"/>',
                 f'translate({x} {y}) rotate({angle})')


def flower(x, y, size):
    petals = ''.join(group(dot(0, -2.23, 1.62, WHITE), f'rotate({i*72})') for i in range(5))
    return group(petals+dot(0, 0, 1.53, GOLD), f'translate({x} {y}) scale({size})')


def star(x, y, s):
    return group(path('M0 -4 Q.7 -.7 4 0 Q.7 .7 0 4 Q-.7 .7 -4 0 Q-.7 -.7 0 -4Z',
                      WHITE), f'translate({x} {y}) scale({s})')


class Symbol:
    def __init__(self, compact=False, phase=0, *, isolated=False):
        self.thick = 2.98 if compact else 1.97
        self.halo = 4.19 if compact else 3.06
        self.small = compact
        # The combined cursor gives the tool less than half a canvas. The
        # separate strawberry pointer has its own full-size optical design.
        self.paired_small = compact and not isolated
        self.phase = phase
        self.detail = 2.37 if compact else 1.84

    def shape(self, d, fill=BERRY, weight=None, halo=True):
        w = weight or self.thick
        outline = line(d, WHITE, w+self.halo) if halo else ''
        return outline+path(d, fill, INK, w)

    def disc(self, x, y, r, fill=MILK, weight=None):
        w = weight or self.thick
        return dot(x, y, r, WHITE, WHITE, w+self.halo) + dot(x, y, r, fill, INK, w)

    def arrow(self, plain=False):
        # A full berry silhouette. The fruit itself points at the hotspot.
        d = ('M4.7 4.7 Q19.3 5.9 29.6 12.1 C40.2 18.7 38.5 26.3 31.6 32.8 '
             'C24.2 39.9 15.4 39.1 10.4 28.8 Q5.8 19.7 4.7 4.7 Z')
        if self.paired_small:
            # Inset only the outer white highlight by 0.2 design units.
            # Leave the colored edge and hotspot exactly where they were.
            white_tip = d.replace('4.7 4.7', '4.9 4.7')
            out = line(white_tip, WHITE, self.thick+self.halo)+self.shape(d, halo=False)
        else:
            out = self.shape(d)
        if not self.small:
            out += line('M10.2 10 Q15 10.2 19.1 12.1', '#FFAFB5', 1.82)
        seeds = pip(14.2, 17.75, -41)+pip(23.75, 18.9, -41)+pip(16.75, 26.61, -41)
        out += group(seeds, 'translate(-3.1 -3.8) scale(1.2)') if self.small else seeds
        if not plain:
            d = ('M23.2 32.6 Q25 26.7 31.7 26.6 Q34.3 21.1 40.5 23.3 '
                 'Q40.7 28.1 36.2 30.8 Q40 34 37.2 38.2 Q33 39.1 30.1 35.4 '
                 'Q29.1 40.4 24.4 41.6 Q21.6 37.7 23.2 32.6 Z')
            out += self.shape(d, LEAF, self.thick*.9, False)
            if not self.small:
                out += line('M27.1 36.4 Q27.5 32.3 30.1 31 M35.2 27.4L37.5 25.9', GREEN, 1.56)
        return out

    def pointing(self):
        d = ('M9.2 24 V10 Q9.2 5.9 13.3 5.9 Q17.5 5.9 17.5 10 V18.4 '
             'Q21.6 14.8 25 18 Q28.8 15.9 32.1 19.2 Q39.4 17.3 39.8 25 '
             'V29.1 Q39.2 34.6 34.3 40 H16 Q10.1 35.4 5.2 28.1 Q2.6 23.4 6.1 21.9 '
             'Q7.45 21.3 9.2 24Z')
        out = self.shape(d)+line('M17.5 18V23 M25 18V23 M32 19V24', INK, self.detail)
        out += line('M12.9 10V14', '#FFB8BD', 1.7)
        out += self.cuff()
        if not self.small:
            out += pip(18.8, 28.8, -16)+pip(25, 32.7, 0)+pip(30.6, 28.9, 16)
        return self.cuff(True)+out

    def cuff(self, outer=False):
        return self.shape('M16 38H34 Q38 38 38 42 Q38 46 34 46H16Q12 46 12 42Q12 38 16 38Z',
                          LEAF, self.thick*.94, outer)

    def hands(self, closed):
        if closed:
            d = ('M7 25V18Q7 13 11.3 13Q13 13 14.5 15 Q16 10 21.3 13Q25.4 9 29.3 14 '
                 'Q34.9 10.8 37 16L39 25Q41 31 34 40H16L6.5 32Q2.4 28.7 5.2 25.8Q6 25.1 7 25Z')
            inner = 'M7 25Q9 22.3 13 23.2L20.5 26Q23.6 28 20.1 31L13.7 30.1 M14.5 15L14.9 20.2 M21.3 13V20 M29.3 14L29.9 20.7'
        else:
            d = ('M7.9 25.7L5.9 15Q5.2 10.7 8.9 9.8Q12.7 8.9 13.8 13.3L15.6 19 '
                 'L15.1 9Q15.1 5.2 19 5.2Q22.8 5.2 22.8 9V17.4L24 9.2Q25.1 5.6 28.8 6.6'
                 'Q32 7.4 31 12.2L30.4 20.7L33.4 15.1Q35.6 11.6 39 13.6'
                 'Q41.5 15.2 40.7 18.5L38.5 31Q37 36 33.9 40H16Q9.3 34.7 4.6 29Q2.1 24 7.9 25.7Z')
            inner = 'M8 26L12.2 29.5'
        return self.cuff(True)+self.shape(d)+line(inner, INK, self.detail)+self.cuff()

    def resize(self, name):
        angle = {'ew': 0, 'ns': 90, 'nwse': 45, 'nesw': -45}[name]
        blade = self.shape('M4.5 28 Q4.5 26.8 6.1 25 L12.4 19.2 Q16.7 15.3 18.5 20 '
                           'Q21.5 27.1 18.8 35 Q16.7 40.1 12.2 36.1 L6.1 30.2 Q4.5 29 4.5 28Z')
        if not self.small:
            blade += line('M10.4 26.1L13 23.3', '#FFBDC1', 1.64)
        inner = self.shape('M13 24.8H35V31.2H13Z', LEAF)
        inner += blade+group(blade, 'rotate(180 24 28)')
        return group(inner, f'rotate({angle} 24 28)')

    def zoom(self, minus):
        d = 'M24.8 30.2L30.1 25.1L43.3 39.4 Q45.7 42 41.4 45.6Q39.1 47.7 36.7 45.3Z'
        out = self.shape(d, LEAF)
        out += self.disc(18.4, 20.4, 14.15, BERRY)
        out += dot(18.4, 20.4, 10.25, WHITE)
        out += line('M12.6 20.4H24.1'+('' if minus else 'M18.4 14.6V26.2'), INK, 3.7)
        if not self.small:
            out += line('M33 36L37 32.3', GREEN, 1.66)
            out += star(8.9, 12.6, .67)
        return out

    def ibeam(self, vertical=False):
        d = ('M10.3 8.2 Q17.2 6.5 22 10.9 Q26.8 6.5 33.7 8.2 Q38.4 11.4 33.7 14.6 '
             'Q26 13.5 25.6 18 V38 Q26 42.6 33.7 41.4 Q38.4 44.6 33.7 47.8 '
             'Q26.8 49.5 22 45.1 Q17.2 49.5 10.3 47.8 Q5.6 44.6 10.3 41.4 '
             'Q18 42.5 18.4 38 V18 Q18 13.5 10.3 14.6 Q5.6 11.4 10.3 8.2 Z')
        out = self.shape(d)
        out += self.shape('M19.1 15.6 Q22 14 24.9 15.6 V40.1 Q22 41.3 19.1 40.1Z', LEAF, self.detail, False)
        if not self.small:
            out += line('M20.9 18.3V30', '#F0FFB8', 1.04)
        return group(out, 'translate(24 28) scale(.945) rotate(90) translate(-22 -28)') if vertical else out

    def target(self, mode):
        if mode == 'cell':
            d = 'M20 9H28V24H43V32H28V47H20V32H5V24H20Z'
            return self.shape(d)+dot(24, 28, 2.38, MILK)
        if mode == 'move':
            d = ('M24 7.4L32.4 16H27.4V24.6H36V19.6L44.55 28L36 36.4V31.4H27.4V40H32.4L24 48.6'
                 'L15.6 40H20.6V31.4H12V36.4L3.45 28L12 19.6V24.6H20.6V16H15.6Z')
            return self.shape(d, weight=self.thick*.912)+self.disc(24, 28, 4.32, LEAF, self.detail)
        # Open centre keeps the target visible.
        if mode == 'scroll':
            one = self.shape('M24 7.4L31.6 18.3H16.4Z')
            center = self.disc(24, 28, 3.6, LEAF)
        else:
            one = self.shape('M20.9 10A3.1 3.1 0 0 1 27.1 10V19.5Q24 22.7 20.9 19.5Z')
            center = dot(24, 28, 2.2 if self.paired_small else 1.61, INK, WHITE, .81)
        return ''.join(group(one, f'rotate({a} 24 28)') for a in (0, 90, 180, 270))+center

    def columns(self, row=False):
        parts = [self.shape('M20.6 9H27.4V47H20.6Z', LEAF)]
        arrow = self.shape('M4.2 28 L15.4 18.3V37.7Z')
        parts.extend([arrow, group(arrow, 'rotate(180 24 28)')])
        return group(''.join(parts), 'rotate(90 24 28)' if row else 'rotate(0)')

    def forbidden(self):
        out = dot(24, 28, 17.5, 'none', WHITE, 14)
        out += dot(24, 28, 17.5, 'none', INK, 8+self.thick)
        out += line('M11.85 15.85L36.15 40.15', INK, 8+self.thick)
        out += dot(24, 28, 17.5, 'none', RED, 8-self.thick)
        return out+line('M11.85 15.85L36.15 40.15', RED, 8-self.thick)

    def hourglass(self):
        # Half-turn once per half loop. The narrow throat stays fixed.
        t = self.phase*2 % 1
        spin = max(0., (t-.76)/.24)
        progress = min(1, t/.76)
        angle = 180*(.5-.5*cos(spin*3.14159265))
        d = ('M9 10H37Q36 22 26.7 28 Q36 34 37 46H9 Q10 34 19.3 28 Q10 22 9 10Z')
        out = self.shape(d, '#FFF6DF')
        w = 9.2*(1-progress)**.5
        out += path(f'M{23-w} {25-w}H{23+w}L23 26Z', RED)
        out += path(f'M13.4 42.3L23 {42-10*progress}L32.6 42.3Z', RED)
        if t < .75:
            out += dot(23, 28+9*(t*6 % 1), 1.56, RED)
        cap = self.shape('M10 6H36 Q41.7 6 40.2 12 Q39 14 36 14H10Q5 14 5.9 8Q6.9 6 10 6Z',
                         LEAF, self.thick*.96, False)
        out += cap+group(cap, 'rotate(180 23 28)')
        background = self.shape('M10 6H36 Q41.7 6 40.2 12 Q39 14 36 14H10Q5 14 5.9 8Q6.9 6 10 6Z',
                                LEAF, self.thick*.96)
        out = background+group(background, 'rotate(180 23 28)')+out
        return group(out, f'translate(24 28) scale(.775) rotate({angle}) translate(-23 -28)')

    def pin(self):
        d = 'M23 48.6Q6.1 30.4 6.1 21.6A16.9 16.9 0 1 1 39.9 21.6 Q39.9 30.4 23 48.6Z'
        out = self.shape(d)
        out += dot(23, 21.6, 7.15, MILK, INK, self.detail)
        out += self.shape('M23 10Q16.7 11.3 15.5 5.3Q20.2 3.7 23 7.4Q26.8 2.8 31.3 5.5Q30.7 11 23 10Z',
                          LEAF, self.detail, False)
        return out

    def badge(self, name):
        if name == 'progress':
            out = self.disc(33, 34, 12, MILK)
            rotor = ''.join(group(path('M33 34Q21 33 27 26Q32 23 33 34Z', color),
                                   f'rotate({90*i} 33 34)')
                            for i, color in enumerate([RED, GREEN, RED, GREEN]))
            return out+group(rotor, f'rotate({360*self.phase} 33 34)')+dot(33, 34, 2.5, GOLD)
        if name == 'no-drop':
            return group(self.forbidden(), 'translate(17 22) scale(.59)')
        if name == 'help':
            out = self.disc(32.9, 34, 12.4)
            out += line('M28.6 30.6Q28.6 26.1 33.2 26.1 Q37.8 26.1 37.8 30Q37.8 32.1 35 33.6'
                        'Q32.6 34.6 32.6 36.3', INK, 3.42)
            return out+dot(32.6, 41, 1.99, INK)
        if name == 'person':
            out = self.disc(32.7, 33.7, 12.4)
            return out+dot(32.7, 30.6, 4.46, INK)+path(
                'M24.8 40Q26.2 34.4 32.7 34.4Q39.2 34.4 40.6 40Q32.9 46.4 24.8 40Z', INK)
        out = self.shape('M25 22.7H40Q44.9 22.7 44.9 27.6V41Q44.9 46 40 46H25Q20.2 46 20.2 41V27.6Q20.2 22.7 25 22.7Z', MILK)
        if name == 'copy':
            return out + line('M26 34.4H39M32.5 27.9V40.9', GREEN, 4.02)
        if name == 'alias':
            return out+path('M25 41 Q24 31 34 30 V26L41 33L34 39.6V35Q28.2 34 25 41Z', INK)
        if name == 'context':
            return out+line('M26 29H39 M26 34.4H39 M26 39.8H39', INK, 2.72)
        raise ValueError(name)

    def pen(self):
        out = self.shape('M4.7 46.5L8.9 31.2L33 7.4Q36 4.4 39.1 7.4L43 11.1Q46.2 14.4 43.1 17.5L19 41.5Z', MILK)
        out += self.shape('M9 31.2L33 7.4Q36 4.4 39.1 7.4L43 11.1Q46.2 14.4 43.1 17.5L19 41.6Z',
                          BERRY, self.detail, False)
        out += path('M5 46L7.3 38L12.7 43.5Z', INK)
        out += self.shape('M29.3 11L33 7.4Q36 4.4 39.1 7.4L43 11.1Q46.2 14.4 43.1 17.5L39.5 21Z',
                          LEAF, self.detail, False)
        return out+line('M14.9 30.7L27.9 17.7', '#FFB5BF', 2.24)

    def tools(self, name):
        if name == 'picker':
            out = self.shape('M5 47 L8.8 36.4L26 18.2L34 26.2L16.5 43Z', MILK)
            out += path('M8 44L11 36.3L22.9 24.4L27.4 28.8L15.9 40.5Z', RED)
            out += self.shape('M25.3 15.3L31.2 8.6Q36.6 3.5 42 9Q47.3 14.5 42 19.9 L36.1 25.9'
                              'Q39 30.1 35.5 32.1L19.4 15.9Q21.3 12.4 25.3 15.3Z',
                              LEAF, self.thick, True)
            return out+line('M33 13.1L35.4 11', WHITE, 2.45)
        if name == 'erase':
            out = self.shape('M5 39L5.6 34.7L28 11.7 Q30.8 8.9 34.3 12.1L43 20.7'
                             'Q45.8 23.7 43 26.7L23.1 46.5H12.4Z', '#FF9CB0')
            out += self.shape('M16 24L28 11.7 Q30.8 8.9 34.3 12.1L43 20.7'
                              'Q45.8 23.7 43 26.7L31.2 38.6Z', LEAF, self.detail, False)
            if not self.small:
                out += flower(30.4, 24.3, 1.22)
            return out
        if name == 'alternate':
            out = self.shape('M23 6L42 26Q43.6 28.4 40 28.4H30.2V46.2H15.8V28.4H6Q2.4 28.4 4 26Z')
            out += self.shape('M15.8 38.4H30.2V46.2H15.8Z', LEAF, self.detail, False)
            return group(out+pip(18.9, 20, 37)+pip(26, 23, -22)+pip(22.2, 30), 'translate(23 6) scale(.94) translate(-23 -6)')
        raise ValueError(name)

    def draw(self, name):
        if name == 'arrow':
            return self.arrow()
        if name == 'link':
            return group(self.pointing(), 'translate(13.3 5.2) scale(.961) translate(-13.3 -5.2)')
        if name in ('text', 'vertical-text'):
            return self.ibeam(name == 'vertical-text')
        if name in ('cell', 'move', 'precision', 'scroll'):
            return group(self.target(name), 'translate(24 28) scale(.925) translate(-24 -28)')
        if name == 'wait':
            return self.hourglass()
        if name == 'unavailable':
            return group(self.forbidden(), 'translate(24 28) scale(.91) translate(-24 -28)')
        if name in ('progress', 'help', 'copy', 'alias', 'context', 'person'):
            return self.arrow(plain=True)+self.badge(name)
        if name in ('ew', 'ns', 'nwse', 'nesw'):
            return group(self.resize(name), 'translate(24 28) scale(.963) translate(-24 -28)')
        if name in ('row', 'col'):
            return group(self.columns(name == 'row'), 'translate(24 28) scale(.964) translate(-24 -28)')
        if name == 'no-drop':
            return group(self.hands(True)+self.badge(name), 'translate(22 27) scale(.954) translate(-22 -27)')
        if name in ('grab', 'grabbing'):
            return group(self.hands(name == 'grabbing'), 'translate(22 27) scale(.947) translate(-22 -27)')
        if name in ('zoom-in', 'zoom-out'):
            return group(self.zoom(name == 'zoom-out'), 'translate(18.4 20.4) scale(.953) translate(-18.4 -20.4)')
        if name == 'location':
            return self.pin()
        if name == 'pen':
            return self.pen()
        return self.tools(name)


def svg(name, phase=0., compact=False, *, isolated=False):
    body = Symbol(compact, phase, isolated=isolated).draw(name)
    if not isolated:
        scale, x, y = position(name)
        body = group(body, f'translate({x} {y}) scale({scale})')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"
        width="100" height="100" stroke-linejoin="round" stroke-linecap="round">
      <defs>
        <linearGradient id="berry" x1="0%" x2="15%" y1="0%" y2="100%">
          <stop stop-color="{LIGHT}"/><stop offset=".55" stop-color="{RED}"/>
          <stop offset="1" stop-color="{JAM}"/>
        </linearGradient>
        <linearGradient id="mint" x2="35%" y2="100%">
          <stop stop-color="{MINT}"/><stop offset="1" stop-color="{GREEN}"/>
        </linearGradient>
      </defs>{body}</svg>'''


@lru_cache(maxsize=256)
def _raster(name, edge, compact, phase):
    raw = resvg_py.svg_to_bytes(svg_string=svg(name, phase, compact),
                                width=edge, height=edge, skip_system_fonts=True)
    return Image.open(BytesIO(raw)).convert('RGBA')


def symbol(name, edge, phase=0, compact=False):
    dynamic = name in ('wait', 'progress')
    return _raster(name, edge, compact, phase if dynamic else 0)
