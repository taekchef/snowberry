"""Open the saved Blender file in a separate process and verify the baked tracks."""
import json
from pathlib import Path
import sys
from math import isclose
import bpy

art = Path(__file__).resolve().parents[1]/"art"
sys.path.insert(0, str(art))
from motion import pose

states = json.loads((art/'states.json').read_text(encoding='utf-8'))
states += json.loads((art/'reactions.json').read_text(encoding='utf-8'))
scene = bpy.context.scene
assert len(scene.timeline_markers) == len(states)
assert scene.frame_end == sum(s['frames'] for s in states)
assert scene.render.fps == 20
assert len(bpy.data.actions) > 30
assert not any(image.filepath for image in bpy.data.images if image.source == 'FILE')
assert not any(text.use_module for text in bpy.data.texts)
assert scene.render.filepath == '//frames/'
for screen in bpy.data.screens:
    for area in screen.areas:
        for view in area.spaces:
            if view.type=='FILE_BROWSER' and view.params:
                assert view.params.directory in (b'//',b''), view.params.directory
markers = {m.frame: m.name for m in scene.timeline_markers}
root = bpy.data.objects['雪美 · Flurry']
head = bpy.data.objects['CTRL · head']
body = bpy.data.objects['CTRL · hips']
neck = bpy.data.objects['CTRL · neck']
assert head.parent == neck and neck.parent == body
props = [o for o in bpy.data.objects if o.name.startswith("PROP · ")]
registered = {o.name.split(' · ')[1] for o in props}
used = set()
assert len(registered) == len(props)
frame = 1


def match(actual, expected):
    if len(actual) != len(expected) or not all(isclose(a,b,abs_tol=1e-5) for a,b in zip(actual,expected)):
        raise AssertionError((scene.frame_current,actual,expected))


for state in states:
    name = state['id']
    assert markers[frame].startswith(name+' · ')
    for i in range(state['frames']):
        scene.frame_set(frame+i)
        p = pose(name, i/state['frames'])
        assert p.props.keys() <= registered, (name, p.props.keys()-registered)
        used.update(p.props)
        match(root.location,(p.dx,p.depth,p.jump))
        match(head.rotation_euler,(p.pitch,p.tilt,p.yaw))
        match(body.rotation_euler,(p.forward,p.lean,0.))
        match(body.scale,(1/p.squash**.32,1/p.squash**.15,p.squash))
        # The skull follows the jump without inheriting the full torso squash.
        stretch = p.squash**.2
        match([a*b for a,b in zip(body.scale, neck.scale)],
              (stretch**-.32, stretch**-.15, stretch))
        for obj in props:
            prop = obj.name.split(' · ')[-1]
            if prop in p.props:
                pos, angles, size = p.props[prop]
                match(obj.location,pos)
                match(obj.rotation_euler,angles)
                match(obj.scale,(size,)*3)
            else:
                assert obj.scale.x < .0001
    frame += state['frames']
assert registered == used, ('unused props',registered-used)
print(f"Verified {len(states)} markers and {frame-1} frames. {len(scene.objects)} objects, {len(bpy.data.actions)} actions.")
if '--' in sys.argv:
    out = Path(sys.argv[sys.argv.index('--')+1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    scene.render.resolution_percentage = 40
    scene.cycles.samples = 12
    for which in [1, 78, 238, 572, 841, 1360]:
        scene.frame_set(which)
        scene.render.filepath = str(out/f"{which:04}.png")
        bpy.ops.render.render(write_still=True)
