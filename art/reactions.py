"""Non-cursor clips for the opt-in companions.

Loops sample [0,1) at 20 Hz. Single-shot reactions preserve a quiet tail.
Side and diagonal travel are mirrored for rightward motion. Vertical gestures
face the viewer so nearly vertical travel never makes her flip from side to side.
"""
from math import cos, sin, tau

from motion import arc, ease, pulse, sat


def stride(p, t, run):
    """Out-of-phase foot and arm swings with two distinct ground contacts."""
    a = tau*t
    f, k = sin(a), cos(a)
    step = .269 if run else .182
    high = .186 if run else .123
    bounce = f*f
    # The foot approaches from the back (+Y), passes up and forward (-Y)
    # and supports the body while the other leg moves through.
    p.foot_l, p.foot_r = high*max(0, f), high*max(0, -f)
    p.kick_l, p.kick_r = step*k, -step*k
    # The forward-tilted torso otherwise pivots the extended foot below the
    # floor on contact. Compensate its height before adding the flight arc.
    # One quiet compression on contact, one round flight arc per step.
    # Lift and nod are staggered to keep the cheeks from bobbing rigidly.
    flight = 1 - (1-bounce)**2
    p.jump = .112+.096*flight if run else .017*bounce
    p.turn = (-1.012 if run else -.829)+(.045 if run else .044)*k
    p.lean = (-.022 if run else -.012)+.014*cos(a*2-.32)
    p.forward = (.373 if run else .037)+(.022 if run else .012)*cos(2*a-.28)
    p.dx = .588 if run else .061
    p.tilt = (.037 if run else .028)*sin(a-.375)
    p.yaw = (.144 if run else .067)-.043*cos(a-.33)
    p.pitch = (-.176 if run else -.064)+(.042 if run else .018)*cos(2*a-1.14)
    p.look, p.look_z = -.69, .285
    p.squash = 1.+(.041 if run else .025)*(bounce-.5)
    p.swing = (.31 if run else .176)*sin(a-.81)
    p.curl = .092*sin(2*a-1.37)+.045*k
    p.flutter = (.138 if run else .093)*sin(2*a-1.67)
    p.blink_l = p.blink_r = 0
    p.happy = .88 if run else 0.
    p.brow = .025*bounce
    # At a full sprint both paws trail behind the shoulder line.
    if run:
        p.left = (-.934, .502-.081*k, .935+.068*sin(a-.24))
        p.right = (.934, .502+.081*k, .935-.068*sin(a-.24))
    else:
        p.left = (-1.014, -.146-.404*k, .731+.148*k*k+.109*k)
        p.right = (1.014, -.146+.404*k, .731+.148*k*k-.109*k)


def incline(p, t, up, diagonal):
    """Lead the path with eyes and nose, then shoulders, paws and fabric.

    Match the foot cycle in stride() so that turning through a diagonal can
    keep the same supporting foot, even when the playback rate changes.
    """
    a = tau*t
    f, k = sin(a), cos(a)
    swish = sin(a-.61)
    bounce = f*f
    p.turn = (-.735 if diagonal else 0.)+.063*k
    p.look = -.8 if diagonal else -.18*k
    p.look_z = .92 if up else -.91
    p.yaw = (.073 if diagonal else 0.)-.071*k
    p.tilt = .043*sin(a-.33)
    p.lean = .034*f
    p.blink_l = p.blink_r = 0.
    p.swing = (.226 if up else .276)*swish
    p.flutter = .139*sin(2*a-1.44)+(.084 if up else -.083)
    p.curl = .166*sin(2*a-1.13)-.035*k
    p.foot_l, p.foot_r = .159*max(0, f), .159*max(0, -f)
    p.kick_l, p.kick_r = .239*k, -.239*k
    if up:
        # Up: keep both soles light, and let the hand that reaches up trail
        # the lifted heel by a fraction of a beat.
        p.jump = .053+.081*bounce
        p.forward = (-.039 if diagonal else -.074)+.032*cos(2*a)
        p.dx = -.067 if diagonal else 0.
        p.pitch = (-.254 if diagonal else -.216)+.032*sin(2*a-1.27)
        p.squash = 1+.053*(bounce-.5)
        p.happy = .76 if diagonal else 0.
        p.oh = 0. if diagonal else .87
        p.brow = .043+.02*bounce
        reach = .389*swish
        p.left = (-1.174, -.477-.206*k, 1.432+reach)
        p.right = (1.174, -.477+.206*k, 1.432-reach)
    else:
        # Down: weight over the toes, with two distinct silhouettes. Open
        # arms balance the long diagonal glide. Tuck them for a vertical dip.
        p.jump = .112+.045*bounce
        p.forward = (.277 if diagonal else .208)+.033*cos(2*a)
        p.pitch = (.031 if diagonal else .131)+.042*sin(2*a-.85)
        p.dx = .452 if diagonal else 0.
        p.squash = .986+.04*(bounce-.5)
        p.happy = .92 if diagonal else 0.
        p.brow = .024*bounce
        if diagonal:
            p.left = (-1.328, .236-.139*k, 1.323+.179*swish)
            p.right = (1.328, .236+.139*k, 1.323-.179*swish)
            p.lean -= .056
        else:
            p.left = (-.477, -.878-.066*k, .846+.175*swish)
            p.right = (.477, -.878+.066*k, .846-.175*swish)
            p.tilt += .078


def suspended(p, t):
    """Pendulum motion about the crown. Feet lag, ears and hem overshoot."""
    a = tau*t
    pull = sin(a)
    kick = sin(2*a-.57)
    p.lean = -.265*pull
    p.tilt = -.088*sin(a+.48)
    p.turn = -.229+.197*sin(a-.17)
    p.yaw = -.044-.117*sin(a-.492)
    p.pitch = -.244+.091*cos(2*a-.66)
    p.forward = .061+.072*cos(a-.31)
    p.dx = .81*pull+.073*cos(a+.21)
    p.jump = .133-.053*cos(a*2)
    p.squash = .998+.013*cos(2*a-.41)
    p.kick_l, p.kick_r = .319*kick, -.319*kick
    p.foot_l, p.foot_r = .187*max(0,kick), .187*max(0,-kick)
    p.left = (-1.227, -.301-.13*pull, 1.728+.24*sin(a*2-.22))
    p.right = (1.227, -.301+.13*pull, 1.728-.24*sin(a*2-.22))
    p.brow, p.worry = .081+.018*kick, -.223
    p.oh = .94
    p.look, p.look_z = -.54-.32*pull, .94
    p.blink_l = p.blink_r = sat(1.6*pulse(t,.679,.069))
    p.swing = .361*sin(a-.636)
    p.flutter = .201*sin(2*a-.97)
    p.curl = .198*sin(a-.902)


def settle(p, t):
    """Short drop, compression, smaller ballistic hop and quiet recovery."""
    down = 1.-ease(t,0,.224)
    hit = pulse(t,.248,.142)
    spring = arc(t,.303,.286)
    soft = pulse(t,.601,.113)
    recover = ease(t,.388,.692)-ease(t,.767,.966)
    p.jump = .133*down+.087*spring
    p.squash = 1.+.009*down-.111*hit+.031*spring-.049*soft
    p.turn = -.217*down
    p.tilt = .093*hit-.084*spring+.047*soft
    p.lean = .027*hit-.029*soft
    p.forward = .049*down+.076*hit-.062*spring+.029*soft
    p.pitch = -.16*down+.119*hit-.113*spring+.07*soft
    p.blink_l = p.blink_r = sat(1.32*hit+1.45*recover)
    p.squeeze = .15 < t < .35
    p.happy = recover
    p.oh = down
    p.brow = .061*down-.037*hit+.044*recover
    p.look_z = .85*down
    p.foot_l, p.foot_r = .052*down, .129*spring
    p.kick_l, p.kick_r = -.137*down, .099*down+.126*spring
    spread = .767*down+.364*hit+.627*spring+.173*soft
    p.left = (-1.094-.127*spring, -.224-.147*down, .748+spread)
    p.right = (1.094+.127*spring, -.224-.147*down, .748+spread)
    p.flutter = -.282*hit+.173*spring-.093*soft
    p.curl = .223*hit-.126*spring+.074*soft
    p.swing = .252*sin(4*tau*t)*(1-ease(t,.18,.723))


def float_prop(p, name, t, start, span, side, height, size):
    """A small three-dimensional reaction floats up, easing into the loop seam."""
    u = (t-start) % 1/span
    if u >= 1. or u < 1.e-6:
        return
    growth = ease(u, 0., .185)*(1-ease(u, .694, 1.))
    if growth < .004:
        return
    x = side*(1.136+.332*sin(u*2.42)+.069*u)
    z = height+1.073*u
    p.hold(name, (x, -.324, z), -.237*side+.38*sin(u*4.72),
           rz=.18*cos(u*4.66), size=size*growth)


def act(p, name, t):
    a = tau*t
    s, c = sin(a), cos(a)
    if name in ('walk', 'run'):
        stride(p, t, name == 'run')
    elif name in ('rise','dive','climb','glide'):
        incline(p, t, name in ('rise','climb'), name in ('climb','glide'))
    elif name == 'tug':
        suspended(p, t)
    elif name == 'land':
        settle(p, t)
    elif name == 'brake':
        # Head catches up a few frames after the leading foot has planted.
        carry = 1-ease(t, .091, .764)
        skid = pulse(t, .266, .255)
        recoil = pulse(t, .506, .229)
        land = pulse(t, .674, .127)
        coast = 1-ease(t, .0, .291)
        p.forward = .267*coast-.117*skid
        p.turn = -.874*carry
        p.lean = -.079*carry+.247*skid-.042*land
        p.tilt = -.221*skid+.124*recoil
        p.yaw = .085*carry-.226*skid+.119*recoil
        p.pitch = -.162*skid+.142*land
        p.squash = 1.-.089*skid+.03*recoil-.051*land
        p.jump = .101*arc(t, .328, .296)
        p.dx = .43*coast-.16*skid+.068*recoil
        p.kick_l, p.kick_r = -.308*skid, -.192*skid
        p.foot_l, p.foot_r = .131*skid, .062*skid
        p.left = (-1.068, -.224-.481*carry+1.132*coast, .747+.649*skid)
        p.right = (1.068, -.224+.641*carry, .747+.435*skid+.148*recoil)
        p.startled = .06 <= t < .357
        p.squeeze = .357 <= t < .66
        p.blink_l = p.blink_r = float(p.squeeze)
        p.oh = float(p.squeeze)
        p.brow = .071*skid-.029*recoil
        p.flutter = .334*sin(2*a-.67)*carry
        p.curl = .284*skid-.164*recoil
        p.swing = .256*sin(a-.54)*carry
    elif name == 'joy':
        # A compact anticipation, a hop and a weighty landing. The heart
        # remains in the air for a beat after the paws come down.
        crouch = pulse(t, .09, .09)
        rise = arc(t, .156, .418)
        land = pulse(t, .606, .095)
        stretch = pulse(t, .233, .088)
        open_arms = ease(t, .078, .308)-ease(t, .479, .793)
        p.squash = 1-.087*crouch+.035*stretch-.079*land+.022*pulse(t,.721,.113)
        p.jump = .196*rise
        p.tilt = -.076*crouch+.165*rise-.094*land
        p.pitch = .123*crouch-.178*rise+.101*land
        p.yaw = -.09-.227*rise+.096*land
        p.flutter = .226*sin(3*a-1.47)*(rise+land)
        p.swing = .238*sin(2*a-1.64)*(rise+land)
        p.curl = -.162*rise+.148*land
        p.foot_l, p.foot_r = .044*rise, .163*rise
        p.kick_l, p.kick_r = -.124*rise, .237*rise
        p.happy = sat(2.52*pulse(t,.406,.383))
        p.blink_l = p.blink_r = sat(2.3*pulse(t,.392,.384))
        p.blush = .18 < t < .783
        p.brow = .058*rise
        p.left = (-1.075-.213*open_arms, -.22-.31*crouch, .73+.86*open_arms)
        p.right = (1.075+.212*open_arms, -.22-.31*crouch, .73+.695*open_arms)
        float_prop(p, 'heart', t, .054, .909, -1, 1.947, .981)
    elif name == 'shy':
        # The eyes turn away before the shoulders follow.
        hide = ease(t, .043, .282)-ease(t, .659, .953)
        bob = pulse(t, .422, .159)+.64*pulse(t, .614, .116)
        p.yaw = -.092+.437*hide
        p.look = .895*hide
        p.look_z = -.669*hide
        p.pitch = .107*hide+.117*bob
        p.tilt = -.231*hide+.072*bob
        p.squash = 1-.032*hide-.036*bob
        p.blink_l = p.blink_r = sat(1.863*pulse(t,.468,.37))
        p.blush = .125 < t < .884
        p.happy = .76*bob
        p.brow = .043*hide
        p.worry = .481*hide
        p.turn = .143*hide
        p.left = (-1.075+.668*hide, -.231-.856*hide, .713+.962*hide)
        p.right = (1.075-.212*hide, -.231-.661*hide, .713+.996*hide)
        p.kick_r, p.foot_r = -.196*hide, .096*hide
        p.flutter = .213*sin(3*a-.854)*hide
        p.curl = .263*hide
        p.swing = -.276*hide
        float_prop(p, 'sakura', t, .102, .569, -1, 2.122, 1.039)
        float_prop(p, 'daisy', t, .281, .587, -1, 1.975, .853)
    elif name == 'nap':
        # Long, uneven breathing. One short twitch in the ear at the top
        # of the second breath, followed by the head sinking back down.
        nod = pulse(t, .26, .265)+.43*pulse(t, .785, .196)
        dream = pulse(t, .637, .092)
        p.sleep = True
        p.blink_l = p.blink_r = 1.
        p.squash = .958+.021*cos(2*a)-.035*nod
        # Settle into the shoulder on the same breath as the deep tilt.
        # A fixed neck height pulls the raised cheek off the far shoulder.
        p.neck_drop = .043*nod
        p.tilt = -.21-.132*nod+.093*dream
        p.yaw = .109-.052*nod-.113*dream
        p.pitch = .138+.146*nod-.123*dream
        p.brow = -.016+.026*cos(2*a)
        p.oh = .56*pulse(t,.29,.167)
        p.left = (-.419, -.887, .903-.053*nod)
        p.right = (.259, -.942, .887-.053*nod)
        p.flutter = .049*sin(2*a-.49)+.293*dream
        p.curl = -.154*nod
        p.swing = -.075*nod
    elif name == 'curious':
        a1 = ease(t,.08,.239)-ease(t,.37,.519)
        a2 = ease(t,.426,.568)-ease(t,.738,.971)
        ear = pulse(t,.127,.081)+pulse(t,.511,.089)
        p.look = -pulse(t,.149,.156)+pulse(t,.508,.167)
        p.look_z = .763*a1-.746*a2
        p.turn = -.212*a1+.293*a2
        p.yaw = -.371*a1+.365*a2
        p.tilt = -.211*a1+.248*a2
        p.pitch = -.129*a1+.107*a2
        p.brow = .061*a1+.045*a2
        p.worry = .489*a2
        p.oh = .71*a1
        p.pout = a2 > .34 and t < .661
        p.happy = .87*pulse(t, .802, .206)
        p.squash += .027*a1-.034*a2
        p.flutter += .289*ear
        p.blink_l = p.blink_r = sat(1.65*pulse(t,.422,.067))
        p.left = (-1.074, -.239-.198*a1, .773+.427*a1)
        p.right = (1.074-.63*a2, -.24-.658*a2, .747+.515*a2)
        # A butterfly passes behind the ears and descends on the other side.
        # These three pivots keep wingbeats independent of the head rotation.
        u = ease(t,.176,.677)
        v = ease(t,.014,.131)-ease(t,.789,.944)
        if v > .001:
            x = -1.446+2.967*u+.094*sin(3*a)
            y = -.271+1.83*pulse(t,.427,.233)
            z = 2.529+.795*pulse(t,.318,.252)-.47*a2+.135*cos(4*a)
            pos = (x,y,z)
            turn = .297*sin(3*a)
            p.hold('butterfly',pos,turn,size=v)
            for side,wing in ((-1,'wingL'),(1,'wingR')):
                p.hold(wing,pos,turn,rz=side*(.591+.573*cos(8*a)),size=v)
    elif name == 'dance':
        # Sway left and right with a counter-rotating skirt, each foot
        # grounded in turn. Flower petals follow an independent beat.
        rock, step = sin(2*a), cos(2*a)
        p.turn = .413*s
        p.lean = .058*rock
        p.dx = .077*s
        p.tilt = .172*rock
        p.yaw = -.191*s
        p.pitch = -.078+.061*step
        p.squash = 1.+.034*cos(4*a)
        p.foot_l, p.foot_r = .169*max(0,rock), .169*max(0,-rock)
        p.kick_l, p.kick_r = -.188*max(0,rock), -.188*max(0,-rock)
        p.left = (-1.203, -.278-.192*step, 1.104+.45*rock)
        p.right = (1.203, -.278+.192*step, 1.104-.45*rock)
        p.flutter = .122*sin(4*a-.68)
        p.curl = .162*sin(2*a-.741)
        p.swing = -.371*sin(2*a-.413)
        p.happy = .72+.24*rock
        p.blink_l = p.blink_r = sat(.76-.81*cos(a-.34)+.149*rock)
        float_prop(p,'sakura',t,.049,.492,-1,2.235,1.174)
        float_prop(p,'daisy',t,.553,.476,1,2.158,1.017)
    elif name == 'inspect':
        # Lower to the bloom, study the petals, then look back to the viewer.
        bend = ease(t,.091,.346)-ease(t,.564,.784)
        found = pulse(t,.832,.155)
        sniff = pulse(t,.368,.092)+pulse(t,.508,.087)
        # The weight shifts over the near foot before her nose reaches
        # the flower. Share the bow with the hips so the far cheek stays
        # seated on the collar at both peaks of the sniff.
        p.forward = .064*bend+.019*sniff
        p.lean = -.072*bend
        p.pitch = .032+.139*bend+.047*sniff-.114*found
        p.tilt = -.079-.113*bend+.203*found
        p.yaw = -.085-.291*bend+.155*found
        p.foot_l = .016*bend
        p.look = -.945*bend
        p.look_z = -1.*bend
        p.squash = 1.-.058*bend-.017*sniff+.027*found
        # Two short inhales. Keep the eyelids down through the pause
        # between sniffs, then open on the lift before the smiling blink.
        rest = ease(t, .239, .329)-ease(t, .546, .642)
        p.sleep = .238 <= t < .647
        p.blink_l = p.blink_r = max(rest, sat(1.87*found))
        p.happy = .947*found
        p.brow = -.024*sniff+.048*found
        p.flutter += .137*sniff
        x = -.917+.209*bend
        z = 1.309+.219*bend-.093*sniff
        p.hold('wildflower',(x,-1.149,z),-.237+.13*bend,rx=-.127)
        p.left = (x+.101,-1.039,z-.378)
        p.right = (1.081-.262*bend,-.25-.408*bend,.748+.174*bend)
    elif name == 'sing':
        # Articulate four vowels in a bar, closing the lips on the rests.
        beat = cos(4*a-.217)
        hold = pulse(t,.578,.241)
        song = .5-.5*beat
        p.yaw = .337*s-.066
        p.tilt = -.123*s+.042*sin(2*a)
        p.pitch = -.081-.149*hold+.081*beat
        p.dx = .063*s
        p.lean = .048*s
        p.squash = 1.+.025*song+.015*hold
        p.close(sat(2.16*pulse(t,.595,.317)))
        p.sleep = .09 < t < .515
        p.blink_l = p.blink_r = max(p.blink_l,.61*pulse(t,.285,.126))
        p.oh = float(song > .48 and .226 < t < .477)
        p.gasp = song > .342 and (.042 < t < .224 or .516 < t < .708)
        p.happy = float(.487 < t < .942)
        p.brow = .049*song
        p.left = (-1.112-.051*s,-.232,.84-.207*s+.143*song)
        p.right = (1.112+.051*s,-.232,.84+.207*s+.143*song)
        p.flutter += .086*sin(4*a-.61)
        p.swing += .148*s
        float_prop(p,'chime',t,.046,.479,-1,2.046,1.246)
        float_prop(p,'bell',t,.492,.482,1,2.143,1.176)
    elif name in ('sweep', 'water', 'snack'):
        import chores
        chores.act(p, name, t)
    else:
        import feelings
        feelings.act(p, name, t)
