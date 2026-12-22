"""Two wearable silhouettes: strawberry tunic and red embroidered sweater."""
from functools import lru_cache
from math import sin, cos, tau, pi, sqrt
from forms import ZERO, grid, lathe, pivot, ring, stroke


def pip(parent, m, count, off, z, r, dr, depth, w, h, seed):
    # Small teardrop print following the tangent and curvature of the garment.
    for i in range(count):
        a = tau*(i+off)/count
        def point(u, v):
            t = tau*u
            dh = h*cos(t)*v
            ang = a+w*sin(t)*(1-.24*cos(t))*v/r
            rr = r+dh*dr if depth > .9 else radius(z+dh)+.006
            return rr*sin(ang), -rr*depth*cos(ang), z+dh
        part = grid('Pip · print', 22, 3, point, m[seed if i%3 else 'pink_pip'], parent)
        part.visible_shadow = False


def berry_hat(head, m):
    hat = pivot('CTRL · strawberry hat', head, (0, -.114, .94))
    hat.scale = (.89, .975, .982)
    lathe('Hat · berry', [
          (.001, -.058), (.458, -.058), (.507, -.029), (.546, .019),
          (.569, .084), (.581, .195), (.555, .315), (.498, .401),
          (.379, .466), (.253, .493), (.112, .503), (.001, .498)],
          m['berry'], hat, depth=.961, n=72, subdivision=2)
    pip(hat, m, 11, .5, .103, .574, .177, .961, .027, .045, 'pip')
    pip(hat, m, 10, 0, .229, .576, -.171, .961, .026, .045, 'pip')
    pip(hat, m, 9, .5, .355, .534, -.688, .961, .025, .04, 'pip')
    top = pivot('CTRL · calyx', hat, (0, 0, .49))
    for i in range(7):
        axis = pivot('Calyx', top, ZERO, (0, 0, i*tau/7+.065))
        def lobe(u, v):
            r = .44*v
            w = .132*sin(pi*v)**.688
            x = w*sin(tau*u)
            z = .042-.016*v-.08*v**4-.029*sin(tau*u)**2*sin(pi*v)
            return x, -r, z+.026*cos(tau*u)*sin(pi*v)**.72
        grid('Calyx · soft point', 20, 12, lobe, m['calyx'], axis,
             flip=True, subdivision=1)
    stroke('Hat · stem', [(0, 0, .015), (.009, .003, .095), (.05, .01, .157)],
           .043, m['calyx'], top, taper=(.924, 1., 1.289))
    return hat, top


# Shared profile for the cloth and its printed or embroidered details.
PROFILE = [(.001, -.559), (.771, -.558), (.885, -.559), (.914, -.568),
           (.92, -.555), (.912, -.518), (.904, -.492), (.902, -.42),
           (.89, -.281), (.866, -.154), (.828, -.03), (.79, .1),
           (.767, .186), (.723, .216), (.537, .242), (.001, .243)]


@lru_cache(2048)
def radius(z):
    """Invert the same cubic B-spline as the subdivided shirt profile."""
    l, r = 4., len(PROFILE)-2.001
    for _ in range(16):
        t = (l+r)*.5
        i, x = int(t), t-int(t)
        w = ((1-x)**3, 4-6*x*x+3*x**3, 1+3*x+3*x*x-3*x**3, x**3)
        if sum(w[j]*PROFILE[i-1+j][1] for j in range(4)) > z*6:
            r = t
        else:
            l = t
    return sum(w[j]*PROFILE[i-1+j][0] for j in range(4))/6


def stitch(parent, m, key, ang, x, z, w, h, tilt=0., layer=.005):
    """Place a low oval embroidery stitch directly on the sweater's surface."""
    def fn(u, v):
        s, c = sin(tau*u)*v, cos(tau*u)*v
        a = ang+x+w*s*cos(tilt)+h*c*sin(tilt)
        y = z-w*s*sin(tilt)+h*c*cos(tilt)+.088*sin(a)**2+.015
        r = radius(y) + layer + .012*sqrt(max(0, 1-v*v))
        return r*sin(a), -.846*r*cos(a), y
    grid('Wreath · '+key, 32, 6, fn, m[key], parent)


def wreath(collar, m):
    """Six eight-petal daisies and three pairs of sprigs on each side."""
    for angle in (0, pi):
        for a in (-.876, 0, .876):
            for j in range(8):
                theta = tau*j/8 + (.12 if a else -.10)+.053*sin(5*a+j*1.73)
                # Map a flat rosette onto a foreshortened ring.
                def petal(u, v):
                    x, y = .080*sin(tau*u)*v, .152+(.149+.013*sin(j*1.3+2*a))*v*cos(tau*u)
                    alpha = angle+a+(x*cos(theta)+y*sin(theta))*(1.325 if a==0 else 1.212)
                    z =  .015+(.274 if a==0 else .239)*(y*cos(theta)-x*sin(theta))+.086*sin(angle+a)**2+.016*sin(alpha)**2
                    r = radius(z)+.009+.016*sqrt(max(0, 1-v*v))
                    return r*sin(alpha), -.846*r*cos(alpha), z
                grid('Wreath · petals', 36, 8, petal, m['thread'], collar)
            stitch(collar, m, 'floss', angle+a, 0, 0, (.125 if a==0 else .102), (.032 if a==0 else .030), layer=.029)
        # One gently curved stem, two low leaves and an upright bud on
        # either side of the centre flower. The outer bud faces the sleeve.
        for s in (-1, 1):
            def sprig(a, z, w, h, tilt):
                stitch(collar, m, 'emerald', angle+s*a, 0, z, w, h, s*tilt)
            sprig(.548, -.055, .135, .006, -.071)
            sprig(.466, -.005, .071, .031, -.18)
            sprig(.488, -.095, .117, .027, -.232)
            sprig(.698, -.081, .103, .024, .087)
            sprig(1.073, .04, .061, .031, .19)


def dress(body, m, sweater=False):
    hem = pivot('CTRL · hem', body, (0, 0, 1.263))
    # The in-game hamster cut leaves the lower belly visible.
    def sweep(r,z,ang,i):
        hemline = (.082*(r*sin(ang))**2-.045)*min(1,max(0,-z/.43))
        scoop = .019*r*r*max(0, cos(ang))**2*min(1,max(0,(z-.060)/.148))
        return r,z+hemline-scoop
    # A padded yoke beneath the neck. Its outer seam still meets the sleeve
    # at the same radius, even during a deep sideways tilt.
    cloth = PROFILE[:-3]+[(.723, .253), (.537, .306), (.001, .307)] if sweater else PROFILE
    lathe('Embroidered sweater' if sweater else 'Strawberry dress', cloth,
          m['knit' if sweater else 'berry'], hem, depth=.846, n=96, subdivision=2,modify=sweep if sweater else None)
    collar = pivot('CTRL · collar', hem)
    if sweater:
        wreath(collar, m)
        def cuff(u,v):
            ang=u*tau
            radius=.923-.009*v
            return radius*sin(ang), -radius*.846*cos(ang), -.607+.059*v+.082*(radius*sin(ang))**2
        grid('Sweater · ribbing',96,7,cuff,m['rib'],hem,subdivision=1)
    else:
        # Alternating translucent-looking cream and peach pips, three staggered rows.
        for n, shift, z, radius, dr in [
                (13, 0., -.439, .913, -.024), (13, .5, -.266, .901, -.141),
                (12, 0., -.095, .854, -.33)]:
            pip(hem, m, n, shift, z, radius, dr, .846, .046, .032, 'pip')
        def points(r, z, angle, i):
            curve = (.5+.5*cos(10*angle))**.716
            fall = (.013, .081, .125, .132, .118, .068, .013, 0, 0)[i]
            return r+.024+.34*fall*curve, z-.68*fall*curve+.007+.054*sin(angle)**2
        lathe('Tunic · leaf collar', [
              (.657, .049), (.779, .038), (.797, .036), (.809, .038),
              (.812, .05), (.808, .096), (.794, .17), (.715, .251), (.001, .276)],
              m['calyx'], collar, depth=.846, n=200, modify=points, subdivision=1)
        # A small flare at the strawberry tunic hem, preserving the top fit.
        for obj in hem.children:
            if obj.type!='MESH':
                continue
            for vt in obj.data.vertices:
                d=max(0.,-vt.co.z/.565)
                vt.co.z-=.079*d**1.37
                vt.co.x*=1+.047*d**2
                vt.co.y*=1+.047*d**2
    return hem, collar
