"""Untextured clay and control-cage turntables of the same Blender geometry.

For the edge pass, turn off smoothing modifiers and use a subset of the
original loops so a web-sized illustration remains readable. Curves, trim
and very small parts keep their solid material.
"""
import sys
import argparse
import math
from pathlib import Path

import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))

from build import render, studio
from character import Flurry
from motion import Pose
from forms import material, place
from rig import Rig


def cage_edges(obj, data):
    mesh = obj.data
    if not mesh.polygons or max(obj.dimensions) < .227 or obj.name.startswith(
            ('Eye ·', 'Mouth ·', 'Brow ·', 'Wreath ·', 'Pip ·')):
        return
    transformed = [obj.matrix_world @ v.co for v in mesh.vertices]

    def trace(indices, loop=False):
        points = [transformed[i] for i in indices]
        if len(points)<2:
            return
        line = data.splines.new('POLY')
        line.points.add(len(points)-1)
        line.points.foreach_set('co', [coord for p in points for coord in (*p, 1.)])
        line.use_cyclic_u = loop

    if obj.name.startswith('Belly and feet'):
        # Display the actual quad cage including the bridge between feet.
        for edge in mesh.edges:
            trace(edge.vertices)
        return
    # Mesh from forms.grid. Columns wrap around the rotational seam.
    face = mesh.polygons[0].vertices[:]
    if len(face) == 4 and face[:2] == (0, 1):
        cols, offset = face[-1], 0
        if cols < 2 or len(transformed)%cols:
            return
        rows = len(transformed)//cols
        skip_col = max(1, cols//(48 if cols >= 190 else 24))
        skip_row = 4 if rows > 100 else 1
    elif len(face) == 3 and 'oval' in mesh.name:
        # Shared UV-sphere, two polar vertices and latitude rings.
        n = int(round((1+(1+2*(len(transformed)-2))**.5)/2))
        cols, rows, offset = n*2, n-1, 1
        skip_col, skip_row = max(1,n//6), max(2,n//5)
        if rows*cols+2 != len(transformed):
            return
    else:
        return
    for j in range(0,rows,skip_row):
        if (transformed[offset+j*cols]-transformed[offset+j*cols+cols//2]).length < .045:
            continue
        trace(range(offset+j*cols,offset+(j+1)*cols),True)
    for i in range(0,cols,skip_col):
        idx = [offset+j*cols+i for j in range(rows)]
        if offset:
            idx = [0]+idx+[len(transformed)-1]
        trace(idx)


def style(model, wire):
    white = material("Biscuit porcelain", "f1eeec" if not wire else "ebf6ff", .68)
    dark = material("Graphite", "615567" if not wire else "768698", .56)
    gray = material("Stone", "c5bbbb" if not wire else "b2c5cf", .62)
    stroke = material("Contour", "3b485a", .69)
    m = model.m
    if wire:
        curves = bpy.data.curves.new("Selected mesh loops", 'CURVE')
        curves.dimensions = '3D'
        curves.bevel_resolution = 1
        curves.bevel_depth = .0038
        curves.resolution_u = 1
        curves.materials.append(stroke)
    bpy.context.view_layer.update()
    for obj in list(bpy.context.scene.objects):
        if obj.type not in ('MESH','CURVE'):
            continue
        if obj.parent and min(obj.parent.scale) < .001:
            continue
        if wire and obj.type == 'MESH':
            for mod in obj.modifiers:
                if mod.type == 'SUBSURF':
                    mod.show_render = False
            cage_edges(obj,curves)
        slots = obj.data.materials
        if not slots or slots[0] in (white,dark,gray):
            continue
        if slots[0] in (m['glass'],m['dark'], m['mouth'],m['lip']):
            slots[0] = dark
        elif slots[0] in (m['mint'],m['iris'],m['calyx'],m['green'],m['jam']):
            slots[0] = gray
        else:
            slots[0] = white
    if wire:
        obj = place(bpy.data.objects.new("Control cage · simplified", curves), model.root)
        obj.visible_shadow = False


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--mode', choices=['clay', 'wire'], required=True)
    p.add_argument('--costume',choices=('berry','daisy'),default='berry')
    p.add_argument('--size', type=int, default=576)
    p.add_argument('--samples', type=int, default=12)
    p.add_argument('--steps', type=int, default=48)
    p.add_argument('--resume',action='store_true')
    args = p.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    studio(scene,args.size,args.samples)
    model = Flurry(args.costume)
    rig = Rig(model)
    rig.apply(Pose())
    style(model,args.mode == 'wire')
    for i in range(args.steps):
        file = args.out.resolve()/args.mode/f"{i:03}.png"
        if args.resume and file.exists():
            continue
        model.root.rotation_euler.z = math.tau*i/args.steps
        render(scene,file)


if __name__ == '__main__':
    main()
