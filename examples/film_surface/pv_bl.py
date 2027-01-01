import os
import bpy, sys, numpy as np
from mathutils import Matrix, Vector
O = os.environ['FILM_OUT']; a, step = map(int, sys.argv[-2:]); M = np.load(O + 'pv.npy'); F = np.memmap(O + 'frames.gray', np.uint8, 'r').reshape(-1, 92, 126); K = np.load(O + '../../khepra/out/kart.npz')
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; S = bpy.context.scene
def mesh(n, P, T, mat): me = bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in P], [], [tuple(map(int, t)) for t in T]); o = bpy.data.objects.new(n, me); S.collection.objects.link(o); me.materials.append(mat); return o
def flat(c, r=.45): m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
C = [(.55, .04, .05), (.25, .25, .28), (.6, .05, .05), (.02, .02, .02), (.5, .42, .1), (.08, .08, .1), (.3, .3, .32)]
for i in range(7): o = mesh(f'k{i}', K[f'{i}_P'], K[f'{i}_T'], flat(C[i])); [setattr(p, 'use_smooth', True) for p in o.data.polygons]
mesh('floor', [(-900, -900, -27), (900, -900, -27), (900, 900, -27), (-900, 900, -27)], [(0, 1, 2, 3)], flat((.16, .2, .14), .9))
im = bpy.data.images.new('film', 126, 92); im.colorspace_settings.name = 'Non-Color'; m = bpy.data.materials.new('film'); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); t = n.new('ShaderNodeTexImage'); t.image = im; g = n.new('ShaderNodeGamma'); g.inputs[1].default_value = 2.2; e = n.new('ShaderNodeEmission'); u = n.new('ShaderNodeOutputMaterial'); L = m.node_tree.links; L.new(t.outputs[0], g.inputs[0]); L.new(g.outputs[0], e.inputs[0]); L.new(e.outputs[0], u.inputs[0])
P = [(-46, -34.5, 1), (46, -34.5, 1), (46, 34.5, 1), (-46, 34.5, 1), (46, -34.5, -1), (-46, -34.5, -1), (-46, 34.5, -1), (46, 34.5, -1)]; s = mesh('screen', P, [(0, 1, 2, 3), (4, 5, 6, 7)], m); uv = s.data.uv_layers.new(); [setattr(uv.data[i], 'uv', ((0, 0), (1, 0), (1, 1), (0, 1))[i % 4]) for i in range(8)]
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 40; cam.data.clip_end = 5000
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sun.data.energy = 3; sun.rotation_euler = (.7, .3, .5); S.collection.objects.link(sun); S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.35, .5, .75, 1)
ids = [e.identifier for e in type(S.render).bl_rna.properties['engine'].enum_items]; S.render.engine = next(e for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT') if e in ids); S.eevee.taa_render_samples = 8; S.view_settings.view_transform = 'Standard'; S.render.resolution_x, S.render.resolution_y = 720, 480
for j in range(a, len(M) // 2, step):
    i = j * 2; f = F[420 + i][::-1].astype(np.float32) / 255; px = np.ones((92, 126, 4), np.float32); px[..., :3] = f[..., None]; im.pixels.foreach_set(px.ravel()); im.update(); s.matrix_world = Matrix(M[i].tolist()); w = np.radians(180 + 28 * np.sin(i / 95)); d = Vector((np.cos(w), np.sin(w), .32)) * 270; at = Vector((0, 0, 42)); cam.location = at + d; cam.rotation_euler = (at - cam.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = O + f'pv/{j:04d}.png'; bpy.ops.render.render(write_still=True)
print('DONE')
