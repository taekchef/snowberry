"""A lilac party dress with a bellflower skirt and a folded satin bow."""
from math import atan2, cos, pi, sin, tau

from forms import bead, grid, lathe, material, mix, oval, pivot, rgb, stroke
from tailoring import Pattern, cotton


class Bell(Pattern):
    @staticmethod
    def drape(a, z, r):
        fall = min(1, max(0, -z/.559))**2
        return r+(.058+.014*cos(10*a))*fall, z-.068*fall


def blossom(parent, m, mat, size):
    """Four lilac petals with tapered roots and a tiny gilt centre."""
    oval('Lilac · backing', (0, .022, 0), (.061*size, .043, .061*size), mat, parent, rings=9)
    for i in range(4):
        tilt = tau*i/4+.48
        def petal(u, v):
            bulge = sin(v*pi)**.67
            x = .058*bulge*sin(u*tau)*(.6+.64*v)
            z = .014+.131*v
            y = -.027*bulge*cos(u*tau)-.014*v
            return tuple(size*c for c in (x*cos(tilt)+z*sin(tilt), y, z*cos(tilt)-x*sin(tilt)))
        grid('Lilac · petal', 16, 11, petal, mat, parent)
    bead('Lilac · pollen', (0, -.034*size, 0), .039*size, m['lemon'], parent)


def train(suit, m):
    # The flutes on the underdress and the tips of the overskirt line up.
    # A narrow, rolled edge holds the pink lining below the outer petals.
    def waves(a):
        return (.5+.5*cos(10*a))**.868

    def hem(a):
        return -.598+.032*waves(a)

    suit.band('Bell · lining', m['rose'], hem, .051, .013, count=180)
    suit.binding('Bell · lining seam', m['rose'], hem, .013, count=180)

    def lip(a):
        return -.384-.116*waves(a)

    def fold(a, v):
        return .02+(.026+.022*waves(a))*(1-v)**1.5

    def point(u, v):
        a = u*tau-pi
        return suit.at(a, lip(a)*(1-v)-.159*v, fold(a, v))

    def tint(x, y, z):
        w = waves(atan2(x, -y/.846))
        return mix(rgb('b26ae1'), rgb('eba9ff'), .15+.82*w)

    petal = cotton('Bell · petal silk', 'd995f3', vertex=True)
    grid('Bell · flounced overskirt', 180, 15, point, petal, suit.hem, color=tint)

    def turn(u, v):
        a = u*tau-pi
        return suit.at(a, lip(a)-.015*sin(v*pi), (fold(a, 0)+.007)*v-.007)
    grid('Bell · rolled edge', 180, 5, turn, m['rose'], suit.hem)


def dress(body, m):
    m.update(violet=cotton('Lilac · wisteria', '9655d5'),
             plum=cotton('Lilac · mulberry', '7034b3'),
             violet_leaf=cotton('Lilac · celadon', '39b690'),
             rose=cotton('Lilac · blush lining', 'ffd0f8', glow=.264),
             silk=material('Lilac · satin', 'b45aef', .42, .28, plush=.23, emissive=.152),
             orchid=cotton('Lilac · orchid', 'd88bf4'),
             ivory=cotton('Lilac · gardenia', 'fff9e9', glow=.279))
    suit = Bell(body, 'Lilac · petticoat', m['violet'])
    train(suit, m)
    def sash(a):
        return -.205+.068*sin(a)**2
    suit.band('Sash · satin', m['plum'], sash, .134, .042, parent=suit.collar, count=140)
    suit.binding('Sash · seam', m['plum'], sash, .042, parent=suit.collar, count=140)
    def lining(u, v):
        a = u*tau-pi
        return suit.at(a, sash(a)+.134+.006*sin(v*pi), .052*v-.01)
    grid('Sash · fold', 140, 4, lining, m['plum'], suit.collar, flip=True)
    suit.band('Sash · gold thread', m['floss'], lambda a: sash(a)+.094, .021, .051,
              parent=suit.collar, count=140)
    clasp = pivot('Sash · back clasp', suit.collar, suit.at(pi, -.14, .067), (0, 0, pi))
    blossom(clasp, m, m['rose'], .806)
    for side in (-1, 1):
        pin = pivot('Sprig', suit.collar, suit.at(.328*side, -.14, .064), (0, 0, .304*side))
        oval('Sprig · leaf', (.053*side, .011, .006), (.153, .022, .052), m['violet_leaf'],
             pin, (0, -.37*side, 0), rings=10)
        oval('Sprig · leaf', (-.015*side, .017, -.067), (.115, .022, .048), m['violet_leaf'],
             pin, (0, .48*side, 0), rings=10)
        bud = pivot('Sprig · bud', pin, (-.115*side, -.037, .014), (0, .43*side, 0))
        blossom(bud, m, m['rose'], .66)
    pin = pivot('Sprig · flower', suit.collar, (0, -.791, -.134))
    blossom(pin, m, m['ivory'], 1.08)
    return suit.hem, suit.collar


def sleeve(shoulder, m):
    def bell(r, z, a, i):
        return r, z-.034*max(0, -z/.235)*cos(5*a)
    lathe('Lilac · fluted cap', [(.121, -.239), (.223, -.239), (.227, -.224),
          (.209, -.191), (.188, -.058), (.155, .06), (.09, .104), (.001, .121)],
          m['orchid'], shoulder, n=50, modify=bell)
    lathe('Lilac · sleeve lining', [(.148, -.247), (.226, -.246), (.231, -.233),
          (.216, -.221)], m['rose'], shoulder, n=50, modify=bell)


def accessory(head, m):
    pin = pivot('CTRL · lilac bow', head, (-.215, -.456, .958))
    bow = pivot('Lilac · satin folds', pin, (0, -.054, .042), (-.523, -.242, -.209))
    oval('Bow · barrette', (0, .051, -.012), (.187, .083, .106), m['plum'], bow, rings=12)
    for side in (-1, 1):
        # Trace a loop of ribbon, then give both open edges a rolled selvage.
        def loop(u, v):
            t = tau*u
            f = .5-.5*cos(t)
            x = .048+(.342-.069*(2*v-1)**4)*f
            y = (.117+.024*f)*sin(t)+.023*cos(4*v*pi)*(1-f)
            z = .048*f+(.076+.127*f)*(2*v-1)
            return side*x, y, z
        grid('Bow · satin loop', 40, 20, loop, m['silk'], bow, flip=side > 0)
        for v in (0, 1):
            edge = [loop(i/24, v) for i in range(24)]
            stroke('Bow · piping', edge, .011, m['rose'], bow, cyclic=True, resolution=3)
    oval('Bow · knot', (0, -.054, 0), (.101, .092, .109), m['plum'], bow)
    blossom(pivot('Bow · flower', bow, (0, -.149, .014)), m, m['ivory'], .844)

    tails = pivot('CTRL · bow tails', bow, (0, -.006, -.031))
    for side in (-1, 1):
        def end(u, v):
            k = sin(u*tau)
            v *= 1-.186*(1-abs(k))
            x = .028+.173*v+.073*k
            y = -.044*v-.016*cos(tau*u)
            z = -.236*v+.021*k
            return side*x, y, z
        grid('Bow · trailing ribbon', 24, 9, end, m['plum'], tails,
             flip=side > 0, subdivision=1)
    return pin, tails
