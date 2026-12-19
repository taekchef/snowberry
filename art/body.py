"""Continuous quad surface for the belly and both feet, with soft foot hooks."""
import bpy
from math import pi, sin, cos, tau
from forms import lathe, mix, ring, pivot, rgb, surface
from face import smooth

FOOT = (.386, -.036, .156)
SHOULDER = (.706, -.048, 1.277)


def body_mesh(body, m):
    verts, faces, colors, known = [], [], [], {}
    def add(x, y, z):
        key = tuple(round(v, 6) for v in (x, y, z))
        if key not in known:
            known[key] = len(verts)
            verts.append((x, y, z))
            colors.append(mix(rgb('fff7f4'), rgb('d5eeed'), smooth((.168-z-.019*((abs(x)-.38)/.164)**2)*22)))
        return known[key]

    def join(first, second, side):
        for j in range(len(first)):
            k = (j+1) % len(first)
            q = (first[j], first[k], second[k], second[j])
            faces.append(q if side>0 else q[::-1])

    # The top of each leg splits into a half-belly ring and a bridge.
    # Both legs share the same vertices on that bridge and on the centre seam.
    half, arch = 24, 12
    count = half+arch
    tops = []
    for s in (-1, 1):
        last = None
        for h, r, d in [(.008, .002, .002), (.012, .089, .111), (.027, .108, .142),
                        (.057, .122, .155), (.107, .143, .177), (.128, .151, .19),
                        (.15, .161, .205), (.165, .167, .213), (.213, .185, .247)]:
            row = []
            for i in range(count):
                a = tau*(i-arch/2)/count
                row.append(add(s*(FOOT[0]-.014*smooth((.215-h)/.199)+r*sin(a)), FOOT[1]-d*cos(a), h))
            if last:
                join(last, row, s)
            last = row

        def upper(i):
            if i <= half:
                a = pi*i/half
                return .731*sin(a), -.496*cos(a), .465-.043*cos(a)**2
            t = pi*(i-half)/arch
            return 0., .496*cos(t), .422-.081*sin(t)**2-.016*(sin(t)**7)
        foot = [verts[j] for j in last]
        for f in (.29, .56, .81, 1.):
            row = []
            for i in range(count):
                x0, y0, z0 = foot[i]
                x, y, z = upper(i)
                change = f*(.72+.28*f)
                change *= 1.-.519*(1.-f)*max(0, 1-x/.347)**2
                row.append(add(s*(abs(x0)*(1-change)+x*change), y0*(1-f)+y*f,
                               z0*(1-f)+z*f+.03*sin(f*pi)*max(0, 1-x/.347)))
            join(last, row, s)
            last = row
        tops.append(row[:half+1])
    last = tops[1]+tops[0][-2:0:-1]
    for r, depth, height in [
            (.78, .577, .54), (.834, .649, .653), (.854, .687, .78),
            (.851, .69, .937), (.819, .669, 1.121), (.74, .633, 1.293),
            (.619, .546, 1.424), (.42, .312, 1.537), (.001, .001, 1.551)]:
        row = [add(r*sin(pi*i/half), -depth*cos(pi*i/half), height)
               for i in range(2*half)]
        join(last, row, 1)
        last = row
    mesh = surface('Belly and feet · seamless', verts, faces, m['mitten'], body, colors=colors)
    feet = []
    for s in (-1, 1):
        label = 'R' if s>0 else 'L'
        ctrl = pivot('CTRL · foot '+label, body, (FOOT[0]*s, FOOT[1], FOOT[2]))
        bpy.context.view_layer.update()
        group = mesh.vertex_groups.new(name='Foot '+label)
        for j, (x, y, z) in enumerate(verts):
            w = smooth((.562-z)/.413)*smooth((x*s+.04)/.22)
            if w>0:
                group.add([j], w, 'REPLACE')
        hook = mesh.modifiers.new('Ankle '+label, 'HOOK')
        hook.vertex_group = group.name
        hook.object = ctrl
        hook.matrix_inverse = ctrl.matrix_world.inverted() @ mesh.matrix_world
        feet.append(ctrl)
    sub = mesh.modifiers.new('Soft fur', 'SUBSURF')
    sub.levels = sub.render_levels = 2
    lathe('Tail · tuft', [(.001, -.113), (.126, -.077), (.135, -.011),
          (.115, .065), (.078, .146), (.033, .182), (.001, .187)],
          m['cream'], body, (0, .632, .548), (-1.32, 0, 0), n=32,
          subdivision=2)
    return feet


def arm(body, m, side, sweater=False):
    node = pivot('CTRL · shoulder '+('R' if side > 0 else 'L'), body,
                 (SHOULDER[0]*side, SHOULDER[1], SHOULDER[2]))
    def dye(x, y, z):
        return mix(rgb('fff8f3'), rgb('d5eeed'), smooth((-z-.476)/.048))
    lathe('Arm · blue fingertips', [(.001, -.80), (.073, -.778), (.111, -.74),
          (.128, -.66), (.13, -.55), (.131, -.515), (.132, -.49), (.133, -.463),
          (.14, -.382), (.15, -.229), (.158, -.081), (.137, .052), (.001, .106)],
          m['mitten'], node, color=dye, n=32, subdivision=2)
    if sweater:
        lathe('Sweater · sleeve', [(.108, -.551), (.167, -.551), (.186, -.54),
              (.191, -.512), (.173, -.493), (.168, -.48), (.187, -.26),
              (.201, -.061), (.161, .067), (.083, .143), (.001, .15)],
              m['sleeve'], node, n=40, subdivision=2)
        ring('Sleeve · rib', (0, 0, -.523), .182, .008, m['rib'], node)
    return node
