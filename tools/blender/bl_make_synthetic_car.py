"""Generate a clean synthetic test car (our own geometry, no third-party content) as .glb for pipeline validation.
blender -b --factory-startup -P tools/blender/bl_make_synthetic_car.py -- <out.glb>
Frame: x forward, y left, z up, metres. Wheelbase 2.0 m, track 1.3 m, wheel radius 0.33 m.
Named like a real car export: WHEEL_LF/RF/LR/RR empties (tire + rim children), STEER_HR empty (steering wheel child),
materials carpaint, glass, chrome, headlight, taillight, grille, trim, seat, steering, tire, rim.
"""
import math
import sys

import bpy

COLOURS = {'carpaint': (0.75, 0.05, 0.05, 1), 'glass': (0.05, 0.07, 0.09, 1), 'chrome': (0.8, 0.8, 0.82, 1),
           'headlight': (0.9, 0.92, 0.95, 1), 'taillight': (0.6, 0.02, 0.02, 1), 'grille': (0.03, 0.03, 0.03, 1),
           'trim': (0.05, 0.05, 0.05, 1), 'seat': (0.2, 0.18, 0.16, 1), 'steering': (0.04, 0.04, 0.04, 1),
           'tire': (0.02, 0.02, 0.02, 1), 'rim': (0.6, 0.6, 0.62, 1)}


def mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = COLOURS[name]
    m.diffuse_color = COLOURS[name]
    return m


def box(name, loc, half, material, bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = half
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new('bevel', 'BEVEL')
        mod.width, mod.segments = bevel, 3
    o.data.materials.append(mat(material))
    o.parent = parent
    return o


def empty(name, loc):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    return o


def main():
    out = sys.argv[sys.argv.index('--') + 1]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    box('Body', (0, 0, 0.55), (1.6, 0.75, 0.28), 'carpaint', 0.12)
    box('Cabin_glass', (-0.2, 0, 0.98), (0.78, 0.66, 0.16), 'glass', 0.06)
    box('Roof', (-0.25, 0, 1.15), (0.66, 0.6, 0.03), 'carpaint', 0.02)
    for x, tag in ((1.62, 'F'), (-1.62, 'R')):
        box('Bumper_' + tag, (x, 0, 0.36), (0.05, 0.72, 0.06), 'chrome', 0.02)
        for y, s in ((0.5, 'L'), (-0.5, 'R')):
            box('Light_%s%s' % (tag, s), (x - math.copysign(0.02, x), y, 0.64), (0.03, 0.16, 0.06), 'headlight' if tag == 'F' else 'taillight')
    box('Grille', (1.61, 0, 0.5), (0.02, 0.3, 0.08), 'grille')
    box('Skirt_L', (0, 0.76, 0.32), (1.2, 0.02, 0.04), 'trim')
    box('Skirt_R', (0, -0.76, 0.32), (1.2, 0.02, 0.04), 'trim')
    for y in (0.3, -0.3):
        box('Seat_%s' % ('L' if y > 0 else 'R'), (-0.25, y, 0.75), (0.22, 0.2, 0.08), 'seat')
    st = empty('STEER_HR', (0.35, 0.3, 0.95))
    bpy.ops.mesh.primitive_torus_add(location=(0.35, 0.3, 0.95), rotation=(0, math.radians(70), 0), major_radius=0.17, minor_radius=0.02)
    w = bpy.context.object
    w.name = 'SteeringWheel'
    w.data.materials.append(mat('steering'))
    w.parent = st
    w.matrix_parent_inverse = st.matrix_world.inverted()
    for k, (x, y) in {'LF': (1.0, 0.65), 'RF': (1.0, -0.65), 'LR': (-1.0, 0.65), 'RR': (-1.0, -0.65)}.items():
        e = empty('WHEEL_' + k, (x, y, 0.33))
        for part, r, d in (('Tire', 0.33, 0.22), ('Rim', 0.22, 0.23)):
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=d, location=(x, y, 0.33), rotation=(math.radians(90), 0, 0))
            o = bpy.context.object
            o.name = '%s_%s' % (part, k)
            o.data.materials.append(mat(part.lower()))
            o.parent = e
            o.matrix_parent_inverse = e.matrix_world.inverted()
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_apply=True, export_yup=True)
    print('wrote', out)


main()
