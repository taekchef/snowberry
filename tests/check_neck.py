"""Measure contact and the visible chin line in Snowberry's exported GLBs.

    blender -b --factory-startup --python-exit-code 1 -P tests/check_neck.py -- build/model/*/Snowberry.glb

No renders or source poses are used. The probes isolate head, torso and clothing
so a prop or raised arm cannot hide a gap. Distances are in Blender scene units.
The limits are regression tolerances for this character, relative to head width.
"""
import json
from pathlib import Path
from struct import unpack_from
import sys

from mathutils import Matrix, Quaternion
from mathutils.bvhtree import BVHTree
import numpy as np


class Scene:
    """Read the subset of glTF written by art/gltf.py, at every authored tick."""

    def __init__(self, path, samples=1):
        self.samples = samples
        data = path.read_bytes()
        magic, version, size, n, chunk = unpack_from('<4sIII4s', data)
        assert (magic, version, size, chunk) == (b'glTF', 2, len(data), b'JSON')
        self.doc = doc = json.loads(data[20:20+n])
        self.bin = memoryview(data)[28+n:]
        self.nodes = doc['nodes']
        self.ids = {v['name']: i for i, v in enumerate(self.nodes)}
        self.parent = {i: p for p, v in enumerate(self.nodes) for i in v.get('children', [])}
        self.frames = ['rest']
        self.tracks = {}
        self.cache = {}
        for clip in doc['animations']:
            start = len(self.frames)
            count = clip['extras']['frames']
            self.frames.extend(f"{clip['name']}[{i/samples:g}]" for i in range(count*samples))
            for channel in clip['channels']:
                target = channel['target']
                sampler = clip['samplers'][channel['sampler']]
                key = target['node'], target['path']
                self.tracks.setdefault(key, []).append((start, count, sampler))

    def values(self, index):
        a = self.doc['accessors'][index]
        v = self.doc['bufferViews'][a['bufferView']]
        assert not v.get('byteStride') and 'sparse' not in a
        dtype = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']]
        cols = {'VEC3': 3, 'VEC4': 4, 'SCALAR': 1, 'MAT4': 16}[a['type']]
        offset = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(self.bin, dtype, a['count']*cols, offset).reshape(-1, cols)

    def local(self, i):
        if i not in self.cache:
            def sample(key):
                values = np.tile(np.asarray(self.nodes[i][key], float), (len(self.frames), 1))
                for start, count, sampler in self.tracks.get((i, key), []):
                    q = self.values(sampler['output'])
                    time = self.values(sampler['input']).ravel() * self.doc['extras']['fps']
                    ticks = np.rint(time).astype(int)
                    assert np.allclose(time, ticks) and ticks[0] == 0 and ticks[-1] == count
                    # Only constant spans omit intermediate samples in this exporter.
                    spans = np.diff(ticks)
                    assert np.all(q[:-1][spans > 1] == q[1:][spans > 1])
                    samples = self.samples
                    block = values[start:start+count*samples]
                    block[:] = np.repeat(q[:-1], spans*samples, axis=0)
                    if samples == 1 or sampler['interpolation'] == 'STEP':
                        continue
                    # The last GLB key is explicit: a held pose for a one-shot
                    # or the closing key of a cycle. Interpolate local controls
                    # first and multiply down the parent hierarchy afterwards.
                    assert sampler['interpolation'] == 'LINEAR'
                    for j in np.flatnonzero(np.any(q[:-1] != q[1:], axis=1)):
                        assert spans[j] == 1
                        a, b = q[j], q[j+1]
                        at = ticks[j]*samples
                        if key == 'rotation':
                            qa = Quaternion(a[[3, 0, 1, 2]])
                            qb = Quaternion(b[[3, 0, 1, 2]])
                            for k in range(1, samples):
                                block[at+k] = np.asarray(qa.slerp(qb, k/samples))[[1, 2, 3, 0]]
                        else:
                            for k in range(1, samples):
                                block[at+k] = a + (b-a)*(k/samples)
                return values
            rotations = sample('rotation')[:, [3, 0, 1, 2]]
            rows = zip(sample('translation'), rotations, sample('scale'))
            self.cache[i] = np.array([Matrix.LocRotScale(t, Quaternion(q), s) for t, q, s in rows])
        return self.cache[i]

    def transform(self, name, root='CTRL · hips'):
        i = self.ids[name]
        matrix = np.broadcast_to(np.eye(4), (len(self.frames), 4, 4))
        while i != self.ids[root]:
            matrix = self.local(i) @ matrix
            i = self.parent[i]
        return matrix

    def surface(self, name, material):
        node = self.nodes[self.ids[name]]
        parts = self.doc['meshes'][node['mesh']]['primitives']
        part, = [p for p in parts if self.doc['materials'][p['material']]['name'] == material]
        attrs = part['attributes']
        xyz = self.values(attrs['POSITION'])
        triangles = self.values(part['indices']).reshape(-1, 3)
        if 'skin' in node:
            # Only the feet deform. Check that the neck follows the hips rigidly.
            skin = self.doc['skins'][node['skin']]
            assert skin['joints'][0] == self.ids['CTRL · hips']
            assert np.allclose(self.values(skin['inverseBindMatrices'])[0], np.eye(4).ravel())
            upper = xyz[:, 2] > .5 * xyz[:, 2].max()
            assert np.all(self.values(attrs['JOINTS_0'])[upper, 0] == 0)
            assert np.all(self.values(attrs['WEIGHTS_0'])[upper, 0] == 1)
            name = 'CTRL · hips'
        tree = BVHTree.FromPolygons(xyz.tolist(), triangles.tolist(), all_triangles=True)
        return tree, self.transform(name), xyz


def rays(surface, view, x, start, sign=-1):
    """Cast parallel rays against a static BVH by transforming each ray to local space."""
    tree, poses, _ = surface
    inv = np.linalg.inv(view @ poses[:len(view)])
    axis = sign * inv[:, :3, 2]
    norm = np.linalg.norm(axis, axis=1, keepdims=True)
    origin = inv[:, None, :3, 3] + start * inv[:, None, :3, 2] + x[:, None] * inv[:, None, :3, 0]
    directions = axis.tolist()
    cast = tree.ray_cast

    def depth(y):
        starts = origin + y[..., None] * inv[:, None, :3, 1]
        hits = (cast(p, d)[3] for pts, d in zip(starts.tolist(), directions) for p in pts)
        dist = np.fromiter(hits, float, count=starts.shape[0]*starts.shape[1])
        # A miss is converted from None to NaN by NumPy.
        return start + sign * dist.reshape(starts.shape[:2]) / norm
    return depth


def camera(hips, yaw, pitch, center):
    """The web viewer's orthographic lens, recentered on the rolling shoulders."""
    cy, sy = np.cos(yaw), np.sin(yaw)
    cp, sp = np.cos(pitch), np.sin(pitch)
    lens = np.array([[cy, -sy, 0.], [sy*sp, cy*sp, cp], [-sy*cp, -cy*cp, sp]])
    view = hips.copy()
    view[:, :3, :3] = lens @ hips[:, :3, :3]
    # Measure across the projected neck even if the whole figure has rolled.
    z = view[:, :2, 2]
    z = z / np.linalg.norm(z, axis=1, keepdims=True)
    axes = np.stack((z[:, ::-1]*[1., -1.], z), axis=1)
    view[:, :2, :3] = axes @ view[:, :2, :3]
    view[:, :3, 3] = -view[:, :3, :3] @ center
    return view


def boundary(test, shape, extent):
    """Locate the first head pixel along vertical scan lines to within .0005 units."""
    lo, hi = np.full(shape, -extent), np.full(shape, extent)
    for _ in range(12):
        mid = .5 * (lo + hi)
        inside = test(mid)
        hi = np.where(inside, mid, hi)
        lo = np.where(inside, lo, mid)
    return hi


def check(path, samples=1):
    scene = Scene(path, samples=samples)
    outfit = scene.doc['extras']['outfit']
    head = scene.surface('CTRL · head', 'Velvet')
    body = scene.surface('Feet and belly', 'Velvet')
    shirt = scene.surface('CTRL · hem', 'Knit' if outfit == 'daisy' else 'Cotton')
    collar = scene.surface('CTRL · collar', 'Cotton')
    hips = scene.transform('CTRL · hips', 'Y up')
    count = len(scene.frames)
    vertices = head[2]
    width = float(np.ptp(vertices[:, 0]))
    # Follow the center of the bottom ring (the same material points every
    # frame). The lowest visible point changes with every nod and is a poor
    # proxy for how far the neck slides relative to the shoulders.
    bottom = vertices[np.isclose(vertices[:, 2], vertices[:, 2].min())]
    chin = head[1] @ np.r_[bottom.mean(axis=0), 1.]
    drift = np.linalg.norm(chin[:, :2] - chin[0, :2], axis=1) / width
    peak = int(drift.argmax())
    assert drift[peak] < .07, ('chin drift / width', scene.frames[peak], drift[peak])

    # Opposed rays through the center and a ring, slightly off the polar vertices.
    angles = np.arange(12)*np.pi/6 + .037
    x = np.r_[.004, width*.14*np.sin(angles)]
    y = np.r_[.002, width*.14*np.cos(angles)]
    view = np.broadcast_to(np.eye(4), (count, 4, 4))
    underside = rays(head, view, x, 0., 1)(y)
    top = rays(body, view, x, 3.)(y)
    garment = np.fmax(rays(shirt, view, x, 3.)(y), rays(collar, view, x, 3.)(y))
    margins = []
    for name, overlap in [('body', top - underside), ('clothes', garment - underside)]:
        bad = ~np.isfinite(overlap) | (overlap <= 0)
        # Also guard against burying the head in the sweater to hide a seam.
        bad[:, 0] |= (overlap[:, 0] < .04*width) | (overlap[:, 0] > .18*width)
        if bad.any():
            i, j = np.argwhere(bad)[0]
            raise AssertionError((name, scene.frames[i], x[j], y[j], overlap[i, j]))
        margins.append(f"{name} center min {overlap[:, 0].min():.4f}, ring min {overlap[:, 1:].min():.4f}")

    # Test what is actually visible, allowing the collar to occlude the jaw.
    center = chin[0, :3]
    front = camera(hips[:1], 0., .069, center)
    x = np.array([-.25, 0., .25]) * width
    face, torso, fabric, leaves = [rays(part, front, x, 3.) for part in (head, body, shirt, collar)]

    def visible(y):
        other = np.fmax(torso(y), np.fmax(fabric(y), leaves(y)))
        return face(y) > np.nan_to_num(other, nan=-np.inf)

    left, mid, right = boundary(visible, (1, len(x)), .30*width)[0]
    sag = (left+right)/2 - mid
    assert sag > .015*width, ('flat chin line', sag, width)

    # Orthographic zoom only rescales distances. Test the central 40% of the
    # head and allow a natural notch where the cheek overhangs each shoulder.
    views = [(a, .069) for a in (0, 45, -45, 90, -90, 180)] + [(0, -.32), (0, .4)]
    # The desktop camera sits just below the web camera. Include the
    # oblique view where the far side of the collar is most exposed in nap.
    views += [(a, .024) for a in (-55, -45, 0, 45, 55)]
    x = np.linspace(-.2, .2, 5) * width
    for yaw, pitch in views:
        view = camera(hips, np.radians(yaw), pitch, center)
        face = rays(head, view, x, 3.)
        # A deep bow seen from above can project the jaw more than .49
        # units below the neutral chin. Scale only the search window.
        reach = .30*width
        edge = boundary(lambda y: np.isfinite(face(y)), (count, len(x)), reach)
        # The torso or clothes must extend past the projected bottom of the head.
        inside = edge + .005
        covered = np.zeros_like(edge, bool)
        for part in (body, shirt, collar):
            covered |= np.isfinite(rays(part, view, x, 3.)(inside))
        good = covered & np.isfinite(face(inside)) & (np.abs(edge) < reach-.001)
        if not good.all():
            i, j = np.argwhere(~good)[0]
            raise AssertionError(('neck projection', scene.frames[i], yaw, pitch, x[j], edge[i, j]))

    print(f"{outfit} {count-1} poses × {len(views)} views, max chin drift {drift[peak]:.2%} "
          f"at {scene.frames[peak]}, visible chin sag {sag:.4f}, " + ', '.join(margins))


if __name__ == '__main__':
    paths = sys.argv[sys.argv.index('--')+1:]
    samples = 4 if '--smooth' in paths else 1
    paths = [name for name in paths if name != '--smooth']
    assert paths, 'Pass one or more Snowberry GLBs after --'
    for path in paths:
        check(Path(path), samples)
