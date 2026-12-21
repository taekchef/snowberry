"""Short, interruptible gestures, sampled from the same rig as the cursor set.

All timing is in fractions of an individual performance. Nothing here moves
the cursor itself. The surrounding marks use their own three-dimensional
pivots so they survive scrubbing, rotation and export from the workshop.
"""
from math import cos, sin, tau, pi
from motion import arc, ease, pulse, sat


def register(props, model):
    """Defer Blender imports so the motion curves are testable in CPython."""
    from forms import bead, material, pivot, stroke
    from face import ink, outline, MOUTH_Z, front

    def node(name, parent=None):
        root = pivot('PROP · '+name, parent or model.body)
        props.nodes[name] = root
        return root

    # The cold mouth is not the longer, curved frown used for protesting.
    # Its corners make a soft triangle. Both shapes follow the muzzle
    # meridians, so the lower lip stays on the chin as it chatters.
    origin = (0, front(0, MOUTH_Z), MOUTH_Z)
    model.chattering = []
    for i, lip in enumerate((-.034,-.072)):
        jaw = pivot('CTRL · chilled '+str(i), model.head, origin)
        half = outline((0,.097),
                       (.031,.096,.043,.055,.116,.029),
                       (.183,.006,.265,-.009,.291,-.057),
                       (.314,-.109,.264,-.105,.204,-.091),
                       (.139,-.081,.071,lip,0,lip), steps=9)
        border = half + [(0,lip)] + [(-x,z) for x,z in half[:0:-1]]
        ink('Mouth · cold',jaw,origin,model.m['lip'],border,center=(0,-.009),
            rings=13,tuck=True,gap=.004)
        model.chattering.append(jaw)

    ice = material('Winter · blueberry', '3068ed', .61, .28, emissive=.15)
    # Tubes with rounded joints, rather than lengthwise smoothed splines.
    # A little thickness keeps the lower tremor visible at desktop scale.
    for i in range(4):
        root = node('chill'+str(i))
        h = .224 if i < 2 else .192
        s = -1 if i%2 else 1
        path = [(s*x, 0, h*z) for x,z in
                [(-.089,1.15), (.092,.605), (-.082,.066), (.106,-.475), (-.039,-1.14)]]
        for j, (a,b) in enumerate(zip(path,path[1:])):
            stroke('Winter · shiver', [a,b], .047, ice, root,
                   soften=False, resolution=1)
        for point in path:
            bead('Winter · corner', point, .0475, ice, root, 7)


    from face import IRIS_X, IRIS_Z, ellipse
    from forms import oval, lathe
    m = model.m
    sun = material('Lemon · glimmer', 'ffba10', .45, .28, emissive=.49)
    mist = material('Warm breath', 'bed3fc', .66, .25, emissive=.19)
    sea = material('Tear · seawater','38b8fc',.26,.44,emissive=.18)
    model.scowls, model.star_eyes = [], []
    for i,s in enumerate((-1,1)):
        x,z = s*IRIS_X, IRIS_Z
        anchor = (x,front(x,z),z)
        glare = pivot('CTRL · scowl '+str(i), model.head, anchor)
        # Inner corner points down, the outer lash is raised and outstretched.
        edge = outline((-.194,-.001),
                       (-.097,.010,.076,.104,.148,.128),
                       (.187,.147,.23,.136,.263,.191),
                       (.264,.128,.226,.079,.174,.042),
                       (.199,-.092,.124,-.183,.032,-.183),
                       (-.138,-.18,-.196,-.088,-.194,-.001))
        ink('Eye · protest',glare,anchor,m['dark'],edge,side=s,center=(0,-.06))
        ink('Eye · protest glint',glare,anchor,m['china'],ellipse(.051,.042,-.038,-.054),
            side=s,center=(-.038,-.054),gap=.012)
        model.scowls.append(glare)
        lid=model.eyes[i][0]
        star=pivot('CTRL · starlight '+str(i),lid)
        rays=[(sin(pi*j/4)*(.127 if not j%2 else .056)-.015,
               cos(pi*j/4)*(.151 if not j%2 else .059)+.023) for j in range(8)]
        ink('Eye · star',star,anchor,m['pale'],rays,side=s,gap=.018,center=(-.015,.023))
        ink('Eye · spark',star,anchor,m['china'],ellipse(.033,.034,.073,-.082),
            side=s,gap=.019,center=(.073,-.082))
        model.star_eyes.append(star)
        tear=node('tear'+str(i),model.head)
        lathe('Tear · drop',[(.001,-.117),(.085,-.106),(.094,-.026),
                            (.065,.036),(.009,.113),(.001,.14)],sea,tear,n=18,subdivision=1)
        oval('Tear · glint',(-.022,-.087,-.02),(.018,.011,.029),m['china'],tear,rings=7)

    # The light, stars, breath, accent marks and comic anger knot are made
    # from the same procedural materials as the costume and other props.
    bulb=node('bulb')
    oval('Idea · glass',(0,0,.059),(.188,.154,.195),sun,bulb)
    stroke('Idea · filament',[(-.082,-.147,.083),(0,-.16,.038),(.082,-.147,.083)],
           .016,m['pale'],bulb,caps=True)
    for j in range(2):
        oval('Idea · socket',(0,0,-.125-.068*j),(.115-.02*j,.097,.046),m['ribbon'],bulb,rings=9)
    for i in range(5):
        a = -.43*pi+.215*pi*i
        stroke('Idea · glow',[(sin(a)*d,0,.04+cos(a)*d) for d in (.317,.43)], .028,
               sun,bulb,soften=False,caps=True)
    for i in range(3):
        star = node('glint'+str(i))
        for j in range(2):
            ang=pi*j/2
            oval('Spark',(0,0,0),(.045,.044,.19-.035*j),
                 sun,star,(0,ang,0),rings=9)
        bead('Spark · heart',(0,-.039,0),.055,m['pale'],star,rings=7)
    for i in range(2):
        cloud=node('puff'+str(i))
        for x,z,r in ((0,0,.157),(-.134,-.022,.106),(.119,.054,.117),(-.066,.086,.101)):
            oval('Breath · cloud',(x,0,z),(r,.83*r,r),mist if i else m['china'],cloud,rings=9)
        bead('Breath · dot',(.28,0,-.071),.041,mist if i else m['china'],cloud,rings=7)
        lines=node('accent'+str(i))
        for j in (-1,0,1):
            a=j*.519
            stroke('Sound · mark',[(d*sin(a),0,d*cos(a)) for d in (.053,.21 if j else .255)],
                   .039,sun,lines,taper=(.66,1),caps=True,soften=False)
    knot=node('anger')
    for x in (-1,1):
        for z in (-1,1):
            stroke('Protest · knot',[(.04*x,0,.181*z),(.071*x,0,.082*z),(.185*x,0,.043*z)],
                   .038,m['red'],knot,caps=True)


def hold(t, start, reach, leave, end):
    return ease(t,start,reach) - ease(t,leave,end)


def blend(a, b, f):
    return tuple(x+(y-x)*f for x,y in zip(a,b))


def paws(p, left, right, amount):
    p.left = blend(p.left, left, amount)
    p.right = blend(p.right, right, amount)


def shiver(p, t):
    """Two involuntary tremors around planted feet, and an unsteady exhale."""
    gather = hold(t,.006,.172,.813,.992)
    cold = hold(t,.014,.137,.785,.92)
    first = hold(t,.106,.177,.374,.463)
    second = hold(t,.47,.534,.737,.836)
    tremor = first+.88*second
    # Four-and-a-half to five exposures per oscillation. A gradual
    # deceleration within each burst keeps the ears from aliasing at 20 Hz.
    phase = tau*(10.18*t+.094*sin(tau*(1.88*t-.11)))
    twitch = sin(phase)*tremor
    shoulders = sin(phase+.26)*tremor
    head = sin(phase-.91)*tremor
    delay = sin(phase-1.82)*tremor
    inhale = pulse(t,.455,.106)
    exhale = pulse(t,.864,.125)
    p.worry = (.99-.14*inhale)*cold
    p.brow = -.041*cold+.021*inhale+.013*head
    if cold>.42:
        p.chatter = 2 if head>.035 or inhale>.53 else 1
    p.pout = .12 < cold <= .42
    p.look, p.look_z = .32*twitch, .37*inhale-.56*cold
    p.blink_l = p.blink_r = sat(1.44*pulse(t,.459,.056)+1.56*pulse(t,.862,.063))
    p.squeeze, p.sleep = .39<t<.52, t>.52
    p.squash = 1-.052*gather-.022*exhale+.034*inhale+.016*twitch
    p.turn = -.156*gather+.065*shoulders
    p.forward = .077*gather-.031*inhale+.017*shoulders
    p.lean = .025*shoulders-.012*gather
    p.pitch = -.035*gather-.058*inhale+.106*exhale+.022*head
    p.yaw = .128*gather-.047*head
    p.tilt = -.036*gather+.044*head
    p.curl += .133*delay+.079*gather
    p.flutter += .154*delay-.127*exhale
    p.swing += .14*delay+.073*inhale
    # Forepaws fold toward the chest at slightly different heights.
    # A tiny heel lift changes the supporting side on the second burst.
    p.foot_l, p.foot_r = .053*first, .048*second
    p.kick_l, p.kick_r = -.084*first, -.076*second
    h = 1.167+.042*inhale
    paws(p, (-.539+.045*shoulders,-.936,h+.065*twitch-.022),
         (.526+.039*shoulders,-.96,h-.063*twitch+.039), gather)

    for i in range(4):
        s = -1 if i%2 == 0 else 1
        low = i>=2
        tick = phase-i*.51
        size = tremor*(.967+.087*sin(tick))*(.87 if low else 1)
        if size<.017:
            continue
        x = (1.484 if low else 1.529)+.048*sin(tick)+.042*second
        z = (1.262 if low else 3.008)+.094*cos(tick)+(i%2)*.134
        roll = (.259 if low else -.485)*s+.086*sin(tick+.57)
        p.hold('chill'+str(i), (x*s,-.361,z), roll,
               rz=.129*cos(tick+.2), size=size)



def accents(p, amount, x, z, roll, size=1):
    if amount>.017:
        for i,s in enumerate((-1,1)):
            p.hold('accent'+str(i),(s*x,-.147,z),roll*s,size=size*amount)


def breath(p, t, start, stop, pos, motion, scale, color):
    """A puff detaches and slows down as it dissolves."""
    if not start<t<stop:
        return
    u=(t-start)/(stop-start)
    v=1.-(1.-u)**1.65
    x,y,z=pos
    a,b,c=motion
    p.hold('puff'+str(color),(x+a*v,y+b*v,z+c*v+.068*sin(u*pi)),
           -.11+.39*v,size=scale*hold(u,0,.27,.54,1))


def sneeze(p,t):
    """Two false starts, head back, explosive release, snuffle."""
    build = hold(t,.023,.32,.493,.588)
    first = pulse(t,.172,.094)
    wind = pulse(t,.411,.133)
    rush = pulse(t,.573,.095)
    lift = pulse(t,.696,.11)
    sniff = pulse(t,.807,.078)
    ear = pulse(t,.61,.123)
    paws_up = hold(t,0,.361,.62,.957)
    p.yaw += -.308*hold(t,.15,.483,.627,.913)
    p.turn = -.197*paws_up
    p.pitch = -.116*build-.105*wind+.258*rush-.103*lift+.094*sniff
    p.tilt = -.096*first+.072*wind-.142*rush+.069*lift
    p.forward = -.048*wind+.153*rush+.034*sniff
    p.squash = 1-.051*first+.035*wind-.107*rush+.014*lift-.043*sniff
    p.brow = .082*wind+.041*first-.057*rush
    p.squash += .011*sin(t*tau)
    p.worry = .681*hold(t,.023,.165,.315,.463)
    p.look_z = .941*wind-.72*sniff
    p.blink_l=p.blink_r=sat(.44*first+.59*build+1.43*hold(t,.44,.526,.631,.749)+.81*sniff)
    p.squeeze = .454<t<.723
    p.sleep = t>.723
    p.oh = .92*build+.813*sniff
    p.gasp = .491<t<.657
    p.pout = .662<t<.792
    p.swing += .147*sin(tau*(t-.248))*paws_up
    p.flutter += .281*ear-.17*wind-.122*lift
    p.curl += .158*wind-.21*ear
    paws(p, (-.96+.41*rush,-.617-.32*rush,1.009+.253*wind+.17*rush),
         (.32+.169*wind,-1.063,1.226+.159*wind-.117*rush), paws_up)
    p.foot_r = .087*wind
    p.kick_r = -.16*wind
    breath(p,t,.524,.84,(-.406,-1.417,1.674),(-.937,.457,-.452),1.134,0)
    breath(p,t,.547,.812,(-.497,-1.46,1.584),(-.584,.279,-.669),.579,1)
    accents(p,ear,1.394,2.586,1.144,.983)


def yawn(p,t):
    """Slowly open the mouth behind a paw. One eyelid lags the other."""
    sleepy = hold(t,.014,.214,.768,.949)
    inhale = hold(t,.121,.4,.532,.747)
    nod = pulse(t,.829,.139)
    yawn = pulse(t,.463,.321)
    arm = hold(t,.077,.276,.608,.876)
    p.turn = -.13*arm
    p.tilt = .133*sleepy-.061*nod
    p.pitch = .127*sleepy-.269*yawn+.083*nod
    p.forward = .032*sleepy-.089*yawn
    p.squash += .024*yawn-.051*nod-.018*sleepy
    p.brow = .038*yawn-.044*nod
    p.sleep = True
    p.blink_l = sat(.635*sleepy+.82*inhale+.621*nod)
    p.blink_r = sat(.543*sleepy+.697*inhale+.563*nod)
    p.oh = sleepy
    p.gasp = yawn>.402
    p.look_z = -.83+ease(t,.84,.982)
    paws(p, (-1.147,-.164,.729-.151*nod),(.244,-1.218,1.582+.217*inhale-.16*nod), arm)
    p.foot_l = .066*inhale
    p.kick_l = -.109*inhale
    p.curl += .173*nod-.139*yawn
    p.flutter += -.157*pulse(t,.535,.24)+.106*pulse(t,.886,.076)
    breath(p,t,.549,.916,(-.76,-1.223,1.909),(-.719,.214,.574),.815,1)


def stretch(p,t):
    """Fold, reach over the shoulders, lean into each side, then relax."""
    crouch = pulse(t,.127,.125)
    high = hold(t,.151,.364,.699,.904)
    lean = (pulse(t,.404,.164)-pulse(t,.64,.157))*high
    drop = pulse(t,.884,.108)
    p.squash = 1.-.099*crouch+.062*high-.074*drop
    p.pitch = .141*crouch-.183*high+.111*drop
    p.tilt = -.151*lean
    p.yaw = .135*lean
    p.forward = -.05*high+.077*crouch
    p.lean = .072*lean
    p.turn = -.217*lean
    p.foot_l,p.foot_r = .102*max(0,lean),.101*max(0,-lean)
    p.kick_l,p.kick_r = .11*max(0,lean),.109*max(0,-lean)
    p.blink_l=p.blink_r=sat(hold(t,.036,.177,.71,.851)+.25*drop)
    p.happy = sat(.989*high+.78*drop)
    p.squeeze = crouch>.37
    p.brow = .049*high-.037*drop
    p.curl += .113*crouch-.154*high
    p.flutter += .109*sin(tau*(t-.318)*3)*high+.147*drop
    p.swing = -.205*lean
    # Both hands follow arcs outside the cheeks, never through them.
    for s,field in ((-1,'left'),(1,'right')):
        a = .586-.51*crouch+1.846*high-.087*drop+s*.107*lean
        setattr(p,field,(s*(.716+.716*sin(a)),-.236-.241*crouch-.159*high,
                         1.298-.701*cos(a)))
    accents(p,pulse(t,.335,.15),1.398,2.333,.764,.84)


def clap(p,t):
    """Four claps, with a short hold before a slightly wider final clap."""
    beats = (.186,.351,.517,.771)
    up = hold(t,0,.118,.799,.977)
    hit = sum(pulse(t,k,.077 if k<.7 else .124) for k in beats)
    ring = sum(pulse(t,k+.042,.089) for k in beats)
    rhythm = sin(t*tau*2)
    p.turn = -.168*up+.09*rhythm*up
    p.yaw = .114*up
    p.pitch = .074*hit-.085*ring
    p.tilt = .083*rhythm*up
    p.squash = 1-.061*hit+.02*ring
    p.lean = -.018*rhythm*up
    p.blink_l=p.blink_r=sat(1.44*hold(t,.418,.516,.808,.932))
    p.brow = .032*hit
    p.happy = up
    p.swing += .14*rhythm*up
    p.flutter += .115*ring
    apart = .694-.564*hit
    y = -.841-.249*hit
    h = 1.052+.086*ring
    paws(p,(-apart,y,h-.028), (apart,y,h+.028),up)
    accents(p,ring,.947,1.115,1.28,.825)


def laugh(p,t):
    """Three uneven chuckles. The hands go to the belly on the third."""
    laughing = hold(t,.021,.18,.765,.971)
    shakes = (.197,.368,.536,.684)
    heave = sum(pulse(t,k,.088) for k in shakes)
    ripple = sum(pulse(t,k+.051,.097) for k in shakes)
    start = pulse(t,.183,.158)
    finish = pulse(t,.76,.226)
    p.turn = -.161*start+.121*finish
    p.pitch = -.186*start+.136*finish+.07*heave-.075*ripple
    p.tilt = -.145*start+.105*finish+.036*heave
    p.forward = -.043*start+.101*finish+.026*heave
    p.squash = 1+.026*ripple-.083*heave-.043*finish
    p.lean = -.023*start+.039*finish
    p.happy = .866*sat(1.86*heave+.63*ripple)
    p.blush = laughing>.51
    p.blink_l=p.blink_r=sat(1.4*laughing)
    p.brow=.061*ripple
    p.swing += .128*(heave-ripple)
    p.curl += .137*ripple
    p.flutter += .143*(ripple-heave)
    x = .584-.269*finish
    paws(p,(-x,-.889-.114*finish,1.19+.097*ripple-.212*finish),
         (x,-.889-.114*finish,1.156+.107*heave-.154*finish),laughing)
    accents(p,ripple,1.267,2.323,1.253,1.05)


def surprise(p,t):
    hold_breath = hold(t,.086,.189,.478,.688)
    start = pulse(t,.078,.078)
    spring = arc(t,.105,.376)
    land = pulse(t,.5,.094)
    recover = pulse(t,.708,.159)
    p.jump = .214*spring
    p.squash = 1.-.057*start+.031*spring-.11*land+.024*recover
    p.foot_l,p.foot_r = .133*spring,.196*spring
    p.kick_l,p.kick_r = -.202*spring,.194*spring
    p.pitch = .066*start-.18*spring+.134*land-.026*recover
    p.tilt = -.115*spring+.088*land-.051*recover
    p.yaw = -.201*spring+.074*recover
    p.brow = .067*hold_breath
    p.startled = .105<t<.47
    p.oh = hold_breath+.802*recover
    p.blink_l=p.blink_r=sat(1.08*land)
    p.squeeze = land>.21
    p.flutter += .146*spring-.223*land
    p.curl += .196*land
    p.swing -= .141*spring
    open_arms = hold(t,.079,.212,.382,.656)
    paws(p,(-1.28,-.388,1.732+.13*spring),(1.31,-.379,1.658+.095*spring),open_arms)
    accents(p,hold(t,.09,.21,.361,.568),1.299,2.936,1.034,1.233)


def idea(p,t):
    """Look up, catch the thought and point at a light on the right."""
    think = hold(t,.02,.153,.32,.456)
    aha = arc(t,.357,.254)
    glow = hold(t,.416,.545,.776,.934)
    down = pulse(t,.65,.105)
    reach = hold(t,.385,.548,.779,.947)
    p.squash=1+.026*aha-.056*think-.071*down
    p.jump=.108*aha
    p.tilt=-.189*think+.117*aha+.055*glow
    p.pitch=.098*think-.193*glow-.125*aha+.063*down
    p.turn=.152*reach
    p.yaw=-.216*think+.183*reach
    p.look_z=glow-.748*think
    p.look=reach-.627*think
    p.brow=.042*aha+.057*glow
    p.oh=.951*aha
    p.happy=.865*glow
    p.pout=think>.46
    p.blink_l=p.blink_r=pulse(t,.336,.071)
    p.worry=.32*think
    p.flutter+=.147*down-.139*aha
    p.foot_r=.106*aha
    p.kick_r=-.139*aha
    paws(p,(-.314,-1.062,1.328),(.831,-.649,.77),think)
    paws(p,(-1.174,-.414,1.114+.279*aha),(1.229,-.395,1.872+.045*aha),reach)
    if glow>.02:
        p.hold('bulb',(1.305,-.267,2.771+.126*glow),.289+.092*sin(tau*t*3),
               size=glow*(1+.071*pulse(t,.539,.082)))


def cry(p,t):
    """A caught sob, two pairs of rolling tears and a gentle wipe."""
    sad=hold(t,.02,.138,.737,.938)
    sob=pulse(t,.237,.115)+pulse(t,.529,.138)
    quiver=sin(tau*t*5)*sad
    wipe=pulse(t,.785,.203)
    p.worry=.952*sad
    p.brow=-.023*sad+.046*sob
    p.blink_l=p.blink_r=sat(.85*sob+1.24*wipe)
    p.sleep=True
    p.chatter=2 if sob>.42 else int(sad>.37)
    p.look_z=-.756*sad
    p.pitch=.121*sad-.187*sob+.047*quiver
    p.turn=.113*wipe-.087*sob
    p.tilt=-.091*sad+.063*sob+.151*wipe
    p.yaw=.148*wipe
    p.squash=1-.064*sad+.072*sob-.023*wipe
    p.forward=.043*wipe-.052*sob
    p.curl+=.093*quiver
    p.flutter+=.148*sob-.082*wipe
    p.swing+=.082*quiver
    p.foot_r=.068*wipe
    p.kick_r=-.087*wipe
    paws(p,(-.764,-.818,.898+.127*sob),(.679,-.88,.989+.094*sob),sad)
    paws(p,(-1.077,-.236,.776),(.567,-1.158,1.957),wipe)
    for i,s in enumerate((-1,1)):
        for start in (.137+.048*i,.418+.036*i):
            u=(t-start)/.279
            if .01<u<.991:
                # Head-local coordinates. The cheeks widen below the eyes
                # before the drop falls free and the chin recedes.
                q=u*u
                p.hold('tear'+str(i), (s*(.553+.136*u+.091*q),-.898-.115*u,
                       -.096-.241*u-.574*q),-.192*s*(1-u),size=hold(u,0,.276,.69,1)*1.118)


def pout(p,t):
    """Two stomps. The opposite arm winds up before each foot comes down."""
    cross=hold(t,.006,.174,.735,.949)
    left=arc(t,.123,.218)
    right=arc(t,.42,.199)
    impact=pulse(t,.355,.083)+pulse(t,.642,.084)
    fold=pulse(t,.812,.161)
    angry=left+right
    p.scowl=cross>.507
    p.worry=-.849*cross
    p.brow=-.049*cross+.041*impact
    p.blink_l=p.blink_r=sat(1.127*fold)
    p.squeeze=True
    p.pout=cross>.191
    p.yaw=.241*(right-left)-.194*fold
    p.turn=.191*(right-left)
    p.lean=.056*(left-right)
    p.forward=.064*cross
    p.tilt=-.137*(left-right)+.082*fold
    p.pitch=-.069*angry+.133*impact-.121*fold
    p.squash=1+.021*angry-.107*impact
    p.foot_l,p.foot_r=.213*left,.211*right
    p.kick_l,p.kick_r=-.219*left,-.211*right
    p.flutter+=.206*impact-.166*angry
    p.swing+=.23*(left-right)
    p.curl+=.208*impact
    paws(p,(-1.152,-.436,1.127+.543*right), (1.152,-.436,1.128+.543*left),cross)
    paws(p,(-.288,-.96,1.063),(.331,-.954,1.14),fold)
    if cross>.021:
        p.hold('anger',(-1.323,-.236,2.712+.159*impact),
               -.224+.217*(right-left),size=cross*(1.211+.324*impact))
    for i,k in enumerate((.313,.604)):
        s=2*i-1
        breath(p,t,k,k+.215,(s*.432,-.172,.169),(s*.612,0,.115),.632,1)


def sigh(p,t):
    """Shoulders up on the inhale, then sink into a long, soft exhale."""
    inhale=pulse(t,.224,.229)
    out=hold(t,.283,.447,.687,.946)
    lower=pulse(t,.581,.301)
    p.yaw=-.226*out
    p.turn=-.233*out
    p.pitch=-.195*inhale+.153*lower
    p.tilt=-.154*lower+.063*inhale
    p.forward=.054*lower
    p.squash=1+.044*inhale-.079*lower
    p.worry=.841*hold(t,.02,.145,.624,.917)
    p.sleep=True
    p.blink_l=p.blink_r=hold(t,.17,.31,.632,.836)
    p.brow=.044*inhale-.029*lower
    p.oh=sat(1.468*out)
    p.look_z=-.69*out
    p.flutter+=.096*inhale-.094*lower
    p.swing+=.141*sin(tau*t)*out
    p.curl+=.125*lower
    paws(p,(-1.239,-.226,1.149),(1.235,-.239,1.166),inhale)
    paws(p,(-.961,-.298,.63),(.934,-.322,.633),lower)
    breath(p,t,.329,.876,(-.465,-1.38,1.812),(-1.019,.524,-.411),1.127,1)


def love(p,t):
    """Follow the flying heart with the gaze and a delayed, one-sided wink."""
    up=hold(t,.012,.18,.482,.757)
    kiss=pulse(t,.314,.224)
    send=hold(t,.331,.55,.669,.864)
    wink=pulse(t,.762,.152)
    p.pitch=.064*kiss-.139*send
    p.tilt=.119*kiss-.161*send+.077*wink
    p.turn=-.239*send
    p.yaw=-.156*send
    p.squash=1.-.055*kiss+.035*send-.026*wink
    p.lean=-.038*send
    p.blink_l=1.0*kiss
    p.blink_r=max(kiss,sat(1.726*wink))
    p.blush=.143<t<.844
    p.oh=kiss
    p.happy=send+.27*wink
    p.look,p.look_z=-send,.734*send
    p.foot_r=.128*send
    p.kick_r=.19*send
    p.flutter+=.155*send
    p.curl-=.176*kiss
    p.swing+=.14*send
    paws(p,(-.21,-1.115,1.367),(.278,-1.075,1.341),up)
    paws(p,(-1.064,-.777,1.436),(1.176,-.384,1.184),send)
    u=ease(t,.319,.909)
    size=hold(t,.321,.531,.781,.937)
    if size>.013:
        p.hold('heart',(-.207-1.311*(1-(1-u)**2.25),-1.343+.683*ease(u,0,.733),1.652+.989*u-.156*sin(pi*u)),
               -.079-.273*u,rz=.149*sin(tau*u),size=size*(.683+.45*u))
    for i in range(2):
        sparkle=pulse(t,.536+i*.166,.149)
        if sparkle>.018:
            p.hold('glint'+str(i),(-.831-.625*i,-1.271+.469*i,1.346+1.341*i+.212*t),
                   size=.707*sparkle)


def sparkle(p,t):
    """Eyes lead a small quick tiptoe. Three highlights alternate in depth."""
    ready=pulse(t,.127,.124)
    wish=hold(t,.094,.241,.768,.944)
    bright=hold(t,.137,.299,.686,.889)
    bounce=.5-.5*cos(tau*(t-.131)*3)
    p.twinkle=bright>.36
    p.squash=1-.081*ready+(.034*bounce-.015)*wish
    p.blink_l=p.blink_r=sat(1.28*ready+1.16*pulse(t,.849,.083))
    p.pitch=-.124*wish+.058*ready
    p.yaw=.172*sin(tau*t)*wish
    p.tilt=.126*cos(tau*(t-.032))*wish
    p.turn=.139*sin(tau*(t+.117))*wish
    p.lean=-.026*sin(tau*t)*wish
    p.brow=.073*wish
    p.oh=pulse(t,.303,.132)
    p.happy=.77*wish
    p.blush=bright>.336
    p.flutter+=.206*wish*sin(tau*t*3-.498)
    p.curl+=.126*wish*cos(tau*t*3-.571)
    paws(p,(-.282,-1.036,1.183+.109*bounce),(.295,-1.022,1.199+.115*bounce),wish)
    for i,(x,z) in enumerate([(-1.379,2.738),(1.391,2.15),(1.18,3.099)]):
        power=bright*(.627+.46*sin(tau*(t*3+.27*i)))
        if power>.013:
            p.hold('glint'+str(i),(x,-.449+.307*i,z+.184*sin(tau*t+i)),
                   .243*sin(tau*t*2+i),size=power*1.39)


def act(p, name, t):
    motions = (shiver, sneeze, yawn, stretch, clap, laugh, surprise,
               idea, cry, pout, sigh, love, sparkle)
    for motion in motions:
        if motion.__name__ == name:
            return motion(p,t)
    raise ValueError('No motion: '+name)
