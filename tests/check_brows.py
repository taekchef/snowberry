"""Check brow paint against the actual forehead without rendering any frames.

    blender -b --factory-startup -t 1 --python-exit-code 1 -P tests/check_brows.py

Optionally append -- followed by exported GLB files to test their keyframes
and three intermediate poses per frame interval, including loop boundaries.

Distances are signed offsets along the head's local front axis, in scene
units. Positive means outside. Frame numbers are zero-based, as in motion.py.
"""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
import numpy as np

ART = Path(__file__).resolve().parents[1] / 'art'
sys.path[:0] = [str(ART), str(ART.parent / 'tests')]
from check_neck import Scene
from character import Flurry
from motion import pose
from rig import Rig


def samples(brow):
    patch, = [obj for obj in brow.children if obj.name.startswith('Brow · mint')]
    mesh = patch.data
    colors = mesh.color_attributes['Pigment']
    assert colors.domain == 'POINT' and len(colors.data) == len(mesh.vertices)
    alpha = np.array([val.color[3] for val in colors.data])
    xyz = np.array([v.co for v in mesh.vertices])
    assert np.isfinite(alpha).all() and alpha.max() >= .5
    # Only fully transparent vertices may sink into the fleece. Also test
    # inside the fading outer triangles, beyond the last visible vertex ring.
    mesh.calc_loop_triangles()
    triangles = np.array([tri.vertices[:] for tri in mesh.loop_triangles])
    visible = alpha > 0
    corners = visible[triangles]
    rim = triangles[corners.any(axis=1) & ~corners.all(axis=1)]
    points = np.vstack((xyz[visible], xyz[rim].mean(axis=1)))
    return patch, points, alpha[visible]


def measure(cast, matrix, points, alpha):
    xyz = points @ matrix[:3, :3].T + matrix[:3, 3]
    # Cast from in front of the face. The first hit is the actual triangulated
    # surface, including any difference from the analytic front(x, z) function.
    hits = (cast((x, -2., z), (0., 1., 0.))[0] for x, _, z in xyz.tolist())
    forehead = np.fromiter((p.y if p is not None else np.nan for p in hits),
                           float, count=len(points))
    gap = forehead - xyz[:, 1]
    if not np.isfinite(gap).all():
        raise AssertionError('Brow sample falls outside the forehead')
    vertices = gap[:len(alpha)]
    return gap.min(), gap.max(), vertices.min(), vertices[alpha >= .5].min()


def report(label, frames, depth):
    def rate(values):
        count = np.count_nonzero(values < 0)
        return f'{count}/{len(values)} ({count/len(values):.2%})'

    def describe(rows):
        return (f'gap [{rows[:, 0].min():+.6f}, {rows[:, 1].max():+.6f}], '
                f'clipped frames {rate(rows[:, 0])}')

    for j, side in enumerate(('L', 'R')):
        rows = depth[:, j]
        name, frame, _ = frames[rows[:, 0].argmin()]
        print(f'{label} {side}  {describe(rows)}, closest at {name}[{frame}]')
    # Count each frame once, even when both brows intersect.
    lowest = depth.min(axis=1)
    p5, median, p95 = np.percentile(depth[:, :, 0], (5, 50, 95))
    print(f'{label} either  clipped frames {rate(lowest[:, 0])}, '
          f'visible vertices {rate(lowest[:, 2])}, alpha >= .5 {rate(lowest[:, 3])}')
    tug = depth[[name == 'tug' for name, _, _ in frames]]
    if len(tug):
        print(f'{label} tug  gap [{tug[:, :, 0].min():+.6f}, {tug[:, :, 1].max():+.6f}], '
              f'clipped frames {rate(tug[:, :, 0].min(axis=1))}')
    print(f'{label} minimum gap per brow per frame  '
          f'p05 {p5:+.6f}, median {median:+.6f}, p95 {p95:+.6f}', flush=True)


def inspect(small, frames):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Both outfits use the same sculpt and eyes. The optical (tiny) version
    # changes the arch geometry and therefore needs a separate build.
    model = Flurry('berry', small=small)
    rig = Rig(model)
    sculpt, = [obj for obj in model.head.children if obj.name.startswith('Flurry · sculpt')]
    sculpt.data.calc_loop_triangles()
    base = sculpt.matrix_parent_inverse @ sculpt.matrix_basis
    tree = BVHTree.FromPolygons([base @ v.co for v in sculpt.data.vertices],
                                [tri.vertices[:] for tri in sculpt.data.loop_triangles],
                                all_triangles=True)
    brows = [eye[2] for eye in model.eyes]
    assert all(brow.parent == model.head for brow in brows)
    patches = [samples(brow) for brow in brows]
    cache = [{}, {}]
    depth = np.zeros((len(frames), 2, 4))
    ray = tree.ray_cast
    for i, (_, _, q) in enumerate(frames):
        rig.apply(q)
        for j, (brow, (patch, points, alpha)) in enumerate(zip(brows, patches)):
            # Evaluate local transforms directly. Head motion cancels because
            # both surfaces are attached to it. Reuse identical rigid poses.
            mat = np.asarray(brow.matrix_parent_inverse @ brow.matrix_basis
                             @ patch.matrix_parent_inverse @ patch.matrix_basis)
            key = mat.tobytes()
            if key not in cache[j]:
                cache[j][key] = measure(ray, mat, points, alpha)
            depth[i, j] = cache[j][key]
    assert all(len(c) > 1 for c in cache), 'No brow animation was sampled'
    report('tiny' if small else 'regular', frames, depth)
    return depth[:, :, 0].min() >= 0


def inspect_glb(path):
    scene = Scene(path)
    tree, _, _ = scene.surface('CTRL · head', 'Velvet')
    minimum, maximum, count = float('inf'), float('-inf'), 0
    for node in ('CTRL · brow', 'CTRL · brow.001'):
        # In the GLB the feathered edge is preblended, so even the outer
        # ring must clear the forehead. Include the whole patch here.
        _, _, xyz = scene.surface(node, 'Ink')
        matrices = scene.transform(node, root='CTRL · head')
        points = xyz.astype(float)
        alpha = np.ones(len(points))
        cache = {}
        begin = 1    # index 0 is the unanimated rest pose
        for clip in scene.doc['animations']:
            end = begin + clip['extras']['frames']
            for frame in range(begin, end):
                after = frame+1 if frame+1 < end else (begin if clip['extras']['loop'] else frame)
                a, q, s = Matrix(matrices[frame]).decompose()
                b, r, t = Matrix(matrices[after]).decompose()
                for fraction in (0., .25, .5, .75):
                    if not fraction or np.array_equal(matrices[frame], matrices[after]):
                        mat = matrices[frame]
                    else:
                        mat = np.asarray(Matrix.LocRotScale(a.lerp(b, fraction),
                                         q.slerp(r, fraction), s.lerp(t, fraction)))
                    key = mat.tobytes()
                    if key not in cache:
                        cache[key] = measure(tree.ray_cast, mat, points, alpha)
                    low, high = cache[key][:2]
                    if low < 0:
                        raise AssertionError((path.name, node, scene.frames[frame], fraction, low))
                    minimum, maximum = min(minimum, low), max(maximum, high)
                    count += 1
            begin = end
        assert begin == len(matrices) and len(cache) > 1
    print(f'{path.name} {count} brow poses including interpolation, '
          f'gap [{minimum:+.6f}, {maximum:+.6f}]', flush=True)


def main():
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Use a fresh background Blender process with --factory-startup')
    states = [item for f in ('states', 'reactions') for item in
              json.loads((ART / (f + '.json')).read_text(encoding='utf-8'))]
    frames = [(s['id'], i, pose(s['id'], i/s['frames'])) for s in states for i in range(s['frames'])]
    results = [inspect(small, frames) for small in (False, True)]
    assert all(results), 'Mint eyebrow intersects forehead'
    if '--' in sys.argv:
        for filename in sys.argv[sys.argv.index('--')+1:]:
            inspect_glb(Path(filename))


if __name__ == '__main__':
    main()
