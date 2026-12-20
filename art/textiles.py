"""Procedural pigment, brushed microfibre and stockinette for the two outfits."""
import bpy
from forms import material, rgb


def painted(name, col, vertex=False):
    """Matte ink keeps its hue across the head's quick turns."""
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgb(col)
    m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    out = tree.nodes.new('ShaderNodeOutputMaterial')
    out.location = (220, 310)
    pigment = tree.nodes.new('ShaderNodeEmission')
    pigment.location = (-50, 310)
    pigment.inputs['Color'].default_value = rgb(col)
    if vertex:
        c = tree.nodes.new('ShaderNodeVertexColor')
        c.layer_name = 'Pigment'
        c.location = (-320, 310)
        tree.links.new(c.outputs['Color'], pigment.inputs['Color'])
    tree.links.new(pigment.outputs[0], out.inputs['Surface'])
    # Prevent Cycles from treating dozens of tiny ink patches as mesh lights.
    m.cycles.emission_sampling = 'NONE'
    return m


def fleece(name, col, *, vertex=True, glow=.247, density=62, spread=.233, loft=.118):
    m = material(name, col, .81, .148, vertex=vertex)
    tree = m.node_tree
    shader = tree.nodes.get('Principled BSDF')
    tint = shader.inputs['Base Color']
    if vertex:
        base = tint.links[0].from_node
        base.location = (-930, 440)
    else:
        base = tree.nodes.new('ShaderNodeRGB')
        base.location = (-930, 440)
        base.outputs[0].default_value = rgb(col)
    tex = tree.nodes.new('ShaderNodeTexCoord')
    tex.location = (-1510, 110)
    grain = tree.nodes.new('ShaderNodeTexNoise')
    grain.label = 'Close-cut fur'
    grain.location = (-1300, 96)
    grain.inputs['Scale'].default_value = density
    grain.inputs['Detail'].default_value = 1.7
    grain.inputs['Roughness'].default_value = .6
    tree.links.new(tex.outputs['Object'], grain.inputs['Vector'])
    mask = tree.nodes.new('ShaderNodeMath')
    mask.operation = 'MULTIPLY_ADD'
    mask.location = (-930, 101)
    mask.inputs[1].default_value = spread*2
    mask.inputs[2].default_value = 1-spread
    tree.links.new(grain.outputs['Fac'], mask.inputs[0])
    mix = tree.nodes.new('ShaderNodeVectorMath')
    mix.operation = 'SCALE'
    mix.location = (-605, 334)
    tree.links.new(base.outputs['Color'], mix.inputs[0])
    tree.links.new(mask.outputs[0], mix.inputs['Scale'])
    tree.links.new(mix.outputs[0], tint)
    tree.links.new(mix.outputs[0], shader.inputs['Emission Color'])
    shader.inputs['Emission Strength'].default_value = glow
    bump = tree.nodes.new('ShaderNodeBump')
    bump.location = (-525, -146)
    bump.inputs["Strength"].default_value = loft
    bump.inputs["Distance"].default_value = .011
    tree.links.new(grain.outputs['Fac'], bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])
    m.cycles.emission_sampling = 'NONE'
    return m


def jersey(name='Daisy · knitted red', color='df2039', columns=53):
    """Stockinette relief. Local Z offset varies in a chevron per column."""
    m = fleece(name, color, vertex=False, glow=.165, density=86, spread=.148)
    tree = m.node_tree
    tex = tree.nodes.get('Texture Coordinate')
    shader = tree.nodes.get('Principled BSDF')
    def op(kind, u, v, col, row):
        math = tree.nodes.new('ShaderNodeMath')
        math.operation = kind
        math.location = (col*190-2730, row*212-1000)
        for i, x in enumerate((u, v)):
            if isinstance(x, (float, int)):
                math.inputs[i].default_value = x
            else:
                tree.links.new(x, math.inputs[i])
        return math.outputs[0]
    separate = tree.nodes.new('ShaderNodeSeparateXYZ')
    separate.location = (-2940, -913)
    tree.links.new(tex.outputs['Object'], separate.inputs[0])
    x, y, z = [separate.outputs[k] for k in 'XYZ']
    theta = op('ARCTAN2', x, y, 0, 0)
    column = op('MULTIPLY', theta, columns, 1, 0)
    wav = op('COSINE', column, 0, 2, 0)
    vt = op('MULTIPLY', wav, 1.293, 3, 0)
    row = op('MULTIPLY', z, 142, 3, -1)
    bend = op('ADD', vt, row, 4, 0)
    stitches = op('COSINE', bend, 0, 5, 0)
    weight = op('MULTIPLY', wav, .85, 5, 1)
    thread = op('ADD', stitches, weight, 6, 0)
    bump = tree.nodes.new('ShaderNodeBump')
    bump.location = (-1033, -667)
    bump.inputs['Strength'].default_value = .237
    bump.inputs['Distance'].default_value = .018
    tree.links.new(thread, bump.inputs['Height'])
    tree.links.new(shader.inputs['Normal'].links[0].from_socket, bump.inputs['Normal'])
    tree.links.new(bump.outputs[0], shader.inputs['Normal'])
    # Curve the light across the sweater and leave room for the ribbed hem.
    side=op('MULTIPLY_ADD',x,.564,6,-2)
    side.node.inputs[2].default_value=.96
    relief=op('MULTIPLY_ADD',thread,.04,7,-2)
    relief.node.inputs[2].default_value=.983
    density=op('MULTIPLY',relief,side,8,-2)
    col=tree.nodes.new("ShaderNodeVectorMath")
    col.operation='SCALE'
    col.location=(-685,-1130)
    tree.links.new(shader.inputs['Base Color'].links[0].from_socket,col.inputs[0])
    tree.links.new(density,col.inputs['Scale'])
    tree.links.new(col.outputs[0],shader.inputs['Base Color'])
    tree.links.new(col.outputs[0],shader.inputs['Emission Color'])
    return m


def eyebrows():
    m=fleece("Mint · fleece", "81e7dd",density=93,glow=.23,spread=.32)
    nodes=m.node_tree.nodes
    attr=next(n for n in nodes if n.type=='VERTEX_COLOR')
    shader=nodes.get('Principled BSDF')
    m.node_tree.links.new(attr.outputs['Alpha'],shader.inputs['Alpha'])
    return m


def threadwork(name,color,glow,slant):
    # Twisted embroidery threads, in camera-independent local coordinates.
    m=fleece(name,color,vertex=False,glow=glow,density=104,spread=.114)
    t=m.node_tree
    n=t.nodes
    shader=n.get('Principled BSDF')
    vec=n.get('Texture Coordinate').outputs['Object']
    def node(typ,x,y):
        a=n.new(typ);a.location=(x,y);return a
    slope=node('ShaderNodeVectorMath',-1410,-820)
    slope.operation='DOT_PRODUCT'
    slope.inputs[1].default_value=(-128*slant,34,331)
    t.links.new(vec,slope.inputs[0])
    stripes=node('ShaderNodeMath',-1200,-820)
    stripes.operation='SINE'
    t.links.new(slope.outputs['Value'],stripes.inputs[0])
    thread=node('ShaderNodeMath',-970,-820)
    thread.operation='MULTIPLY_ADD'
    thread.inputs[1].default_value=.195
    thread.inputs[2].default_value=.86
    t.links.new(stripes.outputs[0],thread.inputs[0])
    col=node('ShaderNodeVectorMath',-594,-465)
    col.operation='SCALE'
    t.links.new(shader.inputs['Base Color'].links[0].from_socket,col.inputs[0])
    t.links.new(thread.outputs[0],col.inputs['Scale'])
    t.links.new(col.outputs[0],shader.inputs['Base Color'])
    t.links.new(col.outputs[0],shader.inputs['Emission Color'])
    bump=node('ShaderNodeBump',-302,-709)
    bump.inputs['Strength'].default_value=.339
    bump.inputs['Distance'].default_value=.006
    t.links.new(thread.outputs[0],bump.inputs['Height'])
    t.links.new(shader.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
    t.links.new(bump.outputs[0],shader.inputs['Normal'])
    return m
