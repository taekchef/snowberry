"""Small parametric mesh library. Local axes +X right, -Y toward camera, +Z up."""
from math import atan2, cos, pi, sin, sqrt, tau
from functools import lru_cache

import bpy
from mathutils import Vector

ZERO = (0, 0, 0)
ONE = (1, 1, 1)


@lru_cache(None)
def rgb(value):
    """sRGB swatch to scene-linear color."""
    value = value.lstrip("#")
    c = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)


def mix(a, b, weight):
    return tuple(x + (y-x)*weight for x, y in zip(a, b))


def material(name, color, roughness=.55, specular=.29, *, plush=0, grain=0,
             emissive=0, vertex=False, metallic=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgb(color)
    m.use_nodes = True
    tree = m.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs['Base Color'].default_value = rgb(color)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Specular IOR Level'].default_value = specular
    shader.inputs['Metallic'].default_value = metallic
    if plush:
        shader.inputs['Sheen Weight'].default_value = plush
        shader.inputs['Sheen Roughness'].default_value = .62
    if vertex:
        attr = tree.nodes.new('ShaderNodeVertexColor')
        attr.layer_name = 'Pigment'
        attr.location = (-490, 340)
        tree.links.new(attr.outputs['Color'], shader.inputs['Base Color'])
    if emissive:
        shader.inputs['Emission Color'].default_value = rgb(color)
        shader.inputs['Emission Strength'].default_value = emissive
    if grain:
        # Very short velvet fibres. Generated space moves with every object.
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = grain
        noise.inputs["Detail"].default_value = 1.5
        noise.location = (-730, -240)
        bump = tree.nodes.new('ShaderNodeBump')
        bump.inputs["Strength"].default_value = .24
        bump.inputs["Distance"].default_value = .009
        bump.location = (-430, -100)
        tree.links.new(noise.outputs["Fac"], bump.inputs['Height'])
        tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])
    return m


def place(obj, parent=None, pos=ZERO, angles=ZERO, scale=ONE):
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = pos
    obj.rotation_euler = angles
    obj.scale = scale
    return obj


def pivot(name, parent=None, pos=ZERO, angles=ZERO):
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = 'CIRCLE'
    obj.empty_display_size = .15
    return place(obj, parent, pos, angles)


def surface(name, verts, faces, mat, parent=None, pos=ZERO, angles=ZERO, scale=ONE,
            colors=None, smooth=True, subdivision=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = place(bpy.data.objects.new(name, data), parent, pos, angles, scale)
    if mat:
        data.materials.append(mat)
    if colors:
        attr = data.color_attributes.new(name="Pigment", type='FLOAT_COLOR', domain='POINT')
        attr.data.foreach_set('color', [v for color in colors for v in color])
    if smooth:
        data.polygons.foreach_set('use_smooth', [True]*len(data.polygons))
    if subdivision:
        mod = obj.modifiers.new("Rounded seam", 'SUBSURF')
        mod.levels = mod.render_levels = subdivision
    return obj


def grid(name, segments, rows, fn, mat, parent=None, pos=ZERO, angles=ZERO, *,
         color=None, flip=False, wrap=True, subdivision=0, cap=False):
    verts, faces, pigment = [], [], []
    width = segments if wrap else segments+1
    for row in range(rows+1):
        for i in range(width):
            xyz = fn(i/segments, row/rows)
            verts.append(xyz)
            if color:
                pigment.append(color(*xyz))
        if row:
            for i in range(segments):
                a = (row-1)*width + i
                b = (row-1)*width + (i+1) % width
                face = (a, b, b+width, a+width)
                faces.append(tuple(reversed(face)) if flip else face)
    if cap:
        # Close both finite polar rings. Keep the existing profile and wind
        # each triangle opposite its neighbour along the shared edge.
        if not wrap or segments < 3 or rows < 1:
            raise ValueError('Caps require closed rings')
        for row in (0, rows):
            start = row*width
            xyz = tuple(sum(axis)/width for axis in zip(*verts[start:start+width]))
            center = len(verts)
            verts.append(xyz)
            if color:
                pigment.append(color(*xyz))
            for i in range(width):
                face = (center, start+i, start+(i+1)%width)
                faces.append(tuple(reversed(face)) if (row == 0) != flip else face)
    return surface(name, verts, faces, mat, parent, pos, angles, colors=pigment,
                   subdivision=subdivision)


def lathe(name, profile, mat, parent=None, pos=ZERO, angles=ZERO, *,
          n=48, depth=1, modify=None, color=None, subdivision=1):
    """Revolve (radius, height) pairs, in order from sole to crown."""
    def point(u, v):
        i = round(v*(len(profile)-1))
        r, z = profile[i]
        t = tau*u
        if modify:
            r, z = modify(r, z, t, i)
        return (r*sin(t), -depth*r*cos(t), z)
    return grid(name, n, len(profile)-1, point, mat, parent, pos, angles,
                color=color, subdivision=subdivision)


@lru_cache(None)
def ball_mesh(mat, rings):
    # Share geometry across details such as seeds, stitches and petals.
    n = rings*2
    data = bpy.data.meshes.new(mat.name + ' · oval ' + str(rings))
    verts = [(0, 0, -1)]
    for i in range(1, rings):
        lat = pi*(i/rings-.5)
        for j in range(n):
            verts.append((cos(lat)*sin(j*tau/n), -cos(lat)*cos(j*tau/n), sin(lat)))
    vertices_end = len(verts)
    verts.append((0, 0, 1))
    faces = []
    for j in range(n):
        j1 = (j+1) % n
        faces.append((0, 1+j1, 1+j))
        for i in range(rings-2):
            a = 1+i*n+j
            b = 1+i*n+j1
            faces.append((a, b, b+n, a+n))
        a = 1+(rings-2)*n
        faces.append((a+j, a+j1, vertices_end))
    data.from_pydata(verts, [], faces)
    data.polygons.foreach_set("use_smooth", [True]*len(faces))
    data.materials.append(mat)
    data.update()
    return data


def oval(name, pos, scale, mat, parent=None, angles=ZERO, rings=16):
    return place(bpy.data.objects.new(name, ball_mesh(mat, rings)), parent, pos, angles, scale)


def bead(name, pos, radius, mat, parent=None, rings=10):
    return oval(name, pos, (radius,)*3, mat, parent, rings=rings)


def block(name, pos, size, bevel, mat, parent=None, angles=ZERO):
    x, y, z = (n/2 for n in size)
    verts = [(i*x, j*y, k*z) for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5),
             (3, 2, 6, 7), (2, 0, 4, 6)]
    obj = surface(name, verts, faces, mat, parent, pos, angles, smooth=False)
    mod = obj.modifiers.new("Fillet", 'BEVEL')
    mod.width = bevel
    mod.segments = 5
    mod.harden_normals = True
    return obj


def stroke(name, points, radius, mat, parent=None, *, cyclic=False, taper=None,
           soften=True, caps=False, resolution=5):
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = '3D'
    data.resolution_u = resolution
    data.bevel_depth = radius
    data.bevel_resolution = 3
    data.use_fill_caps = True
    spline = data.splines.new('BEZIER' if soften else 'POLY')
    items = spline.bezier_points if soften else spline.points
    items.add(len(points)-1)
    for i, p in enumerate(points):
        items[i].co = p if soften else (*p, 1)
        if soften:
            items[i].handle_left_type = items[i].handle_right_type = 'AUTO'
        if taper:
            items[i].radius = taper[i]
    spline.use_cyclic_u = cyclic
    obj = place(bpy.data.objects.new(name, data), parent)
    data.materials.append(mat)
    if caps and not cyclic:
        for i in (0, -1):
            bead(name+" · tip", points[i], radius*(taper[i] if taper else 1), mat, parent)
    return obj


def ring(name, pos, radius, tube, mat, parent=None, angles=ZERO, ratio=1):
    def fn(u, v):
        r = radius + tube*cos(v*tau)
        return (sin(u*tau)*r, -cos(u*tau)*r*ratio, tube*sin(v*tau))
    return grid(name, 64, 12, fn, mat, parent, pos, angles)
