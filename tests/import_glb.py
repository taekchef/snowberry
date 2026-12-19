"""Read each GLB back with Blender 4.3's stock glTF importer, in a fresh scene."""
from collections import Counter
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'art'))
from motion import pose


def load(path):
    # Never replace an artist's open project.
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Use a new background Blender process with --factory-startup')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=20
    # The default rig display adds a separate icosphere to the scene.
    assert bpy.ops.import_scene.gltf(filepath=str(path.resolve()),disable_bone_shape=True)=={'FINISHED'}
    states = [s for file in ('states','reactions') for s in
              json.loads((ROOT/'art'/(file+'.json')).read_text('utf-8'))]
    lengths={s['id']:s['frames'] for s in states}
    one_shots={s['id'] for s in states if not s.get('loop',True)}
    kinds=Counter(obj.type for obj in scene.objects)
    with path.open('rb') as src:
        header=src.read(20)
        document=json.loads(src.read(int.from_bytes(header[12:16],'little')))
    assert kinds['MESH']==len(document['meshes']) and kinds['ARMATURE']==1
    plain=[(o.name,len(o.data.vertices)) for o in scene.objects
           if o.type=='MESH' and not o.data.color_attributes]
    assert not plain,plain
    skin=scene.objects['Feet and belly']
    assert any(m.type=='ARMATURE' and m.object for m in skin.modifiers)
    seen=set()
    tracks={}
    channels=0
    for obj in scene.objects:
        if obj.animation_data is None:
            continue
        for track in obj.animation_data.nla_tracks:
            seen.add(track.name)
            assert len(track.strips)==1
            action=track.strips[0].action
            a,b=action.frame_range
            assert abs(a)<1e-4 and abs(b-lengths[track.name])<1e-4,(action.name,a,b)
            tracks[obj.name,track.name]=action
            for curve in action.fcurves:
                assert len(curve.keyframe_points)>=2
                start = b-1 if track.name in one_shots else 0
                assert abs(curve.evaluate(start)-curve.evaluate(b))<1e-4,action.name
                channels+=1
    assert seen==set(lengths)
    # Evaluate the actual imported F-curves, including Blender's y-up conversion.
    root=scene.objects['雪美 · Flurry']
    total=0
    for name,count in lengths.items():
        # A glTF animation may omit constant position. Restore the origin
        # before switching clips so it cannot inherit the previous motion.
        root.animation_data.action=None
        root.location=(0.,0.,0.)
        root.animation_data.action=tracks.get((root.name,name))
        for i in range(count):
            scene.frame_set(i)
            state=pose(name,i/count)
            wanted=Vector((state.dx,state.depth,state.jump))
            position=root.matrix_world.translation
            if (position-wanted).length>1e-4:
                raise AssertionError((name,i,tuple(position),tuple(wanted)))
        total+=count
    print(f'Verified import: {path}, {kinds["MESH"]} meshes, {len(seen)} clips, '
          f'{channels} curves, {total} motion samples.',flush=True)


if __name__=='__main__':
    for filename in sys.argv[sys.argv.index('--')+1:]:
        load(Path(filename))
