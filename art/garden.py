"""A little strawberry shortcake stage for the interactive viewer.

Render this independently of the companion. Both use the same light rig.
This keeps a drag of the turntable local to the figure.
"""
from math import atan, sin, cos, pi, tau, sqrt
import math
import sys
import argparse
from pathlib import Path

import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build import aim, render, studio
from character import palette, flower, leaf
from forms import ZERO, grid, material, oval, lathe, pivot, ring, stroke, bead


def berry(parent, m, pos, size=1., angles=ZERO):
    fruit = pivot('Mara des bois', parent, pos, angles)
    fruit.scale = (size,)*3
    seeds = []
    def xyz(a, v):
        z = .515*math.sin(v)
        r = .423*cos(v)*(1+.301*sin(v))
        return Vector((r*sin(a), -r*cos(a), z))

    for band, (n, z) in enumerate([(5, -.415), (9, -.315), (11, -.185), (13, -.034),
                                    (14, .119), (13, .264), (10, .395)]):
        for i in range(n):
            t = tau*(i+.5*(band%2)+.013*sin(i))/n
            v = math.asin((z+.012*sin(i*2.2))/.515)
            x = xyz(t, v)
            normal = (xyz(t+.01, v)-x).cross(xyz(t, v+.01)-x).normalized()
            seeds.append((x, normal))
            node = pivot('Dimple', fruit, x-.012*normal)
            node.rotation_euler = (-math.asin(normal.z), .09*cos(i), t)
            oval('Pip', ZERO, (.018, .011, .032), m['seed'], node, rings=8)
    def shape(u, v):
        x = xyz(tau*u, (v-.5)*pi)
        for center, normal in seeds:
            if abs(x.z-center.z) < .108:
                sq = (x-center).length_squared
                if sq < .010:
                    x -= normal*.019*math.exp(-sq/.00107)
        return tuple(x)
    grid('Strawberry · surface', 132, 74, shape, m['fruit'], fruit)
    for i in range(7):
        leaf(fruit, m, 'Sepal', (0, 0, .523), i*tau/7+.19, .406+.025*cos(i),
             .129, -.004, .17, i)
    stroke('Stem', [(0, 0, .49), (-.024, 0, .571), (-.075, 0, .628)], .026,
           m['green'], fruit, taper=(1, .9, .7), caps=True)
    return fruit


def cake(m):
    base = pivot('Vanilla shortcake')
    lathe('Cake · genoise', [(.01, -.855), (2.28, -.855), (2.41, -.831),
                              (2.483, -.793), (2.485, -.72), (2.477, -.104),
                              (2.36, -.07), (.01, -.068)],
          m['sponge'], base, n=112, depth=.816, subdivision=2)
    for j in range(2):
        ring('Strawberry jam', (0, 0, -.624+.148*j), 2.443,
             .101, m['jam' if j == 0 else 'filling'], base, ratio=.818)
    cream = [(.001, -.149), (2.288, -.164), (2.427, -.217), (2.498, -.271),
             (2.537, -.254), (2.556, -.179), (2.551, -.062), (2.501, -.01),
             (2.366, .003), (.001, .008)]
    lathe('Whipped cream', cream, m['pale'], base, depth=.83, n=216, subdivision=2,
          modify=lambda r, z, t, i: (r, z-(.5+.5*cos(18*t))**.85*(.113 if 2<=i<=5 else 0)))
    for i in range(18):
        a = i*tau/18
        oval('Candy bead', (2.494*sin(a), -2.081*cos(a), -.217),
             (.068, .043, .064), m['cream'], base, angles=(0, 0, a))
    return base


def sprig(parent, m, location, scale, flip=1):
    node = pivot('Wild strawberry leaves', parent, location)
    node.scale = (scale,)*3
    for i, (x, z, rad, tilt) in enumerate([(.16, .43, .59, .26), (.49, .317, .517, .889),
                                           (.737, .124, .453, 1.32), (-.163, .28, .437, -.518)]):
        tilt = tilt*flip
        child = pivot('Leaf', node, (x*flip, -.07*i, z), (.014*i, tilt, 0))
        oval('Leaf face', ZERO, (.28, .11, rad), [m['leaf'], m['apple'], m['lime'], m['leaf']][i], child)
        stroke('Leaf vein', [(0, -.047, -rad*.886), (0, -.106, 0), (0, -.054, rad*.846)],
               .015, m['vein'], child, taper=(.91, 1, .3))
    return node


def setting(m):
    root = cake(m)
    sprig(root, m, (-1.805, .357, .161), .922, -1)
    sprig(root, m, (1.828, .36, .23), 1.143)
    sprig(root, m, (1.356, .822, .058), 1.067, -1)
    sprig(root, m, (-1.323, .838, .062), .941)
    flower(root, m, (1.991, -.248, .837), 2.337, (-.214, .18, .132), petals=6)
    flower(root, m, (2.571, -.393, .428), 1.177, (-.135, -.24, .157), petals=5)
    flower(root, m, (-1.872, -.229, .844), 1.871, (-.16, -.067, -.21), petals=5)
    flower(root, m, (-2.273, -.188, .315), 1.49, (-.186, .16, -.12), petals=6)
    berry(root, m, (-1.473, -.636, .438), .932, (.12, -.558, -.418))
    berry(root, m, (1.497, -.529, .401), .85, (.187, .321, .179))
    berry(root, m, (1.923, -.897, .269), .653, (-.25, .871, -.31))
    for i in range(5):
        s = -1 if i%2 else 1
        a = i*1.315
        flower(root, m, (s*(1.002+.213*cos(a)), -1.147+.297*sin(a), .104), .906+.24*cos(i),
               (-.643, .046+.375*sin(i*2.118), .23*s))
    for i, x in enumerate([-.771, .843, -1.714, 2.207, -.463]):
        bead('Sugared pearl', (x, -1.453+.316*cos(i), .078), .064+.014*cos(i), m['lemon'], root)
    return root


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--samples', type=int, default=32)
    parser.add_argument('--size', type=int, default=1440)
    parser.add_argument('--prop', choices=('stage','berry','flower'), default='stage')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    camera = studio(scene, args.size, args.samples)
    m = palette()
    m.update(fruit=material("Wild strawberry", "eb2341", .335, .38, grain=103),
             apple=material("Apple leaves", "51b955", .571, .34, plush=.18),
             lime=material("Lime leaves", "9fd951", .552, .33, plush=.29),
             sponge=material("Sponge", "ffd791", .744, .18, grain=238, plush=.1),
             filling=material("Mousse", "ffabac", .61, .26))
    if args.prop == 'stage':
        setting(m)
        # 7.2 by 4.5 world units. Foot line at 85.3 percent from the top.
        camera.location = (0, -14, 4.652)
        aim(camera, (0, 0, 1.628))
        camera.data.ortho_scale = 7.2
        scene.render.resolution_y = round(args.size*5/8)
    else:
        camera.location = (0, -14, 3.75)
        aim(camera, (0, 0, 0))
        camera.data.ortho_scale = 1.347
        if args.prop == 'berry':
            berry(None, m, (0, 0, -.044), 1, (-.287, .438, -.21))
        else:
            flower(None, m, (0, 0, 0), 3.19, (-.317, .303, -.308), petals=6)
    render(scene, args.out.resolve()/(args.prop+'.png'))


if __name__ == '__main__':
    main()
