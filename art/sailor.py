"""Harbour set. A soft sailor cap, square-backed collar and knotted scarf."""
from math import cos, pi, sin, tau

from forms import grid, lathe, oval, pivot, ring, stroke
from tailoring import Pattern, cotton


def anchor(parent, mat, at, size=1):
    """Embroider the anchor on a curved surface, with a tiny eyelet."""
    def line(points, width, **options):
        stroke('Anchor · stitching', [at(x*size, z*size) for x, z in points],
               width*size, mat, parent, resolution=3, **options)
    line([(.036*sin(a*tau/10), .090+.036*cos(a*tau/10)) for a in range(10)],
         .016, cyclic=True)
    line([(0, .059), (0, -.109)], .022)
    line([(-.066, .026), (.066, .026)], .015, caps=True)
    line([(-.105, -.037), (-.069, -.086), (0, -.111), (.069, -.086), (.105, -.037)],
         .019, taper=(1.44, .94, 1.09, .94, 1.44))


def scarf(collar, m, suit):
    # Twin folded ends, each with a dart. The free edges curl away from
    # the tunic but lie close enough for two paws to hold the book over them.
    for side in (-1, 1):
        def fold(u, v):
            k = sin(u*tau)
            v *= 1-(.156*(1-abs(k))+.047*k)
            angle = side*(.026+.184*v+.101*k*(.5+.5*v))
            z = -.186-.235*v
            lift = .079-.057*v+.017*cos(u*tau)+.006*cos(k*pi)
            return suit.at(angle, z, lift)
        grid('Scarf · swallowtail', 24, 11, fold, m['scarf'], collar,
             flip=side > 0, subdivision=1)
    oval('Scarf · knot', (0, -.779, -.185), (.119, .071, .097), m['scarf'], collar)


def dress(body, m):
    m.update(sea=cotton('Sailor · sea blue', '3499ee'),
             navy=cotton('Sailor · indigo braid', '174fb2'),
             foam=cotton('Sailor · linen', 'fffaf4', glow=.276),
             scarf=cotton('Sailor · poppy', 'ff364c'))
    suit = Pattern(body, 'Sailor · middy blouse', m['sea'])
    suit.band('Blouse · welt', m['navy'], -.556, .046, .013)
    suit.band('Blouse · stripe', m['foam'], -.482, .041, .009)
    collar = suit.collar

    # Front V, capped shoulder and square back. Both rows of braid
    # follow the corners, so their spacing stays even through turns.
    def edge(a):
        t = abs(a)
        if t <= pi/2:
            return -.284+.372*min(1, t/1.18)
        t = min(1, max(0, (pi-t-.876)/.491))
        return -.299+.387*t*t*(3-2*t)

    suit.band('Collar · blue twill', m['navy'], edge, lambda a: .196-edge(a),
              .026, parent=collar, count=160, rows=13)
    suit.binding('Collar · piping', m['navy'], edge, .026, parent=collar, count=160)
    lathe('Collar · folded neckline', [(.747, .155), (.791, .182), (.779, .224),
          (.729, .265), (.537, .315), (.001, .316)],
          m['navy'], collar, depth=.846, n=88)
    for shift, width in ((.025, .034), (.085, .019)):
        suit.band('Collar · white braid', m['foam'], lambda a: edge(a)+shift, width,
                  .036, parent=collar, count=160)
    anchor(collar, m['foam'], lambda x, z: suit.at(pi+x/.84, z-.024, .045), .85)
    scarf(collar, m, suit)
    return suit.hem, collar


def sleeve(shoulder, m):
    lathe('Blouse · short sleeve', [
        (.121, -.368), (.192, -.372), (.206, -.361), (.202, -.299),
        (.192, -.22), (.195, -.047), (.164, .069), (.082, .132), (.001, .138)],
        m['sea'], shoulder, n=36)
    lathe('Cuff · facing', [(.197, -.374), (.214, -.37), (.214, -.348),
          (.208, -.291), (.197, -.286)], m['navy'], shoulder, n=36)
    ring('Cuff · stripe', (0, 0, -.329), .207, .018, m['foam'], shoulder)


def accessory(head, m):
    hat = pivot('CTRL · sailor cap', head, (0, -.141, .976))
    lathe('Cap · soft crown', [
        (.001, -.047), (.342, -.044), (.390, -.015), (.403, .034),
        (.421, .14), (.448, .312), (.455, .373), (.440, .411),
        (.371, .43), (.21, .447), (.001, .453)],
        m['foam'], hat, depth=.944, n=64, subdivision=2)
    lathe('Cap · blue band', [(.355, -.02), (.411, -.019), (.419, .011),
          (.430, .071), (.429, .104), (.412, .108)],
          m['navy'], hat, depth=.944, n=64)
    ring('Cap · satin trim', (0, 0, .101), .422, .015, m['sea'], hat, ratio=.944)
    ring('Cap · blue piping', (0, 0, .386), .445, .019, m['sea'], hat, ratio=.944)

    def front(x, z):
        r = .446+.141*z
        return r*sin(x/.443), -.944*r*cos(x/.443), z+.245
    anchor(hat, m['scarf'], front, .92)

    # Silky cap ribbons in place of the strawberry stem. The second
    # animated pivot carries the flutter through every original clip.
    tails = pivot('CTRL · cap ribbons', hat, (0, .388, .099))
    oval('Cap · back knot', (0, .027, 0), (.077, .049, .057), m['navy'], tails, rings=10)
    for side in (-1, 1):
        def ribbon(u, v):
            k = sin(tau*u)
            v *= 1-.13*(1-abs(k))
            x = .163*v+.054*k
            y = .422*v+.013*sin(v*pi)+.01*cos(tau*u)
            z = .027*sin(v*pi)-.225*v+.016*k*v
            return side*x, y, z
        grid('Cap · ribbon', 24, 14, ribbon, m['navy'], tails, flip=side < 0, subdivision=1)
    return hat, tails
