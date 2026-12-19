"""Render chosen action markers from an artist-edited Snowberry.blend.

Open with blender -b FILE.blend --disable-autoexec -P art/render_saved.py --
and pass --out, --states, etc. Never modifies or saves the source file.
"""
import argparse
import json
from pathlib import Path
import sys

import bpy


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--size',type=int,default=480)
    parser.add_argument('--samples',type=int,default=16)
    parser.add_argument('--states',nargs='+')
    parser.add_argument('--frames',nargs='+',type=int)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    scene=bpy.context.scene
    states=json.loads(Path(__file__).with_name('states.json').read_text(encoding='utf-8'))
    states+=json.loads(Path(__file__).with_name('reactions.json').read_text(encoding='utf-8'))
    catalog={s['id']:s for s in states}
    starts={m.name.split(' · ')[0]:m.frame for m in scene.timeline_markers}
    if not scene.camera or not all(s in starts and s in catalog for s in (args.states or catalog)):
        parser.error('Expected a Snowberry scene with matching camera and action markers')
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=args.samples
    scene.cycles.use_denoising=False
    scene.render.use_persistent_data=True
    scene.render.resolution_x=scene.render.resolution_y=args.size
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=True
    for name in args.states or catalog:
        out=args.out.resolve()/name
        out.mkdir(parents=True,exist_ok=True)
        count=catalog[name]['frames']
        for i in args.frames or range(count):
            if not 0<=i<count:
                parser.error(f'Frame {i} is outside {name}')
            dest=out/f'{i:03}.png'
            if args.resume and dest.exists(): continue
            scene.frame_set(starts[name]+i)
            scene.render.filepath=str(dest)
            bpy.ops.render.render(write_still=True)


if __name__=='__main__': main()
