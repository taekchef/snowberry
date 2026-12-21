"""Honey gingham with puffed sleeves, scalloped lace and a winged hair clip."""
from math import atan2, cos, pi, sin, tau

from forms import bead, grid, lathe, oval, pivot, rgb, ring, stroke
from tailoring import Pattern, cotton


class Sundress(Pattern):
    @staticmethod
    def drape(a, z, r):
        # Tiny box pleats open out towards the lace. Keep the print
        # registered to the same cloth coordinates right across each fold.
        fullness = min(1, max(0, -z/.559))
        return r+(.049+.009*cos(14*a))*fullness**2, z*1.092 if z < 0 else z


def gingham(suit):
    # Warp and weft are woven in three colours. The intersections are
    # baked into vertex pigment, so glTF retains the actual check pattern.
    colors = [rgb(c) for c in ('ffef9f', 'ffce36', 'ff9d0e')]
    def dye(x, y, z):
        a = atan2(x, -y/.846)
        h = z/1.092 if z < 0 else z
        col = cos(a*12) > 0
        row = cos((h+.194)*tau/.373) > 0
        return colors[col+row]
    mat = cotton('Honey · gingham', 'ffcb30', vertex=True)
    grid('Honey · gingham', 216, 50, lambda u, v: suit.at(u*tau, -.542+.706*v, .008),
         mat, suit.hem, color=dye)


def collar(suit, m):
    def edge(a):
        return -.046-.17*abs(sin(2*a))**.784+.067*sin(a)**2
    def seam(a):
        return .058+.081*sin(a)**2
    # A pair of rounded lobes at the front, mirrored on the back.
    suit.band('Honey · collar lining', m['amber'], edge, lambda a: seam(a)-edge(a),
              .023, parent=suit.collar, count=144, rows=12)
    suit.binding('Honey · collar binding', m['amber'], edge, .023, parent=suit.collar, count=144)
    suit.band('Honey · Peter Pan collar', m['ivory'], lambda a: edge(a)+.016,
              lambda a: seam(a)-.038-edge(a), .034, parent=suit.collar, count=144, rows=12)

    # The soft bow's folded ends lie flat against the checked fabric.
    bow = pivot('Honey · velvet bow', suit.collar, (0, -.77, -.144))
    for side in (-1, 1):
        def loop(u, v):
            size = sin(pi*v)**.46*(.057+.077*v)
            return (side*(.024+.222*v), .006*v-.052*cos(u*tau)*sin(pi*v),
                    .047*v+size*sin(u*tau))
        grid('Bow · velvet loop', 18, 13, loop, m['cocoa'], bow, flip=side > 0, subdivision=1)
        oval('Bow · velvet tail', (side*.085, -.015, -.072), (.047, .021, .122),
             m['cocoa'], bow, (0, -side*.596, 0), rings=10)
    oval('Bow · knot', (0, -.04, 0), (.073, .043, .075), m['cocoa'], bow, rings=12)
    bead('Bow · gilt bead', (0, -.076, 0), .039, m['gold'], bow)


def dress(body, m):
    m.update(honey=cotton('Honey · primrose', 'ffcb33'),
             amber=cotton('Honey · amber', 'e78e12'),
             ivory=cotton('Honey · buttercream', 'fff9e9', glow=.274),
             cocoa=cotton('Honey · cocoa velvet', '82432a'))
    suit = Sundress(body, 'Honey · underskirt', m['honey'])
    gingham(suit)
    collar(suit, m)
    def scallop(a):
        return -.556-.061*(.5+.5*cos(18*a))**.6
    suit.band('Lace · scallops', m['ivory'], scallop, lambda a: -.512-scallop(a),
              .012, count=216, rows=6)
    suit.binding('Lace · rolled hem', m['honey'], scallop, .012, count=216)
    suit.band('Lace · piping', m['honey'], scallop, .011, .016, count=216, rows=1)
    suit.band('Lace · amber cord', m['amber'], -.519, .023, .017, count=140)
    return suit.hem, suit.collar


def sleeve(shoulder, m):
    def gather(r, z, a, i):
        return r*(1+.045*sin(9*a)), z
    lathe('Honey · puff sleeve', [
        (.128, -.338), (.17, -.321), (.189, -.273), (.241, -.213), (.246, -.108),
        (.211, .023), (.127, .103), (.001, .125)],
        m['honey'], shoulder, n=54, modify=gather)
    lathe('Honey · cuff', [(.128, -.372), (.171, -.371), (.18, -.346),
          (.185, -.291), (.155, -.285)], m['ivory'], shoulder, n=36)
    ring('Honey · tiny cuff cord', (0, 0, -.287), .183, .014, m['amber'], shoulder)


def accessory(head, m):
    pin = pivot('CTRL · honey pin', head, (.302, -.421, .858))
    bee = pivot('Bee · clasp', pin, (0, -.064, .055), (-.532, .247, .431))
    oval('Bee · enamel clasp', (0, .05, -.019), (.183, .064, .098), m['gold'], bee)
    color = '623126'
    coat = cotton('Bee · striped velvet', 'ffba12', vertex=True)
    def stripes(x, y, z):
        return rgb(color if .007 < z < .068 or z > .133 else 'ffb913')
    lathe('Bee · velvet', [(.001, -.225), (.089, -.199), (.133, -.149),
          (.145, -.081), (.143, -.016), (.141, .003), (.14, .011), (.137, .062),
          (.136, .069), (.122, .117), (.116, .129), (.109, .138), (.088, .166),
          (.033, .207), (.001, .227)], coat, bee, angles=(0, pi/2, 0),
          depth=.797, n=34, color=stripes)
    ink = cotton('Bee · dark thread', color)
    for side in (-1, 1):
        oval('Bee · eye', (-.13, .103*side, .017), (.026, .015, .028), ink, bee, rings=9)
        oval('Bee · cheek', (-.079, .109*side, -.036), (.036, .014, .021),
             m['cheek'], bee, rings=8)
        end = (-.162, side*.074, .187)
        stroke('Bee · antenna', [(-.103, .04*side, .116), (-.127, .061*side, .166), end],
               .008, ink, bee)
        bead('Bee · feeler', end, .021, ink, bee, rings=8)

    # Reuse the cap's secondary motion for an occasional wing tremor.
    wings = pivot('CTRL · bee wings', bee, (.041, 0, .094))
    blue = cotton('Bee · wing border', '61bfce')
    for side in (-1, 1):
        wing = pivot('Bee · wing', wings, (.032*side, -.006, 0),
                     (.093-.115*side, -.077+.49*side, 0))
        oval('Bee · border', (0, 0, .091), (.078, .032, .127), blue, wing, rings=11)
        oval('Bee · silk', (0, 0, .091), (.063, .038, .108), m['ivory'], wing, rings=11)
    return pin, wings
