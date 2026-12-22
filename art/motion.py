"""Twenty frames per second, periodic poses. Times below are fractions of a loop.

The cursor hotspot never enters these calculations. Only the companion moves.
Keep animation logic separate from Blender so loop closure can be unit tested.
"""
from dataclasses import dataclass, field
from math import sin, cos, tau, pi, sqrt


def pulse(t, peak, half_width):
    """Periodic cosine bell with zero velocity at both ends."""
    d = abs((t-peak+.5) % 1-.5) / half_width
    return (.5+.5*cos(pi*d)) if d < 1 else 0.


def sat(x):
    return max(0., min(1., x))


def ease(t, a, b):
    u = sat((t-a)/(b-a))
    return u*u*(3-2*u)


def arc(t, start, length):
    """Ballistic jump, with stationary intervals before and after takeoff."""
    u = (t-start) % 1 / length
    return max(0, 4*u*(1-u))


@dataclass
class Pose:
    dx: float = 0.
    depth: float = 0.
    jump: float = 0.
    squash: float = 1.
    turn: float = 0.
    lean: float = 0.
    forward: float = 0.
    pitch: float = 0.
    neck_drop: float = 0.
    tilt: float = 0.
    yaw: float = 0.
    look: float = 0.
    look_z: float = 0.
    brow: float = 0.
    worry: float = 0.
    blink_l: float = 0.
    blink_r: float = 0.
    sleep: bool = False
    squeeze: bool = False
    startled: bool = False
    pout: bool = False
    frown: bool = False
    chatter: int = 0
    scowl: bool = False
    twinkle: bool = False
    gasp: bool = False
    blush: bool = False
    happy: float = 0.
    oh: float = 0.
    left: tuple = (-1.193, -.157, .758)
    right: tuple = (1.193, -.157, .758)
    foot_l: float = 0.
    foot_r: float = 0.
    kick_l: float = 0.
    kick_r: float = 0.
    curl: float = 0.
    swing: float = 0.
    flutter: float = 0.
    props: dict = field(default_factory=dict)
    rotor: float = 0.

    def hold(self, name, xyz, ry=0, *, rx=0, rz=0, size=1):
        self.props[name] = (xyz, (rx, ry, rz), size)

    def close(self, amount):
        self.blink_l = self.blink_r = max(self.blink_l, amount)


def pose(name, t):
    a = tau*t
    s, c = sin(a), cos(a)
    beat = .5-.5*c
    twice = sin(2*a)
    p = Pose()
    p.squash += .012*s
    p.yaw = -.082+.039*c
    p.tilt = -.028+.032*s
    p.left = (-1.171-.041*s, -.224, .732+.038*s)
    p.right = (1.171+.041*s, -.224, .732+.038*s)
    blink_time = .67+.014*(sum(map(ord, name))%17)
    p.close(min(1, pulse(t, blink_time, .066)*1.55))
    p.curl = sin(a-.53)*.047
    p.swing = .072*sin(a-.74)
    p.flutter = .052*sin(a-.24) + .118*pulse(t, .83, .073)
    if name == 'arrow':
        # Lead with the eyes, lift the arm, wave twice and look toward the tool.
        # A pendulum arc keeps the fingertips visible clear of the cheek.
        raise_arm = sat(1.42*pulse(t, .183, .371))
        wave = pulse(t, .19, .098) + pulse(t, .361, .095)
        glance = pulse(t, .737, .219)
        p.tilt = .038+.092*raise_arm-.172*glance-.047*wave
        p.yaw = -.066+.112*raise_arm-.304*glance
        p.pitch = -.064*wave+.04*pulse(t, .507, .122)-.038*glance
        p.look, p.look_z = -.8*glance, .38*glance
        lift = 1.05*raise_arm+.629*wave
        angle = .552+lift
        p.left = (-.707-.583*sin(angle), -.228-.239*raise_arm, 1.263-.626*cos(angle))
        p.right = (1.079-.021*s, -.214, .712+.058*s)
        p.happy = pulse(t, .236, .187)
        p.brow = .035*wave
        p.blink_l = max(p.blink_l, sat(pulse(t, .205, .076)*1.58))
        p.squash += .019*raise_arm-.02*pulse(t, .5, .092)
        p.swing += .1*wave
        p.flutter += .092*sin(4*a-.57)*raise_arm
        p.foot_r = .073*raise_arm
        p.kick_r = -.103*raise_arm
        p.dx = .033*raise_arm
    elif name == 'link':
        gift = pulse(t, .407, .322)
        p.tilt = .108-.237*gift
        p.yaw = -.1+.099*s
        p.squash += .029*gift
        p.jump = .087*arc(t, .25, .34)
        p.close(sat(2.2*pulse(t, .437, .218)))
        p.blush = gift > .57
        p.kick_r = -.132*gift
        p.foot_r = .074*gift
        p.swing += .113*sin(2*a-.41)*gift
        p.flutter += .154*sin(2*a-.71)*gift
        p.happy = .79*gift
        lift = .923+.25*gift
        p.left, p.right = (-.321, -.948, lift), (.312, -.948, lift)
        p.hold('heart', (0, -.984-.065*gift, lift+.014), .091*s, size=.93+.207*gift)
    elif name == 'text':
        # Scan the field guide, look up at the reader, then smile.
        read = ease(t, .08, .45)-ease(t, .46, .62)
        glance = pulse(t, .712, .279)
        p.pitch, p.tilt = .191-.266*glance, -.062+.176*glance
        p.yaw = -.239+.264*read+.174*glance
        p.look, p.look_z = -.78+1.53*read+.621*glance, -.902+1.43*glance
        p.blink_l = p.blink_r = max(sat(1.5*pulse(t,.116,.052)),sat(2.1*pulse(t,.748,.147)))
        p.brow = -.023+.067*glance
        # The book moves ahead of the head and rests on the left paw.
        opened = .83+.084*s-.125*glance
        p.left = (-.569, -.956, opened-.046)
        p.right = (.226+.828*glance, -.925+.636*glance, opened+.104+.131*glance)
        p.hold('book', (-.197-.16*glance, -1.004, opened), .042*s, rx=2.007+.141*glance)
    elif name == 'precision':
        aim = pulse(t, .495, .423)
        p.blink_r = sat(1.9*aim)
        p.yaw = -.217-.213*aim
        p.tilt = -.15*aim
        p.pitch = -.109+.114*aim
        p.brow = -.027*aim
        p.left, p.right = (-1.224, -.431, 1.148+.256*aim), (.723, -.648, .796+.134*aim)
        p.squash -= .042*aim
        p.look = -aim
        p.dx = -.093*aim
    elif name == 'move':
        # A short four-step march, changing the leading side mid-loop.
        foot, swing = sin(2*a), cos(2*a)
        p.foot_l, p.foot_r = max(0, foot)*.162, max(0, -foot)*.162
        p.kick_l, p.kick_r = .21*swing, -.21*swing
        p.left = (-1.039, -.17-.411*swing, .884+.215*swing)
        p.right = (1.039, -.17+.411*swing, .884-.215*swing)
        p.tilt, p.turn, p.yaw = -.071*foot, -.401*c+.067*swing, .12*s
        p.squash += .043*(foot*foot-.5)
        p.dx = .067*foot
        p.happy = .76
        p.pitch = -.042+.039*cos(4*a)
        p.flutter += .148*sin(4*a-.83)
        p.swing += .223*sin(2*a-.512)
    elif name == 'wait':
        nod = pulse(t, .385, .255)
        stir = pulse(t, .851, .124)
        p.sleep = True
        p.blink_l = p.blink_r = sat(1.27-1.48*stir)
        p.pitch = .066+.217*nod-.157*stir
        p.tilt = .125+.099*nod-.228*stir
        p.yaw = -.111+.147*stir
        p.brow = -.034+.078*stir
        p.oh = .53+.197*s+.292*stir
        p.left, p.right = (-.632, -.775, .763), (.28, -.968, 1.087+.085*nod)
        p.squash -= .055*nod
        p.flutter += .17*sin(4*a)*stir
    elif name == 'unavailable':
        stop = pulse(t, .382, .382)
        p.yaw = -.06+.343*sin(2*a)*stop
        p.oh, p.worry = .73*stop, .68
        p.blink_l = p.blink_r = sat(1.65*pulse(t, .547, .129))
        p.squeeze = True
        # A sharp protest on the second shake. Her paws come up
        # first, then her head tips back and her ears settle last.
        huff = pulse(t, .519, .144)
        p.gasp = .453 <= t <= .582
        p.pitch -= .23*huff
        p.forward -= .061*huff
        p.flutter += .179*pulse(t, .562, .114)
        # Lower the paws after saying no. The eyes stay downcast while
        # the mouth softens back to a W and the chin follows the glance.
        lower = pulse(t, .887, .291)
        nod = pulse(t, .91, .267)
        p.frown = lower < .32
        p.brow -= .042*stop+.064*lower
        p.worry += .32*lower
        p.look, p.look_z = .627*lower, -.762*lower
        p.turn += .203*nod
        p.pitch += .172*nod
        p.yaw += .272*lower
        p.tilt += .086*nod
        reach, depth = .58+.466*lower, -.836+.619*lower
        p.left = (-reach, depth, .953+.391*stop-.22*lower)
        p.right = (reach, depth, .953+.396*stop-.257*lower)
        p.squash += .059*huff-.031*stop-.019*nod
    elif name == 'help':
        think = pulse(t, .457, .389)
        p.tilt = -.127+.395*think
        p.pitch = -.134*think
        p.yaw = -.188-.163*think
        p.look, p.look_z = -think, think
        p.brow, p.worry = .031*think, .49
        p.left, p.right = (-.369-.059*think, -.916-.056*think, 1.067+.322*think), (1.076, -.227, .717)
        p.oh = .76*think
        p.pout = think < .45
        p.blink_l = p.blink_r = max(.521*pulse(t, .167, .149), p.blink_l)
        p.flutter -= .135*think
    elif name == 'ew':
        stretch = .5+.5*cos(a)
        d, z = .734+.625*stretch, .844+.338*stretch
        p.left, p.right = (-d, -.693+.526*stretch, z), (d, -.693+.526*stretch, z)
        p.yaw, p.tilt = .22*s, -.04*c
        p.squash -= .042*stretch
        p.happy = stretch
    elif name == 'ns':
        rise = arc(t, .29, .44)
        p.jump = .206*rise
        p.squash += -.087*pulse(t, .21, .109)+.024*rise-.054*pulse(t, .749, .089)
        p.left, p.right = (-1.126-.113*rise, -.297, .775+.762*rise), (1.126+.113*rise, -.297, .775+.762*rise)
        p.pitch = -.113*rise
        p.close(sat(1.7*pulse(t, .461, .18)))
        p.happy = .91*rise
        p.flutter -= .108*rise
    elif name in ('nwse', 'nesw'):
        side = -1 if name == 'nwse' else 1
        stretch = .5+.5*c
        p.lean = side*.055*stretch
        p.tilt = side*(.073+.152*stretch)
        p.yaw = side*(.153+.118*stretch)
        p.pitch = -.106*stretch
        p.dx -= side*.088*stretch
        p.look_z = stretch
        p.left = (-1.157, -.312, .889+(.672 if side < 0 else -.167)*stretch)
        p.right = (1.157, -.312, .889+(.672 if side > 0 else -.167)*stretch)
    elif name == 'grab':
        open_up = .5+.5*c
        d = .542+.563*open_up
        p.left, p.right = (-d, -.751, .928+.289*open_up), (d, -.751, .928+.289*open_up)
        p.tilt = .047*s
        p.pitch = -.17*open_up
        p.look_z = open_up
        p.happy = open_up
        p.squash -= .037*beat
    elif name in ('grabbing', 'no-drop'):
        keep = name == 'no-drop'
        lift = pulse(t, .428, .321)
        if keep:
            p.dx = .105*lift
            p.yaw = -.326+.179*twice
            p.worry, p.oh = .56, .72*lift
            # Close the worried lids downwards during the final blink.
            p.sleep = True
            p.pout = True
            p.startled = .335 < t < .533
            p.foot_l, p.foot_r = .131*max(0, s), .131*max(0, -s)
        else:
            p.close(sat(1.95*pulse(t, .41, .165)))
            p.happy = .81*lift
            p.blush = lift > .466
            p.pitch += .12*lift
            p.tilt = -.205*lift+.071
        z = .914+.153*lift
        p.left, p.right = (-.336, -.938, z), (.336, -.938, z)
        p.hold('strawberry', (0, -1.027, z+.017), -.161*s)
    elif name in ('zoom-in', 'zoom-out'):
        look = beat if name == 'zoom-in' else 1-beat
        p.yaw, p.pitch, p.tilt = -.071-.041*s, .06*look, -.047-.123*look
        p.blink_r = sat(1.95*pulse(t, .46 if name == 'zoom-in' else .931, .168))
        p.oh, p.brow = .686*look, .027*look
        p.squash += .018*look
        p.dx = -.033*look
        p.turn = -.107*(1-look)
        x, z = -.952+.356*look, 1.395+.915*look
        p.hold('lens', (x, -1.177, z), -.217+.131*look, size=.891+.181*look)
        p.left = (x-.124-.051*look, -1.092-.036*look, z-.427-.134*look)
        p.right = (1.065, -.223, .739)
    elif name == 'progress':
        p.left = (-.981, -.72, 1.096+.081*s)
        p.hold('wheel', (-1.125+.039*c, -.776, 1.605+.081*s), -.274+.081*c)
        p.rotor = 2*a
        p.yaw = -.305+.044*s
        p.look = -.74
        p.happy = .743+.177*c
        p.foot_r = .097*max(0, s)
        p.close(sat(2*pulse(t,.344,.141)))
        p.tilt += .117*s
    elif name in ('pen', 'picker'):
        pen = name == 'pen'
        dab = .5+.5*cos(3*a if pen else 2*a)
        x = -.663+.271*s
        z = .982+.126*dab+.083*c
        p.hold('pencil' if pen else 'brush', (x, -1.036, z), -.322+.137*s,
               rx=-.149, rz=-.11)
        p.left = (x-.074, -.961, z-.021)
        p.right = (.695, -.691, .802)
        p.yaw = -.235+.191*s
        p.pitch, p.tilt = .122-.057*dab, -.128+.094*c
        p.look_z, p.look = -.732, s
        p.brow = -.019*dab
    elif name == 'alternate':
        p.pitch, p.yaw, p.tilt = -.215*beat, -.245+.171*c, -.071
        p.left, p.right = (-1.172, -.441, .904+.728*beat), (1.104, -.247, .701)
        p.brow, p.oh = .037*beat, .774*beat
        p.look_z = .99
        p.gasp = beat > .812
        p.squash += .032*beat
        p.kick_r = .16*beat
        p.foot_r = .09*beat
    elif name == 'location':
        p.left = (-.974, -.621, 1.08+.057*twice)
        p.hold('banner', (-1.113-.09*twice, -.665, 1.594+.057*twice),
               -.211-.213*twice, size=.887)
        p.yaw = -.156+.303*s
        p.look = c
        p.happy = .99*beat
        p.tilt = -.103*c
    elif name == 'person':
        bow = pulse(t, .447, .307)
        p.pitch, p.tilt, p.yaw = .351*bow, -.076+.081*bow, -.129+.114*bow
        p.squash -= .066*bow
        p.close(sat(1.89*bow))
        p.sleep = True
        p.blush = bow > .73
        p.left, p.right = (-.137, -.899, .957), (.137, -.899, .957)
        p.happy = .718*(1-bow)
    elif name == 'copy':
        d = .127+.243*beat
        for m, sign in (('copy', -1), ('twin', 1)):
            p.hold(m, (d*sign, -.884-.064*sign, .897+.021*sign), sign*(.136+.1*beat))
        p.left, p.right = (-d-.197, -.831, .877), (d+.197, -.874, .893)
        p.yaw = .197*s
        p.happy = beat
    elif name == 'alias':
        rise = arc(t, .302, .365)
        p.jump = rise*.172
        p.turn = -.565*beat+.065
        p.yaw = .228*beat-.21
        p.tilt = .178*rise
        p.left = (-1.047, -.545, .798+.548*beat)
        p.right = (1.097, -.235, .809-.105*beat)
        p.foot_r = .079*rise
        p.close(sat(1.57*pulse(t, .48, .132)))
        p.happy = .871*rise
        p.squash -= .056*pulse(t, .242, .094)+.062*pulse(t, .701, .078)
    elif name in ('context', 'vertical-text', 'cell'):
        kind = {'context': 'menu', 'vertical-text': 'letter', 'cell': 'cell'}[name]
        p.hold(kind, (-.134, -.906, .921+.036*s), -.148, rx=-.091)
        p.left = (-.397, -.881, .887+.062*s)
        p.right = (.223, -.934, .889+.142*c)
        if name == 'cell':
            p.right = (.089+.108*s, -1.016, .895+.132*c)
        if name == 'vertical-text':
            p.right = (.584, -.712, .857)
            p.look_z = .309-1.25*beat
        p.pitch, p.yaw, p.tilt = .108-.068*c, -.137+.119*s, -.088+.07*s
        p.look = .652*s
    elif name == 'col':
        push = .5+.5*c
        p.turn, p.yaw = -.387-.201*push, .17
        p.tilt = -.16*push
        p.left, p.right = (-1.079, -.58, 1.115+.199*push), (.175, -.947, 1.018+.22*push)
        p.dx = -.111*push
        p.foot_r = .107*push
        p.squash -= .043*push
        p.squeeze = True
        p.pout = push > .34
        p.close(sat(1.81*pulse(t, .098, .146)))
    elif name == 'row':
        lift = .5+.5*c
        p.left, p.right = (-1.143, -.415, .747+.887*lift), (1.143, -.415, .747+.887*lift)
        p.squash += .052*(lift-.5)
        p.pitch = .115-.229*lift
        p.oh = .697*lift
        p.look_z = 1-2*beat
    elif name == 'scroll':
        p.tilt, p.yaw, p.pitch = .199*s, .233*s, -.164*c
        p.lean = .036*s
        p.dx = .046*s
        p.squash += .021*c
        p.left, p.right = (-1.102, -.335, .947+.24*s), (1.102, -.335, .947-.24*s)
        p.happy = .919
    elif name == 'erase':
        x = .268*sin(2*a)
        p.hold('eraser', (x, -.978, .848+.05*c), .193*s)
        p.left, p.right = (x-.355, -.856, .823+.05*c), (x+.355, -.856, .823+.05*c)
        p.look, p.look_z, p.yaw = twice, -.865, .215*twice
        p.tilt, p.pitch = .128*twice, .097
        p.squash -= .038*beat
    else:
        from reactions import act
        act(p, name, t)
        return p
    # Balance the head over the planted feet. At cursor sizes a head-only
    # tilt can push an ear into the active tool or beyond the outer border.
    # The walking and airborne clips above have their own weight transfers.
    p.lean -= .162*p.tilt
    if name in ('wait', 'help'):
        p.lean -= .067*p.tilt
    return p


def performance(state):
    """Pad each prop's entrance and exit with a hidden pose at the same pivot.

    The still frames mask tiny props, but workshop playback also samples
    between frames. Without these holds a disappearing prop would spend
    its last fractional frame racing through the head back to storage.
    """
    count = state['frames']
    samples = [pose(state['id'], i/count) for i in range(count)]
    loop = state.get('loop', True)
    visible = [set(sample.props) for sample in samples]
    for i, sample in enumerate(samples):
        # Carry an exit pose through the next hidden frame. When the gap is
        # a single frame, the previous pose wins, matching glTF STEP scale.
        for n in (i-1, i+1):
            if not loop and not 0<=n<count:
                continue
            n %= count
            for key in sorted(visible[n]-visible[i]):
                xyz, angles, _ = samples[n].props[key]
                sample.props.setdefault(key, (xyz, angles, .00001))
    return samples
