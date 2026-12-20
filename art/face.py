"""Flurry's face. The patches are drawings projected onto the head surface.

All coordinates are in model units. Bilateral contours are defined once on the
right, with x pointing outwards. A single white spot sits on each dark iris.
Eye poses include open, worried, lowered, closed and sleeping expressions.
"""
from bisect import bisect_right
from math import cos, exp, pi, sin, sqrt, tau
from functools import lru_cache, partial

from forms import ZERO, grid, lathe, mix, pivot, rgb, surface

CENTER = 2.31
IRIS_X = .487
IRIS_Z = .067
BROW_X = .45
BROW_Z = .497
MOUTH_Z = -.486

# A meridian from chin to crown. The broadest point is below the eyes.
# Use a smooth cubic spline for radius squared, which also rounds the poles.
PROFILE = [
    (1.336, .001), (1.359, .34), (1.398, .539), (1.461, .717),
    (1.537, .851), (1.633, .956), (1.749, 1.025), (1.875, 1.060),
    (1.978, 1.070), (2.085, 1.059), (2.22, 1.026), (2.382, .968),
    (2.582, .895), (2.747, .835), (2.87, .784), (2.993, .716),
    (3.096, .631), (3.181, .525), (3.263, .388), (3.318, .233),
    (3.343, .001)]
Z = [z-CENTER for z, _ in PROFILE]
R2 = [r*r for _, r in PROFILE]


def smooth(t):
    u = max(0, min(t, 1))
    return u*u*(3-2*u)


def tangent(i):
    slope = lambda j: (R2[j+1]-R2[j])/(Z[j+1]-Z[j])
    if i == 0:
        return slope(0)*1.06
    if i == len(Z)-1:
        return slope(i-1)
    a, b = slope(i-1), slope(i)
    return 2*a*b/(a+b) if a*b > 0 else 0


SLOPES = tuple(tangent(i) for i in range(len(Z)))


@lru_cache(4096)
def radius(z):
    i = max(0, min(bisect_right(Z, z)-1, len(Z)-2))
    span = Z[i+1]-Z[i]
    u = (z-Z[i])/span
    k = smooth(u)
    r = R2[i]*(1-k)+R2[i+1]*k + span*u*(1-u)*((1-u)*SLOPES[i]-u*SLOPES[i+1])
    return sqrt(max(.000001, r))


def face_depth(x, z, raw):
    # The snout is part of the cheek volume, not a second sphere.
    if raw >= 0:
        # A hamster's occiput is fuller and higher than its cheeks. Fade
        # toward the ears and the coronal plane to keep a smooth silhouette.
        crown = ((.178+.040*x*x)*exp(-((z-.093)/.424)**2)
                 - .060*smooth((-z-.26)/.48)
                 - .020*smooth((z-.34)/.41))
        return raw*(1+crown*smooth(raw/.643))
    # The plane from the brow to the cheek dips under each eye. Its
    # central ridge is left fuller so the two sockets never form a trench.
    def pad(cx, cz, w, h):
        return exp(-(((x-cx)/w)**2+((z-cz)/h)**2))

    socket = .022*(pad(.415, -.055, .224, .19)+pad(-.415, -.055, .224, .19))
    bridge = .027*pad(0, -.089, .223, .17)
    cheeks = .028*(pad(.603, -.409, .242, .243)+pad(-.603, -.409, .242, .243))
    snout = .114*pad(0, -.431, .535, .353)
    # A second, low and broad crest rounds over the mouth into the chin.
    tip = .098*exp(-((x/.416)**2+((z+.394)/.271)**2)**1.27)
    chin = .096*exp(-(x/.518)**2)*smooth((-z-.498)/.366)
    # Roll each cheek forward between the muzzle and the ear. Keep
    # the central profile and the widest edge fixed. Above the eyes the
    # sign reverses, so the forehead rounds away from the temples.
    side = (x/radius(z))**2
    fullness = (.418*exp(-((z+.396)/.343)**2)
                - .227*smooth((z+.421)/1.591))
    turn = side*fullness*(1-smooth((z-.60)/.428))
    return raw*(1+turn) - (bridge+snout+tip+cheeks+chin-socket)*smooth(-raw/.33)


def depth(z, rear=False):
    if rear:
        return .894 + .054*smooth((z+.097)/.678)
    # The brow projects over the shallow eye sockets. Turn the forehead
    # back sooner above it, and round the jaw into the base of the chin.
    return (.894 + .059*exp(-((z-.210)/.386)**2)
            + .026*exp(-((z+.609)/.452)**2))


def head_point(u, v):
    z = Z[0]+(Z[-1]-Z[0])*(.5-.5*cos(pi*v))
    r = radius(z)
    x = r*sin(tau*u)
    axis = -cos(tau*u)
    y = face_depth(x, z, depth(z, rear=axis > 0)*r*axis)
    # Sweep the rear cheek into the neck. The lift fades out before
    # the central chin, muzzle and fullest part of the occiput.
    lift = (1-exp(-(x/.43)**2))*smooth(y/.662)*smooth((-z-.195)/.78)
    return x, y, z+.071*lift


def front(x, z):
    return face_depth(x, z, -depth(z)*sqrt(max(.0001, radius(z)**2-x*x)))


def fur_color(x, y, z):
    white = rgb('fff5f1')
    # A diffuse under-chin bounce, graduated in local coordinates so it
    # travels with the fleece. Leave a warm contact shadow at the collar.
    bounce = .272*smooth((-z-.52)/.413)
    rim = smooth((abs(x)-.35)/.59)
    white = (white[0]*(1.028+bounce+.143*rim),
             white[1]*(1+bounce), white[2]*(1.012+bounce), 1.)
    if y > -.001:
        return white
    # Rose at the mouth, a little apricot on the upward-facing roll.
    # Let the white and peach fibres overlap along the outer edge.
    v = (z+.415)/.353
    u = x/(.439*(1-.111*max(-1, min(1, v))))
    # Round top, flatter underside. Keep some white fur below the lip.
    power = 2.+.47*smooth(-v/.75)
    rad = (abs(u)**power+abs(v)**power)**(1./power)
    pink = mix(rgb('ffb5ad'), rgb('ffc7bc'), smooth((v+.548)/1.14))
    low = smooth((.262-v)/1.113)
    pink = (pink[0]*(1.025+.257*low), pink[1]*(1+.409*low),
            pink[2]*(1.026+.366*low), 1.)
    fade = .233+.071*smooth(v+.09)
    return mix(white,pink,smooth((1.106-rad)/fade))


def ear_color(x, y, z):
    d = sqrt(x*x+((y+.018)*.930)**2)
    pink = mix(rgb('e2498a'), rgb('ffa3ea'), smooth(.506-1.06*y+(.245-d)*1.12))
    pink = mix(pink, rgb('cc4376'), .242*smooth((d-.187)/.066))
    t = smooth((.264-d)*71) if z > -.025 else 0
    return mix(rgb('ffefec'), pink, t)


def ear_angles(side, flutter=0., curl=0.):
    # Pitch the rim when she moves, keeping the opening mostly forward.
    # From the side the narrow outer edge should hide the pink lining.
    return 1.518+.77*flutter, .18*side+.55*curl, side*(.035+.135*flutter)


def ear(head, m, side):
    node = pivot('CTRL · ear '+('R' if side > 0 else 'L'), head,
                 (.67*side, .154, .946), ear_angles(side))
    lathe('Ear · pink velvet', [
        (.0001, -.142), (.158, -.134), (.268, -.101), (.373, -.044),
        (.411, .032), (.416, .083), (.392, .14), (.34, .178),
        (.292, .184), (.263, .163), (.252, .144), (.245, .128),
        (.23, .096), (.208, .08), (.13, .057), (.06, .045), (.0001, .043)],
        m['inner'], node, n=64, depth=1.021, color=ear_color, subdivision=2)
    # A very slight pinch where the ear joins the lower cheek.
    for vertex in node.children[0].data.vertices:
        u = smooth((-vertex.co.y+.034)/.454)
        vertex.co.x = vertex.co.x*(1-.096*u)-side*.053*u
        vertex.co.y += .009*u
        # The inner cavity sits just inside the outer ring.
        weight=1.-smooth((sqrt(vertex.co.x**2+vertex.co.y**2)-.245)/.169)
        vertex.co.x -= side*.014*weight
        # A higher inner corner, and a subtle taper towards the scalp.
        edge = smooth((vertex.co.y+.093)/.32)
        vertex.co.x -= side*.039*(edge-.33)*weight
        vertex.co.x *= 1-.098*weight*edge
        vertex.co.y -= .018*weight*edge
        # The pink teardrop narrows towards the temple, inside the round rim.
        tuck = weight*smooth((.025-vertex.co.y)/.22)
        vertex.co.x -= side*.041*tuck
        vertex.co.z += .015*tuck+.007*weight
        # A slender lip thickens into the temple at its base.
        vertex.co.x *= .953
        vertex.co.z *= .746+.122*u
    return node


def outline(start, *segments, steps=12):
    """Chain cubic arcs. Each segment has two handle pairs and an end pair."""
    x, z = start
    result = []
    for x1, z1, x2, z2, x3, z3 in segments:
        for i in range(steps):
            t = i/steps
            a, b, c, d = (1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3
            result.append((a*x+b*x1+c*x2+d*x3, a*z+b*z1+c*z2+d*z3))
        x, z = x3, z3
    return result


def ink(label, parent, anchor, m, edge, *, side=1, gap=.005, color=None,
        rings=10, center=(0, 0), tuck=False):
    """Project a star-shaped painted region onto the curved snout or forehead."""
    x0, y0, z0 = anchor
    cx, cz = center
    def point(u, v):
        # Fold the outer contour of the mouth onto the skin. At a
        # grazing angle even the thickness of a line of ink is visible.
        if tuck:
            v *= (rings+1)/rings
        lift = -.002 if v > 1.000001 else gap
        v = min(1., v)
        x, z = edge[round(u*len(edge)) % len(edge)]
        px = side*(cx+(x-cx)*max(v, 1e-5))
        pz = cz+(z-cz)*max(v, 1e-5)
        return px, front(x0+px, z0+pz)-y0-lift, pz
    order = sum(a*d-b*c for (a, b), (c, d) in zip(edge, edge[1:]+edge[:1]))
    obj = grid(label, len(edge), rings+int(tuck), point, m, parent, flip=side*order>0,
               color=color)
    obj.visible_shadow = False
    return obj


def ellipse(rx, rz, dx=0, dz=0, n=48):
    return [(dx+rx*sin(tau*i/n), dz+rz*cos(tau*i/n)) for i in range(n)]


def paint_line(name, parent, anchor, mat, points, width, gap=.009, *, tuck=False):
    """Continuous ribbon with variable width laid flush with the painted face."""
    q = []
    x0, y0, z0 = anchor
    # The wide smile bends appreciably across its stroke, especially in
    # the optical-size model. Sample its width on the actual muzzle.
    cols = 5 if tuck else 2
    for i, (x, z) in enumerate(points):
        a, b = points[max(0, i-1)], points[min(len(points)-1, i+1)]
        dx, dz = b[0]-a[0], b[1]-a[1]
        dist = max(1e-7, sqrt(dx*dx+dz*dz))
        r = width(i/(len(points)-1))
        for j in range(cols):
            offset = r*(2*j/(cols-1)-1)/dist
            X, Z = x+offset*dz, z-offset*dx
            q.append((X, front(x0+X, z0+Z)-y0-gap, Z))
    n = len(q)
    faces = [(i, i+1, i+1+cols, i+cols)
             for i in range(n-cols) if (i+1)%cols]
    if tuck:
        # Fold the entire perimeter, including both end caps.
        edge = [*range(cols-1), *range(cols-1, n-cols, cols),
                *range(n-1, n-cols, -1), *range(n-cols, 0, -cols)]
        for a in edge:
            x, y, z = q[a]
            q.append((x, y+gap+.002, z))
        for k, a in enumerate(edge):
            j = (k+1)%len(edge)
            faces.append((edge[j], a, n+k, n+j))
    obj = surface(name, q, faces, mat, parent)
    obj.visible_shadow = False
    return obj


def eye(head, m, side, small=False):
    x, z = side*IRIS_X, IRIS_Z
    anchor = (x, front(x, z), z)
    target = pivot('Eye · orbit', head, anchor)
    lid = pivot('CTRL · open eye', target)
    # The outside lower corner of each eye is a little squarer. A single
    # flame-shaped flick is continuous with the top edge of the eye.
    dark = rgb('2a222a')
    edge = rgb('5d1332')
    def iris(u, v, w):
        r = sqrt(((u*side+.017)/.21)**2+((w-.002)/.208)**2)
        return mix(dark, edge, .893*smooth((r-.53)*1.95))
    shape = outline(
        (-.193, .005), (-.193, .138, -.096, .199, .006, .191),
        (.1, .186, .169, .092, .196, -.009),
        (.215, -.143, .159, -.202, .048, -.193),
        (-.061, -.184, -.193, -.119, -.193, .005))
    if small:
        shape = [(x*1.071,z*1.06) for x,z in shape]
    ink('Eye · plum', lid, anchor, m['glass'], shape, side=side, color=iris, rings=17)
    lash = outline(
        (.074, .137), (.141, .114, .205, .056, .227, .144),
        (.23, .161, .236, .158, .241, .147),
        (.252, .081, .232, .025, .18, -.002),
        (.148, .044, .107, .079, .074, .137))
    ink('Eye · swept lash', lid, anchor, m['glass'], lash, side=side,
        center=(.19, .068), gap=.0056, color=iris)
    glance = pivot('CTRL · glance', lid)
    # At native 32 px the standard glint covers less than half a pixel.
    # Paint a wider spot on the moving, curved surface for the small sizes.
    rx,rz=(.108,.110) if small else (.067,.071)
    # Keep the white spot close to round as the curved eye turns away.
    # Inset the enlarged spot slightly to keep it inside the cheek in profile.
    spot_x = -.006 if small else -.002
    spot_z = .034
    shear = .112

    def glint(u, v, w):
        r = sqrt(((u*side-spot_x+shear*(w-spot_z))/rx)**2+((w-spot_z)/rz)**2)
        shade=smooth((r-.774)*4.425) if small else smooth((r-.60)*2.53)
        return mix(rgb('fffefb'), dark, shade)

    def spot(target):
        ink('Eye · catchlight', target, anchor, m['catch'],
            [(x-shear*(z-spot_z),z) for x,z in ellipse(rx, rz, spot_x, spot_z)], side=side,
            gap=.013, color=glint, center=(spot_x, spot_z), rings=12)
    spot(glance)
    lowered = pivot('CTRL · lowered eyelid', target)
    half = outline(
        (-.2, .038), (-.075, .014, .116, -.012, .185, .004),
        (.223, .013, .247, .029, .266, .064),
        (.266, .011, .244, -.018, .202, -.037),
        (.201, -.161, .123, -.21, .032, -.2),
        (-.1, -.193, -.207, -.115, -.2, .038))
    ink('Eye · half moon', lowered, anchor, m['glass'], half, side=side,
        center=(.045, -.071), color=iris, rings=16)
    ink('Eye · sleepy glint', lowered, anchor, m['catch'],
        ellipse(.047, .031, -.02, -.043), side=side, gap=.01,
        center=(-.02, -.043), color=lambda *args: rgb('fff8f1'))
    # A worried look has a diagonal upper lid running into a tapered,
    # downturned lash. The light stays high in the smaller visible iris.
    worried = pivot('CTRL · worried eye', target)
    droop = outline(
        (-.147, .105), (-.078, .077, .018, .025, .111, -.006),
        (.183, -.030, .207, -.093, .264, -.134),
        (.278, -.150, .229, -.155, .182, -.134),
        (.154, -.126, .165, -.131, .132, -.157),
        (.091, -.201, -.028, -.201, -.099, -.157),
        (-.183, -.116, -.228, .017, -.147, .105))
    ink('Eye · worried', worried, anchor, m['glass'], droop, side=side,
        center=(.035, -.044), color=iris, rings=14)
    gx, gz = -.047, -.030
    w, h = (.078, .067) if small else (.060, .061)

    def gleam(u, v, z):
        r = sqrt(((u*side-gx+.16*(z-gz))/w)**2+((z-gz)/h)**2)
        shade = smooth((r-.80)*5) if small else smooth((r-.60)*2.5)
        return mix(rgb('fff5f2'), iris(u, v, z), shade)

    ink('Eye · worried glint', worried, anchor, m['catch'],
        [(x-.16*(z-gz), z) for x, z in ellipse(w, h, gx, gz)],
        side=side, gap=.012, center=(gx, gz), color=gleam, rings=12)
    # A startled Flurry loses the pupil entirely. Retain the lash and a
    # plum line about one sixth of the eye diameter on either side.
    startled = pivot('CTRL · startled eye', target)
    ink('Eye · astonished', startled, anchor, m['dark'], ellipse(.196, .205), side=side)
    ink('Eye · astonished flick', startled, anchor, m['dark'], lash, side=side,
        center=(.19, .068), gap=.0056)
    ink('Eye · pale center', startled, anchor, m['catch'], ellipse(.128, .134),
        side=side, gap=.011, color=lambda *args: rgb('fff3ee'))
    smile = pivot('CTRL · laughing eye', target)
    rest = pivot('CTRL · sleeping eye', target)
    for node, sign in ((smile, 1), (rest, -1)):
        rise, base = (.143, -.061) if sign > 0 else (-.067, -.04)
        line = [(-.187+.377*i/40, base+rise*(1-(2*i/40-1)**2))
                for i in range(41)]
        strength = (.052 if sign > 0 else .038)*(1.20 if small else 1.)
        paint_line('Eye · crescent', node, anchor, m['dark'],
                   [(side*u, w) for u, w in line], lambda t: .004+strength*sin(pi*t)**.63)
        tail = outline(
            (.076, .047), (.142, .006, .192, .023, .225, .109),
            (.242, .063, .227, -.024, .186, -.062),
            (.149, -.023, .122, .021, .076, .047))
        if sign < 0:
            tail = outline((.103, -.079), (.141, -.067, .17, -.043, .185, -.022),
                           (.184, -.078, .218, -.146, .256, -.175),
                           (.188, -.159, .132, -.124, .103, -.079))
        ink('Eye · closed lash', node, anchor, m['dark'], tail, side=side,
            gap=.0106 if sign<0 else .010,
            center=(.176, .017 if sign>0 else -.093), rings=8)
    squeeze = pivot('CTRL · squeezed eye', target)
    tight = [(-.154+.327*abs(i/20-1), .125*(i/20-1)-.022) for i in range(41)]
    paint_line('Eye · squeezed', squeeze, anchor, m['dark'],
               [(side*u, z) for u,z in tight],
               lambda t: strength*(.25+.79*sin(pi*t)**.6), gap=.01)
    paint_line('Eye · squeezed flick', squeeze, anchor, m['dark'],
               [(side*(.089+.098*i/14), .063+.014*(i/14)**3) for i in range(15)],
               lambda t: .021*(1.-t)+.002, gap=.012)
    # Warm eyelids, recessed against the descending sleeping lash.
    eyelid = outline((-.18, -.049), (-.18, .12, -.083, .183, .009, .183),
                     (.125, .183, .171, .028, .179, -.052),
                     (.075, -.12, -.092, -.118, -.18, -.049))
    ink('Eye · resting eyelid', rest, anchor, m['mint'], eyelid, side=side,
        color=lambda *args: rgb('ffb5a6'), gap=.005)
    bx, bz = side*BROW_X, BROW_Z
    brow_center = (bx, front(bx, bz), bz)
    brow = pivot('CTRL · brow', head, brow_center)
    arch = outline(
        (-.171, -.006), (-.171, .059, -.108, .107, -.029, .102),
        (.056, .095, .173, .044, .173, -.01), (.173, -.069, .077, -.095, -.012, -.093),
        (-.111, -.092, -.171, -.065, -.171, -.006))
    arch=[(x*1.069,z*1.023) for x,z in arch]
    if small:
        arch=[(x*1.086,z*1.112) for x,z in arch]
    def mint(u, v, w):
        if small:
            return rgb('48c5b9')
        return mix(rgb('79d7ce'), rgb('94e8e3'), .925 if side>0 else .077)
    patch=ink('Brow · mint', brow, brow_center, m['mint'], arch,
        gap=.005, color=mint, side=side, rings=22)
    # Alpha is a radial attribute so the edges disappear into the same fleece.
    attr=patch.data.color_attributes['Pigment']
    for i,v in enumerate(attr.data):
        u=(i//len(arch))/22.
        alpha=1.-smooth((u-.709)/.291)
        v.color=tuple(v.color[:3])+(alpha,)
    return lid, smile, brow, glance, lowered, rest, startled, squeeze, worried


def expression(head, m, small=False):
    origin = (0, front(0, MOUTH_Z), MOUTH_Z)
    dot = partial(ink, tuck=True)
    line_ink = partial(paint_line, tuck=True)
    smile = pivot('CTRL · smile', head, origin)
    # Trace two smooth U curves, with a round junction instead of a sharp cusp.
    weight=1.385 if small else 1.
    for s in (-1, 1):
        pts = outline((0, .049),
                      (.032, -.016, .098, -.072, .177, -.068),
                      (.257, -.066, .288, -.02, .283, .026), steps=22)
        pts.append((.283, .026))
        line_ink('Mouth · smile', smile, origin, m['lip'],
                   [(s*x, z) for x, z in pts],
                   lambda t: weight*(.0283+.002*cos(t*pi)), gap=.0045)
        dot('Mouth · tip', smile, origin, m['lip'], ellipse(.0284*weight, .0284*weight, .283, .026),
            center=(.283, .026), side=s, gap=.0054, rings=3)
    dot('Mouth · join', smile, origin, m['lip'], ellipse(.032*weight, .032*weight, 0, .049),
        center=(0, .049), gap=.0054, rings=4)
    mouth = pivot('CTRL · delight', head, origin)
    form = outline((-.204, -.062),
                   (-.086, -.069, -.026, .048, 0, .047),
                   (.026, .048, .086, -.069, .204, -.062),
                   (.131, -.246, -.131, -.246, -.204, -.062))
    dot('Mouth · open', mouth, origin, m['mouth'], form,
        center=(0, -.094), gap=.0025)
    dot('Mouth · tongue', mouth, origin, m['tongue'],
        ellipse(.105, .03, 0, -.152), center=(0, -.152), gap=.004)
    oh = pivot('CTRL · surprised', head, origin)
    dot('Mouth · o', oh, origin, m['mouth'], ellipse(.087, .097),
        gap=.0025)
    dot('Mouth · little tongue', oh, origin, m['tongue'],
        ellipse(.048, .018, 0, -.057), center=(0, -.057), gap=.004)
    # A quiet, peaked mouth separates puzzlement from fright. A wider
    # variation opens on the accented notes of the singing animation.
    pout = pivot('CTRL · puzzled', head, origin)
    line = [(-.129+.258*i/48, .057-.102*abs(1-i/24)**1.18) for i in range(49)]
    line_ink('Mouth · pursed', pout, origin, m['lip'], line,
               lambda t: weight*(.019+.011*sin(t*pi)**.64), gap=.0045)
    # The downcast look has a broad, filled mouth with drooping corners.
    # Mirror in head space before projecting both halves onto the snout.
    frown = pivot('CTRL · frown', head, origin)
    half = outline((0, .103),
                   (.019, .103, .051, .072, .087, .058),
                   (.161, .030, .264, -.005, .289, -.070),
                   (.307, -.116, .283, -.151, .242, -.133),
                   (.154, -.094, .081, -.042, 0, -.042), steps=10)
    arch = half + [(0, -.042)] + [(-x, z) for x, z in half[:0:-1]]
    if small:
        arch = [(x, 1.1*z) for x, z in arch]

    def shade(x, y, z):
        mid = .024-.121*(abs(x)/.28)**1.4
        edge = smooth((abs(z-mid)-.008)/.082) + .35*smooth((abs(x)-.08)/.18)
        return mix(rgb('73232a' if small else '942e29'),
                   rgb('a54a48' if small else 'c35e57'), min(edge, 1.))

    dot('Mouth · frown', frown, origin, m['frown'], arch, center=(0, .015),
        gap=.004, rings=14, color=shade)
    gasp = pivot('CTRL · gasp', head, origin)
    peak = outline((0, .098),
                   (-.029, .098, -.103, .033, -.149, .015),
                   (-.197, -.06, -.113, -.114, 0, -.097),
                   (.113, -.114, .197, -.06, .149, .015),
                   (.103, .033, .029, .098, 0, .098))
    dot('Mouth · gasp', gasp, origin, m['mouth'], peak, gap=.0025)
    dot('Mouth · gasp tongue', gasp, origin, m['tongue'],
        ellipse(.073, .02, 0, -.068), center=(0, -.068), gap=.004)
    blush = pivot('CTRL · blush', head)
    for side in (-1, 1):
        anchor = (.685*side, front(.685, -.244), -.244)
        cheek = pivot('Flushed cheek', blush, anchor)
        patch = ink('Cheek · rose tint', cheek, anchor, m['mint'],
                    ellipse(.193, .11), gap=.007, rings=12, color=lambda *args: rgb('ff657d'))
        for i, v in enumerate(patch.data.color_attributes['Pigment'].data):
            v.color = tuple(v.color[:3])+(.66*(1-smooth((i//48)/12)),)
        for j in (-1, 0, 1):
            pts = [(.058*j+.021*(i/8-.5), .063*(i/8-.5)) for i in range(9)]
            paint_line('Cheek · blush dash', cheek, anchor, m['cheek'], pts,
                       lambda t: .009*(.35+.65*sin(pi*t)), gap=.01)
    return smile, mouth, oh, pout, frown, gasp, blush
