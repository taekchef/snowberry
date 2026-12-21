"""Shared sewing pattern for costumes animated by the existing garment rig."""
from math import cos, pi, sin, tau
from forms import grid, lathe, pivot
from outfit import PROFILE, radius
from textiles import fleece


def pattern(costume):
    if costume in ('berry', 'daisy'):
        return None
    if costume == 'sailor':
        import sailor
        return sailor
    if costume == 'honey':
        import honey
        return honey
    if costume == 'lilac':
        import lilac
        return lilac
    raise ValueError(f'Unknown costume {costume!r}')


def cotton(name, color, *, vertex=False, glow=.22):
    return fleece(name, color, vertex=vertex, glow=glow, density=89, spread=.15, loft=.082)


class Pattern:
    """Lay trim along the cloth, following the same flare and curved hem."""
    def __init__(self, body, label, mat, *, color=None):
        self.hem = pivot('CTRL · hem', body, (0, 0, 1.263))
        self.collar = pivot('CTRL · collar', self.hem)
        # Pad the inside of the neckline for the deepest sideways glance.
        cloth = PROFILE[:-3]+[(.723, .253), (.537, .306), (.001, .307)]
        lathe(label, cloth, mat, self.hem, depth=.846, n=96, subdivision=2,
              modify=lambda r, z, a, i: self.drape(a, z, r), color=color)

    @staticmethod
    def drape(a, z, r):
        return r, z+.063*(r*sin(a))**2*min(1, max(0, -z/.43))

    def at(self, a, z, inset=0):
        r, height = self.drape(a, z, radius(z)+inset)
        return r*sin(a), -.846*r*cos(a), height

    def band(self, name, mat, start, width, offset, *, parent=None, count=112, rows=4):
        """A raised strip, either straight or following an angular pattern."""
        def point(u, v):
            a = u*tau-pi
            low = start(a) if callable(start) else start
            h = width(a) if callable(width) else width
            return self.at(a, low+v*h, offset+.003*sin(pi*v))
        return grid(name, count, rows, point, mat, parent or self.hem)

    def binding(self, name, mat, edge, lift, *, parent=None, count=112):
        """Turn the lower edge of a raised panel back into the lining."""
        def point(u, v):
            a = u*tau-pi
            return self.at(a, edge(a)-.006*sin(pi*v), (lift+.01)*v-.01)
        return grid(name, count, 4, point, mat, parent or self.hem)
