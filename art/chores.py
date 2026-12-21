"""One-shot domestic gestures, timed at twenty frames per second.

Props share the body's frame of reference with the paw targets. The moment
of contact, the handles, spout and roots all use the same local coordinates.
"""
from math import atan2, cos, hypot, pi, sin, tau

from motion import ease, sat


# The bottom of the straw fan is 1.14 units below the grip pivot.
GRIP = 1.14
ROSE = (-.728, 0., .263)
SPOUT = (ROSE[0]-.115*sin(.965), 0., ROSE[2]+.115*cos(.965))
BUD = (-.431, -.114, .543)


def broom(node, m):
    from character import flower
    from forms import lathe, material, stroke

    wood = material('Broom · cedar', 'bd6936', .49)
    straw = material('Broom · straw', 'ffb735', .54)
    lathe('Broom · handle', [(.001,-.827),(.061,-.821),(.056,-.226),(.053,.164),(.052,.295),
          (.047,.359),(.001,.369)], wood, node, n=16, subdivision=0)
    lathe('Broom · cap', [(.048,.284),(.071,.285),(.071,.328),
          (.093,.395),(.038,.429),(.001,.429)], m['ribbon'], node, n=16)
    lathe('Broom · binding', [(.001,.359),(.181,.366),(.165,.475),
          (.107,.512),(.001,.512)], m['red'], node, (0,0,-GRIP), n=24, depth=.61)
    # Round the ends of the straw bundle so it can rock onto its edge.
    def soften(r, z, a, i):
        return (r*(1+.021*cos(17*a)), z+.069*sin(a)**2*max(0.,1-z/.29))

    lathe('Broom · bristles', [(.001,.017),(.184,.015),(.259,.012),
          (.263,.051),(.174,.33),(.152,.443),(.001,.449)], straw, node,
          (0,0,-GRIP), n=48, depth=.396, modify=soften)
    for i in range(-3,4):
        x = i/3.5
        y = -.396*(1-x*x)**.5
        stroke('Broom · straw', [(.15*x,.15*y,.383-GRIP),(.213*x,.213*y,.199-GRIP),
               (.251*x,.251*y,.038+.062*x*x-GRIP)], .012, m['seed'], node,
               taper=(.45,1.,.81), resolution=2)
    flower(node, m, (0,-.103,.433-GRIP), .57)


def fallen_leaf(node, m, tint):
    from forms import grid, stroke

    def blade(u, v):
        rim = sin(pi*v)**.68
        return (.316*(v-.5), .102*rim*sin(tau*u),
                .028*rim*cos(tau*u)+.041*v*v-.028*rim)
    grid('Autumn · blade', 10, 13, blade, m[tint], node)
    stroke('Autumn · vein', [(-.208,0,-.016),(-.12,0,.003),
           (.031,0,.019),(.122,0,.035)], .015, m['seed'], node,
           taper=(1.,1.,.53,.19), resolution=3)


def watering_can(node, m):
    from character import flower
    from forms import bead, lathe, material, pivot, stroke

    enamel = material('Sprinkler · lagoon', '15afce', .28, .48)
    trim = material('Sprinkler · sea foam', '7deddf', .29, .41)
    lathe('Sprinkler · pail', [(.001,-.212),(.247,-.212),(.286,-.194),
          (.274,.055),(.249,.199),(.239,.213),(.213,.206),
          (.212,.175),(.001,.161)], enamel, node, n=32, depth=.753)
    for z, r in [(-.166,.284),(.184,.254)]:
        lathe('Sprinkler · rim', [(r-.016,-.029),(r+.007,-.023),(r+.007,.023),
              (r-.016,.029)], trim, node, (0,0,z), n=28, depth=.753)
    flower(node, m, (0,-.209,.001), .743, petals=6)
    stroke('Sprinkler · top grip', [(-.218,0,.177),(-.161,0,.331),(.014,0,.379),
           (.178,0,.322),(.227,0,.181)], .041, trim, node)
    stroke('Sprinkler · side grip', [(.229,0,.121),(.405,0,.113),(.437,0,-.027),
           (.36,0,-.132),(.228,0,-.123)], .046, trim, node)
    stroke('Sprinkler · spout', [(-.194,0,-.112),(-.351,0,-.015),(-.613,0,.179),
           ROSE], .077, enamel, node, taper=(1.51,1.31,.89,.83))
    rose = pivot('Sprinkler · nozzle', node, ROSE, (0,-.965,0))
    lathe('Sprinkler · brass', [(.039,-.032),(.073,-.016),(.078,.032),(.145,.072),
          (.148,.125),(.001,.115)], m['gold'], rose, n=24)
    for i in range(6):
        bead('Sprinkler · hole', (.088*cos(tau*i/6),.088*sin(tau*i/6),.117),
             .016, m['lip'], rose, 5)


def seedling(pot, stem, bloom, m):
    from forms import lathe, material, oval, stroke, bead

    clay = material('Planter · terracotta', 'e87343', .71)
    lathe('Planter · clay', [(.001,.002),(.135,.002),(.148,.009),(.189,.186),
          (.185,.216),(.162,.215),(.134,.064),(.001,.064)], clay, pot, n=24)
    lathe('Planter · rim', [(.169,.157),(.206,.166),(.211,.223),
          (.204,.246),(.156,.246),(.158,.212)], m['seed'], pot, n=24)
    oval('Planter · soil', (0,0,.223), (.166,.166,.035), m['lip'], pot, rings=9)
    stroke('Planter · stem', [(0,0,0),(-.168,-.09,.209),(-.351,-.097,.382),
           BUD], .034, m['green'], stem, taper=(1.,1.,.87,.76))
    for angle,x,z in [(-1.01,-.236,.287),(.53,-.344,.287)]:
        oval('Planter · leaf', (x,-.136,z), (.161,.053,.082),
             m['leaf'], stem, (0,angle,0), 9)
    for i in range(5):
        a = i*tau/5
        oval('Planter · petal', (.122*sin(a),0,.122*cos(a)), (.088,.047,.122),
             m['berry'], bloom, (0,a,0), 8)
    bead('Planter · pollen', (0,-.055,0), .093, m['lemon'], bloom, 9)


def cheeks(node, m):
    """Small, soft cheek pads raising the fleece on each chew."""
    from face import front, fur_color
    from forms import grid, mix, rgb

    def plump(u, v):
        x = .405*side+.235*v*sin(tau*u)
        z = -.503+.174*v*cos(tau*u)
        return x, front(x,z)+.0018-.083*(1-v*v)**2, z

    def tint(x, y, z):
        w = sat((front(x,z)-y)*3.75)
        return mix(fur_color(x,y,z), rgb('ff9d9d'), w)

    for side in (-1,1):
        grid('Snack · full cheeks', 32, 12, plump, m['face'], node, color=tint)


def register(props, model):
    from forms import lathe, material, oval, pivot

    def root(name, parent=None):
        node = pivot('PROP · chore'+name, parent or model.body)
        props.nodes['chore'+name] = node
        return node

    m = model.m
    broom(root('Broom'), m)
    fallen_leaf(root('Maple'), m, 'red')
    fallen_leaf(root('Lime'), m, 'leaf')
    watering_can(root('Can'), m)
    seedling(root('Pot'), root('Stem'), root('Bloom'), m)
    cheeks(root('Cheeks', model.head), m)
    water = material('Rain · azure', '38bdff', .21, .47, emissive=.235)
    for i in range(3):
        node = root('Drop'+str(i))
        lathe('Rain · bead', [(.001,-.079),(.069,-.063),(.074,-.004),(.035,.06),
              (.001,.143)], water, node, n=14)
        oval('Rain · glint', (-.024,-.057,-.011), (.017,.009,.028),
             m['china'], node, rings=6)


def span(f, a, b, c, d):
    """Ease in, hold, then ease out."""
    return ease(f,a,b)*(1-ease(f,c,d))


def pulse(f, apex, width):
    return ease(width-abs(f-apex), 0, width)


def reach(start, end, u, side):
    """Sweep the paws around the skirt instead of through the belly."""
    if not u or u == 1:
        return end if u else start
    a = atan2(-start[1], side*start[0])
    b = atan2(-end[1], side*end[0])
    r = (1-u)*hypot(*start[:2])+u*hypot(*end[:2])+.037*sin(pi*u)
    theta = a+(b-a)*u
    return (r*cos(theta)*side, -r*sin(theta), start[2]+(end[2]-start[2])*u)


def sweep(p, f):
    ready = span(f, 0,5,40,46)
    active = span(f, 4,7,36,40)
    # Two strokes in the same direction. The second, faster one flicks a
    # leaf into the air. Lift the straw clear of the ground on the return.
    drive = ease(f,8,16)-ease(f,17,23)+ease(f,24,30)
    lift = .111*pulse(f,20,3.7)+.058*pulse(f,6,2.7)
    settle = pulse(f,15,5)+pulse(f,29,4)
    proud = pulse(f,37,7.5)
    rx, ry = .455-.195*drive, .838-.623*drive
    dx, dy, dz = cos(rx)*sin(ry), -sin(rx), cos(rx)*cos(ry)
    tip = (.096-.065*drive-1.372*dx, -1.176-1.372*dy-.357*lift,
           .189-.100*drive+lift)

    def grip(height, side=0):
        return (tip[0]+height*dx+.036*side, tip[1]+height*dy+.046*abs(side),
                tip[2]+height*dz)

    gap = .112+.117*active
    p.left = reach(p.left, grip(GRIP-gap,-1), ready,-1)
    p.right = reach(p.right, grip(GRIP+gap-(.132*drive+.51*lift)*active,1), ready,1)
    if 4 <= f <= 40:
        p.hold('choreBroom', grip(GRIP), ry, rx=rx, size=max(.00001,active))
    for j, (kind,start) in enumerate([('Maple',10), ('Lime',25)]):
        fly = sat((f-start-4.)/9.)
        follow = ease(f,start,start+6.)
        size = span(f,start-6,start-3,start+9,start+13)
        if start-6 <= f <= start+13:
            point = (-.51+.542*follow+.989*fly-.172*fly**4, -.59-.338*follow-.015*fly,
                     .135+.113*follow+.522*4*fly*(1-fly))
            p.hold('chore'+kind, point, .061+fly*(pi+j), rx=.75+.98*fly,
                   rz=-.237+4.6*fly, size=max(.00001,size))
    p.squash += -.037*settle+.024*proud
    p.turn = -.158*ready+.224*drive*ready
    p.pitch = .178*ready-.084*drive*ready-.221*proud
    p.yaw += (-.152+.308*drive)*ready-.071*proud
    p.tilt += (-.087+.173*drive)*ready-.181*proud
    p.brow = -.038*settle+.064*proud
    p.look = (-.74+1.59*drive)*ready
    p.look_z = -.97*active
    p.blink_l = p.blink_r = max(pulse(f,19,2), sat(1.55*proud))
    p.pout = 7 < f < 29
    p.happy = proud
    p.curl += .096*settle-.107*proud
    p.swing += (-.216+.419*drive)*ready
    p.flutter += .142*pulse(f,32,3)-.085*settle


def can(f):
    """Pose of the pail and its two grips at any instant of the pour."""
    tip = span(f, 8,14,23,29)
    nod = .031*cos(1.14*f)*tip
    ry, rz = -.063-.795*tip+nod, -.233-.351*tip
    pos = (-.034-.103*tip,-1.162, .892+.12*tip+nod)
    def local(point):
        x, y, z = point
        xz = x*cos(ry)+z*sin(ry)
        return (pos[0]+xz*cos(rz)-y*sin(rz), pos[1]+xz*sin(rz)+y*cos(rz),
                pos[2]+z*cos(ry)-x*sin(ry))
    return pos, ry, rz, local


def water(p, f):
    hold = span(f, 0,5,31,37)
    size = span(f, 4,7,28,32)
    pour = span(f, 8,14,24,30)
    admire = pulse(f,36,7.8)
    smile = pulse(f,40,5.7)
    pos, ry, rz, local = can(f)
    present = span(f,30,35,41,46)
    p.left = reach(p.left, (-1.205,-.473,1.321), present,-1)
    p.right = reach(p.right, (1.227,-.348,1.06), present,1)
    p.left = reach(p.left, local((-.121-.04*size,.04,.11+.22*size)), hold,-1)
    p.right = reach(p.right, local((.121+.341*size,.089,.11-.178*size)), hold,1)
    if 4 <= f <= 32:
        p.hold('choreCan', pos, ry, rz=rz, size=max(.00001,size))
    p.squash += -.041*pour+.022*admire
    p.yaw += -.234*hold-.421*admire
    p.tilt += -.093*pour+.153*smile
    p.pitch += .102*hold+.123*pour+.127*admire-.085*smile
    p.look = -.91*max(hold,admire)
    p.look_z = -.95*max(hold,admire)
    p.twinkle = 32 <= f < 36
    p.oh = max(pour, span(f,31,33,35,37))
    p.brow = .077*admire-.024*pour
    p.blink_l = p.blink_r = max(pulse(f,9,2.4), sat(1.85*smile))
    p.happy = smile
    p.blush = smile > .43
    p.swing += -.163*pour+.108*admire
    p.curl += .103*admire
    p.flutter += .127*smile+.064*sin(.89*f)*pour

    # Keep the pot fixed while the torso squashes. Scale the stem about
    # its root and put the flower on the moving tip, opening it last.
    planted = span(f, 2,6,42,47)
    x, y, z = -.788*p.squash**.32, -.263*p.squash**.15, .038/p.squash
    soil = z+.234*planted
    if 2 <= f <= 47:
        p.hold('chorePot', (x,y,z), size=max(.00001,planted))
        growth = (.208+.792*ease(f,21,35)+.062*pulse(f,35,2.8))*planted
        p.hold('choreStem', (x,y,soil), size=max(.00001,growth))
        bloom = (ease(f,31,36)+.166*pulse(f,36,2.6))*(1-ease(f,42,45))
        if f >= 31:
            p.hold('choreBloom', (x+BUD[0]*growth,y+BUD[1]*growth,soil+BUD[2]*growth),
                   -.26+.12*smile, rx=-.132, rz=.116, size=max(.00001,bloom))

    # A drop keeps the spout position at its release, even as the can rocks.
    for i in range(6):
        source = 12+2.4*i
        u = (f-source)/5.8
        if 0 < u <= 1+1/5.8:
            u = sat(u)
            a,b,h = can(source)[3](SPOUT)
            drop = (a+(x-a)*u-.082*sin(pi*u), b+(y-b)*u, h+(soil-h)*(.22*u+.78*u*u))
            p.hold('choreDrop'+str(i%3), drop, .22, rx=-.31,
                   size=max(.00001,span(u,0,.19,.79,1)))


def snack(p, f):
    reach_in = span(f, 1,6,30,37)
    glance = pulse(f,5,4.8)
    lift = span(f,9,14,16,20)+span(f,19,23,24,28)
    bite = pulse(f,15,2.9)+pulse(f,24,2.4)
    chew = pulse(f,18,2.1)+pulse(f,26,1.9)+pulse(f,29,1.8)
    caught = pulse(f,28,3.9)
    delight = pulse(f,34,5)
    p.squash += -.037*bite+.033*caught+.022*delight
    p.yaw += -.249*glance+.109*reach_in+.152*caught
    p.pitch += .104*reach_in+.104*lift+.048*bite-.215*caught-.123*delight
    p.tilt += -.09*glance+.087*chew+.109*caught-.174*delight
    p.look = -.91*glance+.74*caught
    p.look_z = -.88*reach_in+.91*caught
    p.brow = .044*glance+.088*caught+.067*delight-.038*bite
    p.blink_l = p.blink_r = max(sat(1.97*bite), sat(1.56*delight))
    p.gasp = 11 <= f < 15 or 21 <= f < 24
    p.pout = 16 <= f < 21 or 24 <= f < 27
    p.oh = .65*chew
    p.startled = 27 <= f < 31
    p.happy = delight
    p.blush = 15 <= f < 37
    p.flutter += -.13*bite+.144*chew+.203*caught
    p.curl += .113*bite-.079*delight
    p.swing += -.071*glance+.121*caught

    # Turn the strawberry point up for two nibbles, then pull the paws
    # apart on the little double take at the end.
    size = (.963-.398*ease(f,15,17))*span(f,5,9,23,25)
    x = -.043+.04*lift+.026*chew
    y = -1.113-.166*lift-.061*span(f,10,14,15,18)-.017*pulse(f,15,1.45)
    z = .924+.363*lift+.038*bite+.096*ease(f,17,23)
    if 5 <= f <= 25:
        p.hold('strawberry', (x,y,z), -.142+2.653*ease(f,8,14), size=max(.00001,size))
    if 15 <= f <= 31:
        puff = (.71+.29*chew)*span(f,15,17,20,21)+(.65+.35*chew)*span(f,23,25,29,31)
        p.hold('choreCheeks', (0,.085*(1-puff),0), size=1 if f<31 else .00001)
    gap = .137+.221*size+.284*caught
    palm = span(f,21,23,25,28)
    left = (x-gap+.042*palm,y+.112-.071*palm,z-.028-.129*palm+.072*caught)
    right = (x+gap-.034*palm,y+.112-.071*palm,z-.028-.119*palm+.072*caught)
    p.left = reach(p.left,left,reach_in,-1)
    p.right = reach(p.right,right,reach_in,1)


def act(p, name, t):
    if name == 'sweep':
        sweep(p, t*48)
    elif name == 'water':
        water(p, t*48)
    elif name == 'snack':
        snack(p, t*40)
    else:
        raise ValueError(name)
