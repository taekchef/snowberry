"""Blender 4.3+ headless builder. See README.md for examples."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from character import Flurry
from forms import place
from rig import Rig
from timeline import Tracks, organize
from motion import pose, performance, Pose

OUTFITS = tuple(json.loads(Path(__file__).with_name('outfits.json').read_text('utf-8')))


def aim(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z', 'Y').to_euler()


def studio(scene, size, samples):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.sample_clamp_indirect = 2
    scene.cycles.use_guiding = False
    scene.cycles.seed = 9
    scene.render.use_persistent_data = True
    scene.render.fps = 20
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.film_transparent = True
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.exposure = 0.
    world = bpy.data.worlds.new("Warm porcelain")
    world.use_nodes = True
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs['Color'].default_value = (1., .932, .973, 1)
    bg.inputs['Strength'].default_value = .314
    camera = place(bpy.data.objects.new("Portrait · orthographic",
                   bpy.data.cameras.new("Product lens")), pos=(0, -14, 3.04))
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 4.31
    aim(camera, (0, 0, 2.065))
    scene.camera = camera

    def lamp(name, pos, color, size, energy, target=(0, 0, 1.7)):
        data = bpy.data.lights.new(name, "AREA")
        data.energy = energy
        data.color = color
        data.shape = 'DISK'
        data.size = size
        obj = place(bpy.data.objects.new(name, data), pos=pos)
        aim(obj, target)
    lamp("A · silk key", (-4.35, -4.65, 6.87), (1, .81, .759), 5.47, 141)
    lamp("B · sky fill", (4.51, -3.5, 4.13), (.976, .982, 1), 4.564, 153)
    lamp("C · sun rim", (2, 2.7, 5.31), (1, .83, .65), 3.8, 154)
    lamp("D · bounce", (-1, -3.2, -.6), (1, .66, .54), 5, 36)
    lamp("E · velvet edge", (-2.96, 3.79, 3.1), (1, .784, .72), 1.8, 143)
    return camera


def render(scene, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--costume', choices=OUTFITS, default='berry')
    parser.add_argument('--neutral', action='store_true')
    parser.add_argument('--small', action='store_true', help='Optical size for a 14–22 pixel face')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--size', type=int, default=640)
    parser.add_argument('--samples', type=int, default=16)
    parser.add_argument('--save', action='store_true')
    parser.add_argument('--turn', type=float, default=0)
    parser.add_argument('--states', nargs='+', help='state IDs or all')
    parser.add_argument('--frames', nargs='+', type=int, help='indices within each loop')
    parser.add_argument('--fraction', nargs='+', type=float, help='sample fractions of each loop')
    parser.add_argument('--resume', action='store_true')
    parser.add_argument('--spin', type=int, default=0, help='render N turntable samples')
    parser.add_argument('--bake', action='store_true', help='save editable scene with animation tracks')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    args.out = args.out.resolve()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    studio(scene, args.size, args.samples)
    model = Flurry(args.costume, small=args.small)
    rig = Rig(model)
    states = json.loads(Path(__file__).with_name("states.json").read_text(encoding="utf-8"))
    if args.bake or (args.states and "all" not in args.states):
        states.extend(json.loads(Path(__file__).with_name("reactions.json").read_text(encoding="utf-8")))
    if args.states and "all" not in args.states:
        states = [s for s in states if s["id"] in args.states]
        if len(states) != len(set(args.states)):
            parser.error("unknown state")
    rig.apply(Pose() if args.neutral else pose("arrow", 0), math.radians(args.turn))
    args.out.mkdir(parents=True, exist_ok=True)
    if args.bake:
        tracks = Tracks(rig.controls)
        frame = 1
        for state in states:
            name, size = state['id'], state['frames']
            scene.timeline_markers.new(name+" · "+state["action"], frame=frame)
            for sample in performance(state):
                rig.apply(sample)
                tracks.record()
            frame += size
        scene.frame_start, scene.frame_end = 1, frame-1
        tracks.bake()
        scene.frame_set(1)
        organize(scene, model, rig, states)
    if args.save or args.bake:
        scene.render.filepath = "//frames/"
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.out/'Snowberry.blend'), compress=True)
        if args.bake:
            return
    if args.spin:
        for i in range(args.spin):
            dest = args.out/'spin'/f"{i:03}.png"
            if args.resume and dest.exists():
                continue
            rig.apply(Pose() if args.neutral else pose("arrow", 0), math.tau*i/args.spin)
            render(scene, dest)
        return
    if not args.states:
        render(scene, args.out/'portrait.png')
        return
    for state in states:
        name, size = state["id"], state["frames"]
        frames = args.frames or range(size)
        if args.fraction:
            frames = [int(v*size) % size for v in args.fraction]
        for i in frames:
            file = args.out/name/f"{i:03}.png"
            if args.resume and file.exists():
                continue
            rig.apply(pose(name, i/size), math.radians(args.turn))
            render(scene, file)


if __name__ == '__main__':
    main()
