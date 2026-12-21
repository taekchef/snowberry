"""Palm-sized props with independent pivots for the animated states."""
from math import cos, pi, sin, tau
import bpy

from forms import (ZERO, bead, block, lathe, oval, pivot, place, ring, stroke)
from character import flower, leaf


def heart(node, m):
    data = bpy.data.curves.new('Valentine', 'CURVE')
    data.dimensions = '2D'
    data.resolution_u = 6
    data.extrude = .045
    data.bevel_depth = .032
    data.bevel_resolution = 4
    data.fill_mode = 'BOTH'
    spline = data.splines.new('BEZIER')
    points = [(0, .102), (-.158, .19), (-.292, .054), (0, -.238),
              (.292, .054), (.158, .19)]
    spline.bezier_points.add(len(points)-1)
    for i, (x, y) in enumerate(points):
        pt = spline.bezier_points[i]
        pt.co = (x, y, 0)
        pt.handle_left_type = pt.handle_right_type = 'VECTOR' if i in (0, 3) else 'AUTO'
    spline.use_cyclic_u = True
    data.materials.append(m["red"])
    place(bpy.data.objects.new("Valentine", data), node, angles=(pi/2, 0, 0))
    oval("Heart · glint", (-.17, -.078, .116), (.058, .009, .024), m['china'],
         node, (0, -.38, 0))


def strawberry(node, m):
    lathe("Berry", [(.001, -.297), (.085, -.276), (.195, -.172), (.286, -.02),
                    (.313, .13), (.255, .218), (.154, .242), (.001, .209)],
          m['red'], node, n=56, subdivision=2)
    for n, r, z, off in [(11, .291, .108, 0), (10, .271, -.037, .5), (7, .193, -.161, 0)]:
        for i in range(n):
            a = tau*(i+off)/n
            oval("Berry · achene", (r*sin(a), -r*cos(a), z), (.018, .011, .031),
                 m['seed'], node, (.4-3*z, 0, a), 8)
    for i in range(6):
        leaf(node, m, "Berry · sepal", (0, 0, .235), tau*i/6+.08, .24, .08, .023, .026, i)
    stroke("Berry · stem", [(0, 0, .224), (.012, 0, .304), (.055, 0, .347)], .031,
           m['green'], node, caps=True)


def book(node, m):
    for s in (-1, 1):
        side = pivot("Book · hinge", node, angles=(0, 0, .32*s))
        block("Book · pages", (.208*s, 0, 0), (.416, .118, .398), .026, m['page'], side)
        block("Book · cover", (.219*s, -.071, 0), (.462, .045, .439), .019,
              m['ribbon'], side)
        block("Book · endpaper", (.219*s, .072, 0), (.462, .038, .439), .017,
              m['green'], side)
        block("Book · field guide", (.213*s, .091, 0), (.414, .015, .392), .007,
              m['page'], side)
        # The book also opens flat so both of its illustrated pages are seen.
        if s == -1:
            flower(side, m, (-.205, .103, -.055), .621, angles=(pi, .33, 0))
            stroke("Book · stem", [(-.205, .105, -.049), (-.171, .105, .028),
                                   (-.202, .105, .145)], .01, m['green'], side)
            oval("Book · pressed leaf", (-.238, .107, .083),
                 (.075, .007, .035), m['leaf'], side, (0, -.32, 0), 8)
        else:
            for j, d in enumerate((.23, .323, .189, .305)):
                block("Book · entry", (.051+d/2, .104, .141-.05*j), (d, .008, .013),
                      .003, m['green'], side)
            for j in (-1, 1):
                oval("Book · butterfly", (.22+.068*j, .104, -.087),
                     (.06, .01, .082), m['cheek' if j>0 else 'lemon'], side, (0, -.52*j, 0), 8)
        block("Book · leaf edge", (.221*s, 0, .201), (.386, .012, .009), .004, m['seed'], side)
        if s > 0:
            flower(side, m, (.212*s, -.108, 0), .626)
        else:
            for i in range(3):
                block("Book · title", (.203*s, -.095, .094-.08*i),
                      (.205-.034*i, .015, .021), .007, m["pale"], side)
            block("Book · marker", (.229*s, 0, -.241), (.085, .041, .172), .012,
                  m['jam'], side)
    block("Book · spine", (0, -.02, 0), (.079, .16, .46), .034, m['green'], node)


def lens(node, m):
    # The middle stays optically clear. Specular lines move with the rim.
    ring("Loupe · rim", ZERO, .275, .044, m["gold"], node, (pi/2, 0, 0))
    ring("Loupe · lining", (0, -.003, 0), .233, .015, m["green"], node, (pi/2, 0, 0))
    stroke("Loupe · reflection", [(-.168, -.029, .065), (-.128, -.029, .123),
                                  (-.059, -.029, .168)], .014, m['china'], node, caps=True)
    stroke("Loupe · handle", [(-.124, 0, -.243), (-.244, 0, -.568)], .058,
           m['green'], node, caps=True)
    stroke("Loupe · grip", [(-.17, 0, -.364), (-.244, 0, -.568)], .078,
           m['ribbon'], node, caps=True)


def stick(node, m):
    stroke("Maple pole", [(0, .04, -.792), (0, .04, .186)], .034, m['seed'], node, caps=True)


def wheel(node, m):
    stick(node, m)
    rotor = pivot("CTRL · rotor", node, (0, -.056, 0))
    for i, color in enumerate(('lemon', 'cheek', 'ribbon', 'pale', 'berry')):
        s = pivot("Blade", rotor, angles=(0, tau*i/5, 0))
        oval("Pinwheel · blade", (.044, 0, .178), (.108, .041, .183), m[color],
             s, (.25, .46, -.16))
        oval("Pinwheel · glint", (.023, -.041, .173), (.017, .012, .084), m['pale'],
             s, (.25, .46, -.16))
    bead("Pinwheel · button", (0, -.055, 0), .087, m["gold"], rotor)
    return rotor


def banner(node, m):
    stick(node, m)
    bead("Pennant · knob", (0, .04, .197), .059, m["gold"], node)
    block("Pennant", (-.216, .035, -.047), (.433, .043, .296), .021, m['ribbon'], node)
    flower(node, m, (-.23, 0, -.033), .59)


def pencil(node, m):
    lathe("Pencil · barrel", [(.001, -.294), (.072, -.285), (.072, .368), (.001, .368)],
          m['lemon'], node, n=8, subdivision=0)
    lathe("Pencil · maple", [(.001, -.465), (.072, -.281), (.001, -.28)],
          m['seed'], node, n=8, subdivision=0)
    lathe("Pencil · lead", [(.001, -.501), (.033, -.402), (.001, -.402)],
          m['dark'], node, n=8, subdivision=0)
    lathe("Pencil · eraser", [(.001, .35), (.073, .353), (.073, .466),
                               (.064, .48), (.001, .481)], m['cheek'], node, n=16)
    ring("Pencil · ferrule", (0, 0, .364), .06, .029, m['green'], node)


def brush(node, m):
    stroke("Brush · handle", [(0, 0, -.196), (0, 0, .411)], .057,
           m['ribbon'], node, taper=(1.29, .71), caps=True)
    ring("Brush · ferrule", (0, 0, -.179), .068, .024, m['gold'], node)
    lathe("Brush · bristles", [(.001, -.429), (.052, -.373), (.132, -.27),
                                (.083, -.18), (.004, -.164)], m['red'], node)


def eraser(node, m):
    block("Gum", ZERO, (.66, .246, .342), .071, m["pale"], node)
    block("Paper sleeve", (-.079, 0, 0), (.449, .254, .351), .038, m["ribbon"], node)
    flower(node, m, (-.069, -.135, .003), .624)


def card(node, m, kind):
    block("Card · border", ZERO, (.462, .062, .56), .031,
          m["ribbon" if kind in ("copy", "cell") else "lemon"], node)
    block("Card · insert", (0, -.025, -.021), (.409, .034, .445), .017, m['page'], node)
    if kind == "cell":
        for i in range(2):
            for j in range(2):
                block("Sticker", (i*.184-.092, -.048, j*.199-.119), (.151, .014, .17), .007,
                      m[['leaf', 'lemon', 'cheek', 'ribbon'][i*2+j]], node)
    elif kind == "letter":
        for i in range(3):
            block("Letter · column", (.107-i*.098, -.05, .013),
                  (.021, .018, .303-.041*i), .008, m['jam'], node)
        flower(node, m, (.128, -.051, -.161), .36)
    elif kind == "copy":
        flower(node, m, (0, -.051, 0), .82)
    else:
        for i in range(3):
            bead("Menu · dot", (-.129, -.053, .111-i*.121), .028, m["jam"], node)
            block("Menu · line", (.038, -.051, .111-i*.121),
                  (.205-.031*i, .018, .024), .007, m["green"], node)


def wildflower(node, m):
    stroke("Field daisy · stem", [(0, 0, -.47), (.057, 0, -.29),
                                  (-.022, 0, -.17), (0, 0, 0)],
           .022, m['green'], node, caps=True)
    oval("Field daisy · leaf", (.134, 0, -.257), (.141, .045, .062),
         m['leaf'], node, (0, -.414, 0))
    flower(node, m, (0, -.045, 0), 1.35, petals=8)


def blossom(node, m, color):
    for i in range(5):
        a = tau*i/5
        oval("Joy · petal", (.086*sin(a), 0, .086*cos(a)), (.066, .042, .097),
             m[color], node, (0, a, 0), 10)
    bead("Joy · center", (0, -.04, 0), .061, m['lemon'], node)


def note(node, m, color):
    oval("Melody · note", (-.053, 0, -.121), (.098, .038, .063),
         m[color], node, (0, -.44, 0))
    stroke("Melody · stem", [(.022, 0, -.111), (.022, 0, .185),
           (.128, 0, .111), (.135, 0, .037)], .029, m[color], node,
           taper=(.86, 1.15, 1.1, .27), caps=True)


def butterfly(node, m):
    oval("Butterfly · body", (0, -.023, 0), (.034, .037, .127), m['green'], node)
    bead("Butterfly · head", (0, -.029, .089), .041, m['green'], node)
    for s in (-1,1):
        stroke("Butterfly · antenna", [(0,0,.087), (.043*s,0,.16), (.071*s,0,.178)],
               .009, m['green'], node, caps=True)


def wing(node, m, side):
    oval("Butterfly · upper wing", (.128*side, 0, .061), (.094, .031, .156),
         m['ribbon'], node, (0, .94*side, 0))
    oval("Butterfly · lower wing", (.093*side, .01, -.061), (.091, .031, .076),
         m['leaf'], node, (0, -.512*side, 0))
    oval("Butterfly · eyespot", (.164*side, -.028, .088), (.043,.015,.053),
         m['pale'], node, (0, .94*side, 0))


class Props:
    def __init__(self, owner):
        self.nodes = {}
        for fn in [heart, book, strawberry, lens, wheel, pencil, banner, brush, eraser, wildflower, butterfly]:
            name = fn.__name__
            root = self.nodes[name] = pivot("PROP · " + name, owner.body)
            sub_pivot = fn(root, owner.m)
            if name == 'wheel':
                self.rotor = sub_pivot
        for name, maker, tint in [('sakura', blossom, 'cheek'), ('daisy', blossom, 'pale'),
                                  ('chime', note, 'jam'), ('bell', note, 'ribbon')]:
            root = self.nodes[name] = pivot("PROP · " + name, owner.body)
            maker(root, owner.m, tint)
        for s, name in ((-1,'wingL'), (1,'wingR')):
            root = self.nodes[name] = pivot("PROP · " + name, owner.body)
            wing(root, owner.m, s)
        for name in ['copy', 'twin', 'menu', 'letter', 'cell']:
            root = self.nodes[name] = pivot('PROP · ' + name, owner.body)
            card(root, owner.m, 'copy' if name == 'twin' else name)
        import feelings
        import chores
        feelings.register(self, owner)
        chores.register(self, owner)
