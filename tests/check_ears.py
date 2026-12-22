"""Check ear attachment through a motion cycle and visibility in profile.

    blender -b --factory-startup -t 1 --python-exit-code 1 -P tests/check_ears.py -- build/model/*/Snowberry.glb

Measure the ears on the animated rig, then isolate the lining in head space
to check its visibility. No image references or rendered frames are needed.
"""
from math import cos, sin, radians
from pathlib import Path
import sys

import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_neck import Scene


def seam(surface, xyz, transform, side):
    """Follow three mesh vertices along the inner base, up into the scalp."""
    anchors = np.array([[-.10*side, -.378, .035],
                        [-.22*side, -.31, .04],
                        [-.315*side, -.203, .049]])
    ids = np.argmin(np.linalg.norm(xyz[:, None]-anchors, axis=2), axis=0)
    assert len(set(ids)) == len(anchors)
    v = xyz[ids] @ transform[:, :3, :3].transpose(0, 2, 1) + transform[:, None, :3, 3]
    cast = surface.ray_cast
    hits = (cast((x, y, 2.), (0., 0., -1.))[0] for x, y, _ in v.reshape(-1, 3).tolist())
    height = np.fromiter((p.z if p else np.nan for p in hits), float, count=v.size//3)
    return height.reshape(v.shape[:2])-v[..., 2]


def lining(scene, name, pose):
    """Classify the triangles by their linear vertex colours, before lighting."""
    node = scene.nodes[scene.ids[name]]
    primitive, = scene.doc['meshes'][node['mesh']]['primitives']
    a = primitive['attributes']
    points = scene.values(a['POSITION']) @ pose[:3, :3].T + pose[:3, 3]
    color = scene.values(a['COLOR_0']).astype(float)/65535
    triangles = scene.values(primitive['indices']).reshape(-1, 3)
    pink = (color[:, 0]-color[:, 1])[triangles].mean(axis=1) > .25
    tree = BVHTree.FromPolygons(points.tolist(), triangles.tolist(), all_triangles=True)
    return tree, pink


def visible(head, ears, angle):
    """Count exposed pink lining, with depth tests against head and both rims."""
    c, s = cos(radians(angle)), sin(radians(angle))
    ray = (s, c, 0.)
    hits = [0, 0]
    for h in np.arange(.42, 1.43, .015):
        for x in np.arange(-1.16, 1.16, .015):
            point = (x*c-2*s, -x*s-2*c, h)
            limit = head.ray_cast(point, ray)[3]
            near = None
            for k, (tree, pink) in enumerate(ears):
                _, _, face, depth = tree.ray_cast(point, ray)
                if face is not None and (limit is None or depth < limit):
                    limit = depth
                    near = k if pink[face] else None
            if near is not None:
                hits[near] += 1
    return np.array(hits)


def check_rear(tree):
    """The ear lining must not produce a second hollow on the back."""
    # Read chords on the unposed mesh in ear space. Each midpoint should
    # be closer to a viewer behind the ear than the chord joining its ends.
    # Off-centre probes catch a ridge caused by folding the entire rim back.
    cast = tree.ray_cast
    minimum = float('inf')
    for angle in range(0,180,18):
        c, s = cos(radians(angle)), sin(radians(angle))
        for offset in (-.16, -.08, 0., .08, .16):
            def depth(u):
                origin = (u*c-offset*s, u*s+offset*c, -1.)
                return cast(origin, (0.,0.,1.))[3]
            for x in (-.15, -.075, 0., .075, .15):
                a,b,d = [depth(u) for u in (x-.12, x, x+.12)]
                assert None not in (a,b,d), (angle,offset,x)
                minimum = min(minimum, (a+d)*.5-b)
    assert minimum > .003, ('ear back dimple', minimum)


def cap_clearance(scene, ear, xyz):
    """Check whether the strawberry cap hides the centre of the lining."""
    hat = 'CTRL · strawberry hat'
    if hat not in scene.ids:
        return
    tree = scene.surface(hat, 'Cotton')[0]
    root = scene.nodes[0]['name']
    # The orthographic lens in art/build.py looks slightly down the Y-up
    # axis in glTF. Transform its parallel rays directly into cap space.
    inv = np.linalg.inv(scene.transform(hat, root))
    view = inv[:, :3, :3] @ np.array([0., 3.04-2.065, 14.])
    pose = inv @ scene.transform(ear, root)
    points = [(0., 0., .044)] + [(x*.076, y*.076, .055)
                                 for x in range(-2, 3) for y in range(-2, 3)
                                 if 0 < x*x+y*y < 6]
    ids = np.argmin(np.linalg.norm(xyz[:, None]-points, axis=2), axis=0)
    start = xyz[ids] @ pose[:, :3, :3].transpose(0, 2, 1) + pose[:, None, :3, 3]
    cast = tree.ray_cast
    clear = np.array([[cast(p, d)[0] is None for p in samples]
                      for samples, d in zip(start.tolist(), view.tolist())])
    worst = np.argmin(clear.sum(axis=1))
    print(f'{ear}: {clear[worst].sum()}/{len(ids)} probes clear of cap at {scene.frames[worst]}')
    assert clear[:, 0].all() and clear[worst].mean() >= .75


def check(path):
    scene = Scene(path, samples=4)
    head = scene.surface('CTRL · head', 'Velvet')[0]
    ears = []
    for tag, side in [('L', -1), ('R', 1)]:
        name = 'CTRL · ear '+tag
        matrix = scene.transform(name, 'CTRL · head')
        ear, _, xyz = scene.surface(name, 'Velvet')
        check_rear(ear)
        contact = seam(head, xyz, matrix, side)
        frame = np.unravel_index(np.argmin(contact), contact.shape)[0]
        print(f'{path.name} ear {tag} across {len(contact)-1} poses and bind: '
              f'minimum root overlap {contact.min():.4f} at {scene.frames[frame]}')
        assert np.isfinite(contact).all() and contact.min() > .015
        cap_clearance(scene, name, xyz)
        ears.append(lining(scene, name, matrix[0]))

    front = visible(head, ears, 0)
    print('Front lining samples', front)
    assert not visible(head, ears, 180).any(), 'Pink lining visible from behind'
    assert front.min() >= 500 and abs(front[0]-front[1]) < 15
    for s in [-1, 1]:
        turned = visible(head, ears, s*70)/front
        profile = visible(head, ears, s*90)/front
        print(f'{70*s}° vs front {turned.round(3)}, {90*s}° {profile.round(3)}')
        # At an oblique angle the lining narrows on both ears. The white
        # outer rim should eclipse the entire opening in exact profile.
        assert np.all((.09 < turned) & (turned < .4))
        assert not profile.any(), 'Pink lining visible in profile'


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    assert args
    for item in args:
        check(Path(item))
