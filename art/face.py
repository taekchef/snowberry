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
IRIS_X = .503
IRIS_Z = .068
BROW_X = .464
BROW_Z = .508
MOUTH_Z = -.514
EAR_CENTER = (.688, .109, .972)

# Ring heights in head space. The forehead gets narrower above the eyes,
# while the nape rounds out below the ears before turning into the collar.
#         z       half width    rear radius
PROFILE = (
    (-0.9660,      0.0010,       0.0010),
    (-0.9355,      0.4185,       0.3228),
    (-0.8609,      0.7169,       0.5754),
    (-0.7436,      0.9204,       0.7896),
    (-0.6320,      1.0169,       0.9195),
    (-0.5218,      1.0706,       1.0073),
    (-0.4140,      1.0988,       1.0639),
    (-0.3020,      1.1085,       1.0979),
    (-0.1900,      1.1012,       1.1121),
    (-0.0780,      1.0793,       1.1116),
    ( 0.0340,      1.0462,       1.0998),
    ( 0.1460,      1.0069,       1.0776),
    ( 0.2580,      0.9654,       1.0446),
    ( 0.3700,      0.9233,       0.9999),
    ( 0.4820,      0.8788,       0.9430),
    ( 0.5943,      0.8266,       0.8721),
    ( 0.7089,      0.7565,       0.7814),
    ( 0.8079,      0.6716,       0.6797),
    ( 0.8944,      0.5664,       0.5597),
    ( 0.9644,      0.4443,       0.4232),
    ( 1.0163,      0.3062,       0.2779),
    ( 1.0600,      0.0010,       0.0010),
)
Z, WIDTH, BACK = zip(*PROFILE)


def smooth(t):
    u = max(0, min(t, 1))
    return u*u*(3-2*u)


def meridian(radii):
    # Natural cubic spline of radius squared. Continuous curvature avoids
    # bands of changing light on slowly turning cheeks. The tridiagonal
    # system is solved only once, outside the mesh and paint sampling loops.
    values = [r*r for r in radii]
    spans = [b-a for a,b in zip(Z, Z[1:])]
    slopes = [(b-a)/h for a,b,h in zip(values, values[1:], spans)]
    upper = [0.]
    second = [0.]
    for i, (a,b) in enumerate(zip(spans, spans[1:])):
        diag = 2*(a+b)-a*upper[-1]
        upper.append(b/diag)
        second.append((6*(slopes[i+1]-slopes[i])-a*second[-1])/diag)
    second.append(0.)
    for i in reversed(range(len(upper))):
        second[i] -= upper[i]*second[i+1]

    @lru_cache(4096)
    def sample(z):
        i = max(0, min(bisect_right(Z, z)-1, len(spans)-1))
        h = spans[i]
        v = (z-Z[i])/h
        u = 1-v
        bend = u*v*((1+u)*second[i]+(1+v)*second[i+1])
        return sqrt(max(.000001, u*values[i]+v*values[i+1]-h*h*bend/6))

    return sample


radius = meridian(WIDTH)
occiput = meridian(BACK)


def cheek_shift(z):
    # The jaw sits forward of the cranium. Sweep the bottom of each
    # ring towards the mouth, fading continuously at the chin pole.
    return .056*radius(z)*exp(-((z+.52)/.46)**2)


def face_depth(x, z, raw):
    shift = cheek_shift(z)
    sweep = .072*radius(z)*exp(-((z+.446)/.64)**2)
    side = (x/radius(z))**2
    if raw >= 0:
        return raw-shift-sweep*side**2

    def pad(cx, cz, w, h):
        return exp(-(((x-cx)/w)**2+((z-cz)/h)**2))

    # Let the temples flow into a shallow orbital hollow. Keep the two
    # cheek pads separate from the smaller, lower cushion around the smile.
    socket = .031*(
        pad(.493, .022, .281, .226)+pad(-.493, .022, .281, .226))

    # A soft brow ridge steadies the vertical plane through the eye
    # before the cheek curls forward. Keep the central bridge shallow.
    orbit = .026*(
        pad(.496, .262, .33, .248)+pad(-.496, .262, .33, .248))
    orbit += .002*pad(0, .35, .638, .358)
    # The upper outer corner turns toward the temple more slowly than
    # the cheek. A soft plane here keeps the iris round in three-quarter view.
    outer = exp(-((abs(x)-.616)/.345)**4-((z-.066)/.176)**2)
    orbit += .093*(abs(x)-.45)*outer
    # Continue the eye bed out towards the temple. The pads wrap
    # around the outer corners and rise under the lash line.
    temples = .046*(pad(.795, .039, .28, .339)+pad(-.795, .039, .28, .339))
    temples += .024*(pad(.754, -.281, .281, .317)+pad(-.754, -.281, .281, .317))
    orbit += temples
    # A low bridge between the eyes, above the short projecting muzzle.
    bridge = -.03*pad(0, .06, .321, .216)
    # The inner lower corner rides a rounded pad at the start of the
    # muzzle. Round the eyes outwards into the surface of the temple.
    bridge += .052*(pad(.259, -.064, .218, .222)+pad(-.259, -.064, .218, .222))
    socket += .061*(pad(.706, -.044, .218, .211)+pad(-.706, -.044, .218, .211))
    cheeks = .094*(pad(.724, -.347, .341, .261)+pad(-.724, -.347, .341, .261))
    snout = .133*pad(0, -.539, .519, .321)
    tip = .117*exp(-((x/.368)**2+((z+.49)/.224)**2)**1.20)
    chin = .087*exp(-(x/.552)**2)*smooth((-z-.474)/.338)
    chin += .094*(pad(.607, -.675, .371, .233)+pad(-.607, -.675, .371, .233))
    # Carry the sides forward under the outer corners of the eyes. The
    # shift has full weight at the rear join, none at the lip centre.
    roll = .237*exp(-((z+.401)/.408)**2)-.107*exp(-((z-.398)/.461)**2)
    turn = side*roll*(1-smooth((z-.57)/(Z[-1]-.57)))
    relief = bridge+snout+tip+cheeks+chin+orbit-socket
    return raw*(1+turn)-shift*side-sweep*side**2-relief*smooth(-raw/.39)


def depth(z, rear=False):
    if rear:
        return occiput(z)/radius(z)
    # Thicken the underside, where the white chin rolls into the
    # neck. Keep the lip higher up on its own, shorter curve.
    jaw = .195*smooth((-z-.651)/.337)**1.58
    return (.889 + jaw + .098*exp(-((z-.258)/.475)**2)
            + .009*exp(-((z+.615)/.421)**2))


def head_point(u, v):
    z = Z[0]+(Z[-1]-Z[0])*(.5-.5*cos(pi*v))
    r = radius(z)
    x = r*sin(tau*u)
    axis = -cos(tau*u)
    y = face_depth(x, z, depth(z, rear=axis > 0)*r*axis)
    # Keep both principal profiles. In between, the cheek sweeps
    # forward as it rounds up to meet the neck. Use the actual radius
    # so the correction dies away softly near the chin and crown.
    lift = (1-exp(-(x/.43)**2))*smooth(y/.662)*smooth((-z-.195)/.78)
    z += .086*lift
    # Most of the turn comes from lifting rather than shrinking. The
    # degree-seven lateral falloff leaves the back of the neck full.
    h = .16-z
    fold = abs(x)**7*max(0.,y)**2*.5*(h+sqrt(h*h+.009))/(.5+x*x+y*y)**1.5
    return x*(1-.157*fold), y*(1-.107*fold), z+1.159*fold


def front(x, z):
    return face_depth(x, z, -depth(z)*sqrt(max(.0001, radius(z)**2-x*x)))


def fur_color(x, y, z):
    white = rgb('fff6f2')
    # A diffuse under-chin bounce, graduated in local coordinates so it
    # travels with the fleece. Leave a warm contact shadow at the collar.
    bounce = .093*smooth((-z-.55)/.447)
    rim = smooth((abs(x)-.35)/.59)
    white = (white[0]*(1.021+bounce+.066*rim),
             white[1]*(1+bounce), white[2]*(1.012+bounce), 1.)
    if y > -.001:
        return white
    # Rose at the mouth, a little apricot on the upward-facing roll.
    # Let the white and peach fibres overlap along the outer edge.
    v = (z+.449)/.366
    u = x/(.467*(1-.087*max(-1, min(1, v))))
    # Round top, flatter underside. Keep some white fur below the lip.
    power = 2.+.31*smooth(-v/.75)
    rad = (abs(u)**power+abs(v)**power)**(1./power)
    pink = mix(rgb('ff948c'), rgb('ffbfae'), smooth((v+.44)/1.316))
    low = smooth((-.32-v)/.71)
    pink = (pink[0], pink[1]*(1+.281*low), pink[2]*(1+.227*low), 1.)
    fade = .196+.113*smooth(v+.04)
    return mix(white,pink,smooth((1.+fade*.49-rad)/fade))


def ear_color(x, y, z):
    d = sqrt(x*x+((y+.017)*.972)**2)
    pink = mix(rgb('f54a9d'), rgb('ff88c5'), smooth(.506-1.06*y+(.245-d)*1.12))
    pink = mix(pink, rgb('b13572'), .49*smooth((d-.194)/.079))
    # Keep pigment below the lip, including the lower part of the opening.
    base = smooth((.064-y)/.31)
    t = smooth((.264-.023*base-d)*64) if z > 0 else 0
    return mix(rgb('ffefec'), pink, t)


def ear_angles(side, flutter=0., curl=0.):
    # Pitch the rim when she moves, keeping the opening mostly forward.
    # From the side the narrow outer edge should hide the pink lining.
    return 1.576+.77*flutter, .218*side+.55*curl, side*(.069+.135*flutter)


def ear(head, m, side):
    node = pivot('CTRL · ear '+('R' if side > 0 else 'L'), head,
                 (EAR_CENTER[0]*side, *EAR_CENTER[1:]), ear_angles(side))
    lathe('Ear · pink velvet', [
        (.0001, -.18), (.158, -.169), (.268, -.133), (.373, -.065),
        (.411, .006), (.417, .069), (.390, .145), (.349, .188),
        (.316, .213), (.280, .207), (.260, .153), (.245, .119),
        (.24, .095), (.213, .069), (.13, .041), (.06, .029), (.0001, .027)],
        m['inner'], node, n=64, depth=1.021, color=ear_color, subdivision=2)
    # Sculpt the lining on the front only. The back of the ear keeps
    # the smooth convex curve of the lathe, even at the root.
    for vertex in node.children[0].data.vertices:
        lining = smooth((vertex.co.z+.048)/.072)
        u = smooth((-vertex.co.y+.034)/.454)
        vertex.co.x = vertex.co.x*(1-.064*u)-side*.083*u
        vertex.co.y -= .011*u
        # The inner cavity sits just inside the outer ring.
        weight = lining*(1.-smooth((sqrt(vertex.co.x**2+vertex.co.y**2)-.245)/.169))
        vertex.co.x -= side*.005*weight
        # A higher inner corner, and a subtle taper towards the scalp.
        edge = smooth((vertex.co.y+.093)/.32)
        vertex.co.x -= side*.027*(edge-.33)*weight
        vertex.co.x *= 1-.069*weight*edge
        vertex.co.y -= .006*weight*edge
        # The pink teardrop narrows towards the temple, inside the round rim.
        tuck = weight*smooth((.025-vertex.co.y)/.22)
        vertex.co.x -= side*.028*tuck
        vertex.co.z -= .002*tuck+.002*weight
        # Taper the rim in profile while widening its base into the scalp.
        root = smooth((.228-vertex.co.y)/.622)
        vertex.co.x *= 1.017-.022*root
        vertex.co.x -= side*.021*edge
        vertex.co.y *= 1.039
        # Only the front lip rolls back into the temple. Keep the rear
        # tilt linear so the back remains a single, convex surface.
        x, y, z = vertex.co
        tilt = .027-.094*y-.034*side*x
        bend = .146*smooth((.163-y-.452*side*x)/.544)
        back = z*(.943-.321*y)-tilt
        lip = z*(.74+.49*root)+.024*(1.-root)-bend
        blend = smooth((z+.04)/.19)
        # A thin, rounded shell lets the inner edge occlude the pink
        # lining only as the head approaches a full profile.
        # Round the visible front rim towards the temple.
        rim = smooth((z-.076)/.106)*smooth((.018-y-.36*side*x)/.335)
        vertex.co.z = .868*(back+(lip-back)*blend)+.024*blend*root+.051*rim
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
    # The outer lid turns down past a short, tapered lash, with a
    # broad arc at the lower corner wrapping back onto the cheek.
    dark = rgb('30232c')
    edge = rgb('5e193c')
    def iris(u, v, w):
        r = sqrt(((u*side+.011)/.21)**2+((w-.002)/.208)**2)
        return mix(dark, edge, .91*smooth((r-.647)*3.23))
    shape = outline(
        (-.190, .004), (-.190, .127, -.112, .207, .001, .194),
        (.111, .182, .192, .102, .195, -.012),
        (.199, -.119, .141, -.193, .039, -.191),
        (-.088, -.187, -.190, -.103, -.190, .004))
    shape = [(x*1.071, z*1.06) if small else (x*1.065, z*1.065) for x,z in shape]
    shape = [(x-.037*z-.090*(z*z-.019), .977*z-.017*x+.096*x*z) for x,z in shape]
    ink('Eye · plum', lid, anchor, m['glass'], shape, side=side, color=iris, rings=17)
    lash = outline(
        (.084, .135), (.149, .084, .231, .063, .256, .172),
        (.262, .193, .274, .171, .273, .137),
        (.271, .061, .228, .01, .18, .004),
        (.148, .069, .112, .111, .084, .135))
    ink('Eye · swept lash', lid, anchor, m['glass'], lash, side=side,
        center=(.19, .068), gap=.0056, color=iris)
    glance = pivot('CTRL · glance', lid)
    # At native 32 px the standard glint covers less than half a pixel.
    # Paint a wider spot on the moving, curved surface for the small sizes.
    rx,rz=(.108,.110) if small else (.076,.078)
    # Keep the white spot close to round as the curved eye turns away.
    # Inset the enlarged spot slightly to keep it inside the cheek in profile.
    spot_x = -.003
    spot_z = .032
    shear = .118

    def glint(u, v, w):
        r = sqrt(((u*side-spot_x+shear*(w-spot_z))/rx)**2+((w-spot_z)/rz)**2)
        shade=smooth((r-.774)*4.425) if small else smooth((r-.494)*1.993)
        return mix(rgb('fffaf7'), dark, shade)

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
    def eye_ring(u, v, w):
        r=sqrt((u/.207)**2+(w/.196)**2)
        return mix(rgb('231921'), rgb('411928'), .77*smooth((r-.74)*3.85))
    ink('Eye · astonished', startled, anchor, m['glass'], [(x*(1.+.15*max(0.,-z)),z) for x,z in ellipse(.208, .20)],
        side=side, rings=16, color=eye_ring)
    ink('Eye · astonished flick', startled, anchor, m['glass'], lash, side=side,
        center=(.19, .068), gap=.0056, color=eye_ring)
    def wide_glint(u, v, w):
        r=sqrt((u/.152)**2+(w/.145)**2)
        return mix(rgb('fce9e6'), rgb('241a22'), smooth((r-.716)*3.54)**1.15)
    ink('Eye · pale center', startled, anchor, m['catch'], ellipse(.153, .148),
        side=side, gap=.011, rings=16, color=wide_glint)
    smile = pivot('CTRL · laughing eye', target)
    rest = pivot('CTRL · sleeping eye', target)
    for node, sign in ((smile, 1), (rest, -1)):
        rise, base = (.139, -.070) if sign > 0 else (-.061, -.043)
        line = [(-.185+.378*i/40, base+rise*(1-(2*i/40-1)**2)
                 -(.039*(i/40)**5 if sign>0 else 0.))
                for i in range(41)]
        strength = (.053 if sign > 0 else .032)*(1.20 if small else 1.)
        paint_line('Eye · crescent', node, anchor, m['dark'],
                   [(side*u, w) for u, w in line], lambda t: .004+strength*sin(pi*t)**.63)
        tail = outline(
            (.080, .042), (.140, -.006, .185, .005, .221, .099),
            (.234, .043, .208, -.033, .162, -.041),
            (.144, -.011, .119, .017, .080, .043))
        if sign < 0:
            tail = outline((.103, -.079), (.141, -.067, .17, -.043, .185, -.022),
                           (.185, -.084, .224, -.131, .253, -.140),
                           (.189, -.144, .124, -.118, .103, -.079))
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
        color=lambda *args: rgb('ffc6b9'), gap=.005)
    bx, bz = side*BROW_X, BROW_Z
    brow_center = (bx, front(bx, bz), bz)
    brow = pivot('CTRL · brow', head, brow_center)
    arch = outline(
        (-.171, -.006), (-.171, .059, -.108, .107, -.029, .102),
        (.056, .095, .173, .044, .173, -.01), (.173, -.069, .077, -.095, -.012, -.093),
        (-.111, -.092, -.171, -.065, -.171, -.006))
    arch=[(x*1.211,z*1.205) for x,z in arch]
    if small:
        arch=[(x*1.086,z*1.112) for x,z in arch]
    def mint(u, v, w):
        if small:
            return rgb('48c5b9')
        return mix(rgb('74cbbb'), rgb('99e8db'), .72 if side>0 else .19)
    patch=ink('Brow · mint', brow, brow_center, m['mint'], arch,
        gap=.005, color=mint, side=side, rings=22)
    # Alpha is a radial attribute so the edges disappear into the same fleece.
    attr=patch.data.color_attributes['Pigment']
    for i,v in enumerate(attr.data):
        u=(i//len(arch))/22.
        alpha=1.-smooth((u-.584)/.416)
        v.color=tuple(v.color[:3])+(alpha,)
    return lid, smile, brow, glance, lowered, rest, startled, squeeze, worried


def expression(head, m, small=False):
    origin = (0, front(0, MOUTH_Z), MOUTH_Z)
    dot = partial(ink, tuck=True)
    line_ink = partial(paint_line, tuck=True)
    smile = pivot('CTRL · smile', head, origin)
    # Trace two smooth U curves, with a round junction instead of a sharp cusp.
    weight=1.385 if small else 1.021
    for s in (-1, 1):
        pts = outline((0, .055),
                      (.05, -.031, .105, -.076, .172, -.073),
                      (.264, -.069, .312, -.025, .302, .029), steps=22)
        pts.append((.302, .029))
        line_ink('Mouth · smile', smile, origin, m['lip'],
                   [(s*x, z) for x, z in pts],
                   lambda t: weight*(.0284+.003*cos(t*pi)), gap=.0045)
        dot('Mouth · tip', smile, origin, m['lip'], ellipse(.0284*weight, .0284*weight, .302, .029),
            center=(.302, .029), side=s, gap=.0054, rings=3)
    dot('Mouth · join', smile, origin, m['lip'], ellipse(.036*weight, .036*weight, 0, .055),
        center=(0, .055), gap=.0054, rings=4)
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
    crest = [(-.116+.232*i/48, .048-.082*abs(1-i/24)**1.34) for i in range(49)]
    line_ink('Mouth · pursed', pout, origin, m['lip'], crest,
             lambda t: weight*(.021+.009*sin(t*pi)**.64), gap=.0045)
    for side in (-1, 1):
        dot('Mouth · pout tip', pout, origin, m['lip'],
            ellipse(.021*weight, .021*weight, .116, -.034), side=side,
            center=(.116, -.034), gap=.0052, rings=4)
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
    def cavity(x,y,z):
        radius=sqrt((x/.155)**2+(z/.109)**2)
        return mix(rgb('40191b'),rgb('984638'),smooth((radius-.41)/.55))
    dot('Mouth · gasp', gasp, origin, m['glass'],
        [(x,z*1.404) for x,z in peak], center=(0, 0),
        gap=.0025, rings=16, color=cavity)
    dot('Mouth · gasp tongue', gasp, origin, m['glass'],
        ellipse(.083, .034, 0, -.091), center=(0, -.091), gap=.004, color=lambda *args: rgb('9a463b'))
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
