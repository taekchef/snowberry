"""Check mouth paint, embedded edges and profile contact. No rendering or writes.

    blender -b --factory-startup -t 1 --python-exit-code 1 -P tests/check_mouth.py -- build/model/*/Snowberry.blend
    blender -b --factory-startup -t 1 --python-exit-code 1 -P tests/check_mouth.py -- --art art

The six fixed mouth expressions share their geometry between outfits. The
optional source check builds both regular and optical-size meshes in memory.
"""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

sys.dont_write_bytecode = True


def geometry(obj, matrix):
    mesh = obj.data
    mesh.calc_loop_triangles()
    xyz = np.array([v.co for v in mesh.vertices], float)
    faces = np.array([tri.vertices[:] for tri in mesh.loop_triangles])
    return xyz @ matrix[:3, :3].T + matrix[:3, 3], faces


def surface(points, faces):
    return BVHTree.FromPolygons(points.tolist(), faces.tolist(), all_triangles=True)


def gap(tree, points):
    """Positive offsets are in front of the support in head-local coordinates."""
    cast = tree.ray_cast
    hits = (cast((x, -3., z), (0., 1., 0.))[0] for x, _, z in points.tolist())
    depth = np.fromiter((p.y if p is not None else np.nan for p in hits), float, count=len(points))
    return depth - points[:, 1]


def edges(faces):
    return np.sort(faces[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1)


def check_patch(obj, matrix, head):
    xyz, triangles = geometry(obj, matrix)
    # A return connects one painted boundary vertex to another vertex
    # directly behind it. The vertical strip deliberately crosses the skin.
    links = edges(triangles)
    delta = xyz[links[:, 1]] - xyz[links[:, 0]]
    vertical = (np.abs(delta[:, [0, 2]]).max(axis=1) < 1e-7) & (np.abs(delta[:, 1]) > 1e-4)
    back = {a: b for a, b in links[vertical]}
    assert back and len(set(back.values())) == len(back), (obj.name, 'missing return')
    wall = np.isin(triangles, list(back.values())).any(axis=1)
    top = triangles[~wall]
    seams = Counter(map(tuple, edges(triangles[wall])))
    outline = Counter(map(tuple, edges(top)))
    neighbors = defaultdict(set)
    for a, b in outline:
        neighbors[a].add(b)
        neighbors[b].add(a)
    seen, pending = set(), {top[0, 0]}
    while pending:
        a = pending.pop()
        seen.add(a)
        pending.update(neighbors[a]-seen)
    assert len(seen) == len(neighbors), (obj.name, 'disconnected paint')
    # The radial fill has a microscopic inner ring at its pole. Check the
    # entire outer perimeter, including end caps of the stroke meshes.
    perimeter = [(a, b) for (a, b), count in outline.items()
                 if count == 1 and np.linalg.norm(xyz[a]-xyz[b]) > 1e-5]
    assert perimeter, (obj.name, 'no perimeter')
    for a, b in perimeter:
        assert a in back and b in back and seams[a, b] == 1, (obj.name, 'open rim', a, b)
        assert seams[tuple(sorted((back[a], back[b])))] == 1, (obj.name, 'broken return')
        assert seams[a, back[a]] == seams[b, back[b]] == 2, (obj.name, 'unjoined side')
    if obj.name == 'Mouth · frown':
        # The chin stays visible beneath the lifted centre, even in the tiny rig.
        rim = xyz[list(back)]
        reflected = rim * (-1, 1, 1)
        errors = np.linalg.norm(rim[:, None] - reflected[None, :], axis=2)
        assert errors.min(axis=1).max() < 1e-5, (obj.name, 'off centre')
        middle = rim[np.abs(rim[:, 0]) < .01, 2]
        assert middle.size and middle.min() > rim[:, 2].min()+.04, (obj.name, 'flat lower edge')
    rear = xyz[[[back[a], back[b]] for a, b in perimeter]]
    steps = np.linspace(0., 1., 9)[:, None, None]
    embedded = gap(head, (rear[:, 0] + steps*(rear[:, 1]-rear[:, 0])).reshape(-1, 3))
    assert embedded.max() < 0, (obj.name, 'rim above the face', embedded.max())

    # Sample each top triangle and edge. A continuous perimeter crossing
    # the skin also needs to project onto the head in both profile views.
    pairs = xyz[np.array(list(outline))]
    fractions = np.array([.25, .5, .75])[:, None, None]
    along = pairs[:, 0] + fractions*(pairs[:, 1]-pairs[:, 0])
    samples = np.vstack((xyz[np.unique(top)], xyz[top].mean(axis=1), along.reshape(-1, 3)))
    clearance = gap(head, samples)
    assert clearance.min() > 0, (obj.name, 'paint buried in the face', clearance.min())
    for direction in ((1., 0., 0.), (-1., 0., 0.)):
        for point in xyz[list(back.values())].tolist():
            assert head.ray_cast(point, direction)[0] is not None, (obj.name, 'detached in profile')
    return samples, surface(xyz, top), clearance.min(), embedded.max()


def check(label):
    scene = bpy.context.scene
    root = scene.objects['CTRL · head']
    skin = scene.objects['Flurry · sculpt']
    mouths = [obj for obj in root.children_recursive
              if obj.type == 'MESH' and obj.name.startswith('Mouth · ')]
    head = surface(*geometry(skin, np.eye(4)))
    patches = defaultdict(list)
    # Controls switch expressions by scaling inactive pieces almost to zero.
    # Read each baked control at a frame where it is actually visible.
    groups = sorted({obj.parent for obj in mouths}, key=lambda obj: obj.name)
    for control in groups:
        action = control.animation_data and control.animation_data.action
        if action:
            scale = action.fcurves.find('scale', index=0)
            if scale:
                frame = next(i for i in range(scene.frame_start, scene.frame_end+1)
                             if scale.evaluate(i) > .5)
                scene.frame_set(frame)
        assert control.scale.x > .5, (label, control.name, 'hidden expression')
        inv = skin.matrix_world.inverted()
        for obj in mouths:
            if obj.parent == control:
                name = obj.name.split(' · ')[1].split('.')[0]
                patches[name].append(check_patch(obj, np.asarray(inv @ obj.matrix_world), head))

    expected = Counter(('smile', 'smile', 'tip', 'tip', 'join', 'open', 'tongue',
                        'o', 'little tongue', 'gasp', 'gasp tongue', 'pursed', 'pout tip', 'pout tip', 'frown'))
    assert {key: len(values) for key, values in patches.items()} == expected, label
    distances = []
    # A tongue stays fully inside the opening. The other accents only
    # overlap part of the lower layer, e.g. a cap covers one stroke end.
    for upper, lower in [('join', 'smile'), ('tip', 'smile'), ('smile', 'open'),
                         ('join', 'open'), ('tongue', 'open'), ('little tongue', 'o'),
                         ('gasp tongue', 'gasp'), ('pout tip', 'pursed')]:
        for points, _, _, _ in patches[upper]:
            for base, tree, _, _ in patches[lower]:
                if upper == 'tip' and points[:, 0].mean()*base[:, 0].mean() < 0:
                    continue
                offset = gap(tree, points)
                hit = np.isfinite(offset)
                assert hit.any() and ('tongue' not in upper or hit.all()), (upper, lower, 'no support')
                nearest = offset[hit].min()
                assert nearest > 0, (label, upper, lower, 'layer intersection', nearest)
                distances.append(nearest)
    all_parts = [p for group in patches.values() for p in group]
    print(f'{label}: {len(all_parts)} patches, {len(distances)} layer pairs, both profiles, '
          f'min face gap {min(p[2] for p in all_parts):.6f}, '
          f'min layer gap {min(distances):.6f}, shallowest return {max(p[3] for p in all_parts):.6f}',
          flush=True)


def main():
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Use a fresh background Blender process with --factory-startup')
    parser = argparse.ArgumentParser()
    parser.add_argument('files', nargs='*', type=Path)
    parser.add_argument('--art', type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if not args.files and not args.art:
        parser.error('Pass .blend files or --art PATH')
    for path in args.files:
        bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), load_ui=False, use_scripts=False)
        check(str(path))
    if args.art:
        sys.path.insert(0, str(args.art.resolve()))
        from character import Flurry
        for tiny in (False, True):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            Flurry('berry', small=tiny)
            bpy.context.view_layer.update()
            check('tiny' if tiny else 'regular')


if __name__ == '__main__':
    main()
