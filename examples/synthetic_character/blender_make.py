"""Blender (background): design.npz -> a skinned GLB with an armature, vertex groups, two materials and UVs.

  blender -b --factory-startup -P blender_make.py -- <design.npz> <out.glb>
Blender's axes are used as the game's (x forward, y left, z up); the glTF export turns them to Y-up and `ctrchar geom convert` turns them back.
"""
import json
import sys

import bpy
import numpy as np

src, out = sys.argv[sys.argv.index('--') + 1:]
d = np.load(src, allow_pickle=False)
meta = json.loads(str(d['meta']))
P, T, M, UV, N = d['P'], d['T'], d['M'], d['UV'], d['N']
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

arm = bpy.data.objects.new('Armature', bpy.data.armatures.new('Armature'))
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
made = []
for name, pos, parent in zip(meta['bones'], meta['joints'], meta['parents']):
    b = arm.data.edit_bones.new(name)
    b.head = pos
    b.tail = (pos[0], pos[1], pos[2] + 1.0)
    if parent >= 0:
        b.parent = made[parent]
    made.append(b)
bpy.ops.object.mode_set(mode='OBJECT')

mesh = bpy.data.meshes.new('Marlo')
mesh.from_pydata([tuple(v) for v in P], [], [tuple(int(i) for i in t) for t in T])
for name in meta['materials']:
    mesh.materials.append(bpy.data.materials.new(name))
uvs = mesh.uv_layers.new(name='UVMap')
for poly, mat, tri in zip(mesh.polygons, M, T):
    poly.material_index = int(mat)
    poly.use_smooth = True
    for li, vi in zip(poly.loop_indices, tri):
        uvs.data[li].uv = (float(UV[vi][0]), 1.0 - float(UV[vi][1]))      # the GLB stores v top-down, as the game does
mesh.normals_split_custom_set_from_vertices([tuple(float(c) for c in n) for n in N])
obj = bpy.data.objects.new('Marlo', mesh)
bpy.context.scene.collection.objects.link(obj)
groups = {}
for vi, w in enumerate(meta['weights']):
    for bone, x in w.items():
        groups.setdefault(bone, obj.vertex_groups.new(name=bone)).add([vi], float(x), 'REPLACE')
obj.parent = arm
obj.modifiers.new('Armature', 'ARMATURE').object = arm
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_animations=False, export_skins=True, export_normals=True)
print('@@MADE@@', len(mesh.vertices), len(mesh.polygons), len(groups))
