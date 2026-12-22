"""Render baked mesh sequences (vehicle lab). Background only:
blender -b --factory-startup -P tools/blender/bl_lab_render.py -- <manifest.json>

manifest: {"out": dir, "res": [w, h], "samples": 32, "scale": 0.01 (game units -> m), "frames": F,
  "objects": [{"name", "npz", "P": key of (n,3) or (F,n,3), "T", "UV", "M": per-triangle material index key (optional),
               "materials": [{"colour": [r,g,b] sRGB 0..255 | "tex": png, "alpha": 0..1 | "alpha_tex": true,
                              "rough": 0..1, "metal": 0..1, "gm_tex": png (G gloss, B metal), "emit_tex": png, "emit": [r,g,b], "emit_strength"}],
               "frames_visible": [first, last] (optional)}],
  "cameras": [{"loc": [x,y,z], "target": [x,y,z], "lens": 50}] (one per frame, or one for all),
  "ground": true, "ground_z": 0, "world": [r,g,b]}
Writes <out>/f_%04d.png. Coordinates in game units (x forward, y left, z up).
"""
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Vector


def srgb(c):
    c = np.asarray(c, float) / 255
    return list(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)) + [1.0]


def image(path, non_color=False):
    im = bpy.data.images.load(path, check_existing=True)
    if non_color:
        im.colorspace_settings.name = 'Non-Color'
    return im


def material(spec, name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes['Principled BSDF']
    uv = None
    if spec.get('tex') or spec.get('gm_tex') or spec.get('emit_tex'):
        uv = nt.nodes.new('ShaderNodeUVMap')
        uv.uv_map = 'UVMap'
    if spec.get('tex'):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = image(spec['tex'])
        t.interpolation = spec.get('interp', 'Linear')
        nt.links.new(uv.outputs['UV'], t.inputs['Vector'])
        if spec.get('tint'):
            mix = nt.nodes.new('ShaderNodeMix')
            mix.data_type = 'RGBA'
            mix.blend_type = 'MULTIPLY'
            mix.inputs['Factor'].default_value = 1.0
            nt.links.new(t.outputs['Color'], mix.inputs[6])
            mix.inputs[7].default_value = srgb(spec['tint'])
            nt.links.new(mix.outputs[2], bs.inputs['Base Color'])
        else:
            nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
        if spec.get('alpha_tex'):
            nt.links.new(t.outputs['Alpha'], bs.inputs['Alpha'])
    else:
        bs.inputs['Base Color'].default_value = srgb(spec.get('colour', [180, 180, 180]))
    if 'alpha' in spec:
        bs.inputs['Alpha'].default_value = spec['alpha']
    if spec.get('gm_tex'):
        g = nt.nodes.new('ShaderNodeTexImage')
        g.image = image(spec['gm_tex'], True)
        nt.links.new(uv.outputs['UV'], g.inputs['Vector'])
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(g.outputs['Color'], sep.inputs['Color'])
        inv = nt.nodes.new('ShaderNodeMath')
        inv.operation = 'SUBTRACT'
        inv.inputs[0].default_value = 1.0
        nt.links.new(sep.outputs['Green'], inv.inputs[1])
        nt.links.new(inv.outputs[0], bs.inputs['Roughness'])
        nt.links.new(sep.outputs['Blue'], bs.inputs['Metallic'])
    else:
        bs.inputs['Roughness'].default_value = spec.get('rough', .5)
        bs.inputs['Metallic'].default_value = spec.get('metal', 0.0)
    if spec.get('emit_tex'):
        e = nt.nodes.new('ShaderNodeTexImage')
        e.image = image(spec['emit_tex'])
        nt.links.new(uv.outputs['UV'], e.inputs['Vector'])
        nt.links.new(e.outputs['Color'], bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value = spec.get('emit_strength', 3.0)
    elif spec.get('emit'):
        bs.inputs['Emission Color'].default_value = srgb(spec['emit'])
        bs.inputs['Emission Strength'].default_value = spec.get('emit_strength', 3.0)
    if spec.get('alpha', 1) < 1 or spec.get('alpha_tex'):
        try:
            m.surface_render_method = 'BLENDED'
        except AttributeError:
            m.blend_method = 'BLEND'
    return m


def mesh_object(o, z, scale):
    P = z[o.get('P', 'P')]
    P0 = P[0] if P.ndim == 3 else P
    T = z[o.get('T', 'T')]
    me = bpy.data.meshes.new(o['name'])
    me.from_pydata((P0 * scale).tolist(), [], T.tolist())
    if o.get('UV', 'UV') in z.files:
        UV = z[o.get('UV', 'UV')]
        uvl = me.uv_layers.new(name='UVMap')
        loops = T.reshape(-1)
        uv = UV[loops].copy()
        uv[:, 1] = 1 - uv[:, 1]              # game UV origin top-left
        uvl.data.foreach_set('uv', uv.reshape(-1))
    mats = [material(s, '%s_%d' % (o['name'], i)) for i, s in enumerate(o['materials'])]
    for m in mats:
        me.materials.append(m)
    if o.get('M') and o['M'] in z.files:
        me.polygons.foreach_set('material_index', z[o['M']].astype(np.int32))
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update()
    ob = bpy.data.objects.new(o['name'], me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, P


def look_at(cam, loc, target):
    cam.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def main():
    man = json.load(open(sys.argv[sys.argv.index('--') + 1:][0], encoding='utf-8'))
    sc = bpy.context.scene
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    s = man.get('scale', .01)
    try:
        sc.render.engine = man.get('engine', 'BLENDER_EEVEE')
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    if sc.render.engine.startswith('BLENDER_EEVEE'):
        sc.eevee.taa_render_samples = man.get('samples', 32)
        for k in ('use_raytracing', 'use_shadows'):
            if hasattr(sc.eevee, k):
                setattr(sc.eevee, k, True)
    else:
        sc.cycles.samples = man.get('samples', 32)
    sc.render.resolution_x, sc.render.resolution_y = man.get('res', [960, 540])
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    sky = w.node_tree.nodes.new('ShaderNodeTexGradient')        # simple sky/ground gradient: chrome and glass need something to reflect
    co = w.node_tree.nodes.new('ShaderNodeTexCoord')
    mp = w.node_tree.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, math.pi / 2, 0)
    ramp = w.node_tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = srgb(man.get('world_low', [70, 66, 60]))
    ramp.color_ramp.elements[1].color = srgb(man.get('world', [175, 195, 220]))
    w.node_tree.links.new(co.outputs['Generated'], mp.inputs['Vector'])
    w.node_tree.links.new(mp.outputs['Vector'], sky.inputs['Vector'])
    w.node_tree.links.new(sky.outputs['Fac'], ramp.inputs['Fac'])
    w.node_tree.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = man.get('world_strength', 1.0)
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy = man.get('sun', 3.5)
    sun.angle = .15
    so = bpy.data.objects.new('sun', sun)
    so.rotation_euler = (math.radians(50), math.radians(10), math.radians(35))
    sc.collection.objects.link(so)
    if man.get('ground', True):
        bpy.ops.mesh.primitive_plane_add(size=man.get('ground_size', 40))
        g = bpy.context.active_object
        g.location.z = man.get('ground_z', 0) * s
        g.data.materials.append(material({'colour': man.get('ground_colour', [92, 94, 98]), 'rough': .85}, 'ground'))
    objs = []
    for o in man['objects']:
        z = np.load(o['npz'])
        ob, P = mesh_object(o, z, s)
        objs.append((ob, P, o))
    cam_d = bpy.data.cameras.new('cam')
    cam = bpy.data.objects.new('cam', cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cams = man['cameras']
    F = man.get('frames', 1)
    for f in range(F):
        for ob, P, o in objs:
            vis = o.get('frames_visible')
            ob.hide_render = bool(vis) and not (vis[0] <= f <= vis[1])
            if P.ndim == 3 and not ob.hide_render:
                ob.data.vertices.foreach_set('co', (P[min(f, len(P) - 1)] * s).reshape(-1))
                ob.data.update()
        c = cams[min(f, len(cams) - 1)]
        cam_d.lens = c.get('lens', 50)
        cam_d.clip_start, cam_d.clip_end = .05, 500
        look_at(cam, [v * s for v in c['loc']], [v * s for v in c['target']])
        sc.render.filepath = '%s/f_%04d.png' % (man['out'], f)
        bpy.ops.render.render(write_still=True)
    print('rendered', F)


main()
