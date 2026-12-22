"""Snowberry • modeled from the supplied Flurry / 雪美 reference stills.

Every piece is geometry or procedural shading. No game texture or screenshot
is read at build time. The functions return the pivots used by motion.py.
"""
from math import cos, pi, sin, tau

from forms import ZERO, bead, grid, material, oval, pivot, stroke
from body import arm, body_mesh
from face import CENTER, ear, expression, eye, fur_color, head_point
from outfit import berry_hat, dress
from tailoring import pattern
from textiles import fleece, jersey, painted, threadwork, eyebrows


def palette(small=False):
    return dict(
        cream=fleece("Snow · fur", "fff7f4", vertex=False),
        face=fleece("Snow · peach", "fff8f4", glow=.203, density=57, spread=.176, loft=.045),
        inner=fleece("Ear · velvet", "ff61a3", glow=.218, density=54, spread=.176, loft=.061),
        dark=painted("Plum ink", "361f30"),
        glass=painted("Eye · painted gradient", "411631", vertex=True),
        iris=painted("Violet", "43192a"),
        catch=painted("Eye · white", "ffffff", vertex=True),
        lip=painted("Chestnut", "762e31" if small else "983f41"),
        frown=painted("Mouth · frown shade", "942e29", vertex=True),
        mouth=painted("Mouth · inside", "6a2531"),
        tongue=painted("Tongue", "ff9691"),
        mint=eyebrows(),
        mitten=fleece("Snow · blue paws", "a4eeee", glow=.361, density=42, spread=.25),
        calyx=fleece("Calyx · emerald", "0a9b57", vertex=False, glow=.216),
        pip=fleece("Cream pip", "ffb8ab", vertex=False, glow=.248),
        pink_pip=fleece("Pink pip", "ff869e", vertex=False, glow=.248),
        knit=jersey(),
        sleeve=jersey("Daisy · raglan", "d31736", 16),
        rib=fleece("Knit · seam", "c01a35", vertex=False),
        thread=threadwork("Cotton · petals","f4e2c9",.191,1),
        floss=threadwork("Cotton · saffron","e9a312",.280,1),
        emerald=threadwork("Cotton · leaves","027f60",.265,1),
        china=material("Porcelain white", "fffdfa", .31, .22, emissive=.3),
        lilac=material("Periwinkle", "8e89e9", .52),
        cheek=material("Pink lemonade", "ff8e9a", .62),
        berry=fleece("Fraise · cotton", "ff3160", vertex=False, glow=.233, density=75, spread=.22),
        jam=material("Mulberry piping", "bd1530", .58, .26, plush=.09),
        red=material("Strawberry glaze", "ef2346", .32, .35),
        seed=material("Buttercream", "ffdf91", .57, .2),
        lemon=material("Custard", "ffbc23", .43, .35),
        gold=material("Honey pin", "ffbd37", .29, .55, metallic=.28),
        leaf=material("Pistachio", "64b950", .5, .24, plush=.15, grain=80),
        green=material("Basil", "1a865b", .45, .21, plush=.12),
        vein=material("Lime stitch", "bfde55", .6, .22),
        ribbon=material("Jade satin", "25b58d", .44, .31, plush=.24),
        pale=material("Chantilly", "fff7d7", .57, .2, plush=.15, grain=110),
        page=material("Cotton paper", "ffedbe", .58),
    )


def flower(parent, m, pos, size=1, angles=ZERO, petals=5):
    node = pivot("Chamomile", parent, pos, angles)
    node.scale = (size,)*3
    for i in range(petals):
        a = tau*i/petals
        oval("Petal", (.09*sin(a), -.012, .09*cos(a)), (.066, .034, .097),
             m['pale'], node, (0, a, 0), 10)
    bead("Pollen", (0, -.046, 0), .068, m['lemon'], node)
    return node


def leaf(parent, m, name, pos, angle, length, width, lift=.06, drop=.09, index=0):
    """Plump curved calyx lobe with a raised midrib."""
    node = pivot(name, parent, pos, (0, 0, angle))
    def shape(u, v):
        along = v
        lip = sin(pi*v)**.64
        x = width*lip*sin(tau*u)
        z = lift*sin(pi*v) - drop*v*v + .03*lip*cos(tau*u) - .034*(x/width)**2
        return (x, -length*along, z)
    grid("Leaf blade", 14, 12, shape, m['green' if index % 2 else 'leaf'], node,
         flip=True, subdivision=1)
    pts = [shape(0, t) for t in (.08, .29, .55, .8)]
    stroke("Midrib", pts, .011, m['vein'], node, taper=(1, .94, .65, .05))
    return node


class Flurry:
    def __init__(self, costume='berry', small=False):
        self.costume = costume
        sweater = costume == 'daisy'
        self.m = m = palette(small)
        self.root = pivot("雪美 · Flurry")
        self.body = pivot("CTRL · hips", self.root)
        self.feet = body_mesh(self.body, m)
        tailor = pattern(costume)
        if tailor:
            self.skirt, self.collar = tailor.dress(self.body, m)
        else:
            self.skirt, self.collar = dress(self.body, m, sweater)
        self.arms = [arm(self.body, m, side, sweater) for side in (-1, 1)]
        if tailor:
            for shoulder in self.arms:
                tailor.sleeve(shoulder, m)
        self.neck = pivot("CTRL · neck", self.body, (0, -.013, CENTER-.703))
        self.head = pivot("CTRL · head", self.neck, (0, 0, .703))
        # Leave a narrow line of collar visible under the jaw, even in
        # a front view. Scale the entire assembly including the paint.
        self.head.scale = (0.976,)*3
        grid("Flurry · sculpt", 192, 136, head_point, m['face'], self.head, color=fur_color,
             cap=True)
        self.ears = [ear(self.head, m, side) for side in (-1, 1)]
        self.eyes = [eye(self.head, m, side,small) for side in (-1, 1)]
        (self.smile, self.mouth, self.oh, self.pout, self.frown, self.gasp,
         self.blush) = expression(self.head, m, small)
        if small:
            # A sub-pixel boundary can wash out the distinction between
            # fingers and sleeves. Give the paw tips a little more dye.
            for ob in self.body.children_recursive:
                if ob.type != 'MESH':
                    continue
                if ob.active_material == m['mitten']:
                    for pixel in ob.data.color_attributes['Pigment'].data:
                        r,g,b,a = pixel.color
                        if g>r:
                            pixel.color = (r*.47,g*.93,b*.95,a)
                elif ob.active_material == m['inner']:
                    for pixel in ob.data.color_attributes['Pigment'].data:
                        r,g,b,a = pixel.color
                        if g<.55*r:
                            pixel.color = (r,g*.36,b*.65,a)
        if tailor:
            self.hat, self.top = tailor.accessory(self.head, m)
        elif sweater:
            self.hat = self.top = None
        else:
            for side, ear_node in zip((-1, 1), self.ears):
                ear_node.location.x += .018*side
                ear_node.location.y += .012
            self.hat, self.top = berry_hat(self.head, m)
