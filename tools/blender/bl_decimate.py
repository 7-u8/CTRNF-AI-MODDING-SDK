"""Batch collapse-decimation of triangle meshes (Blender's Decimate modifier: robust on open, non-manifold, many-part meshes).
blender -b --factory-startup -P tools/blender/bl_decimate.py -- <jobs.npz> <out.npz>
jobs.npz: P_<i> (n,3), T_<i> (m,3), target_<i> () vertex budget. out.npz: P_<i>, T_<i>.
"""
import sys

import bpy
import numpy as np


def run(P, T, target):
    me = bpy.data.meshes.new('m')
    me.from_pydata(P.tolist(), [], T.tolist())
    ob = bpy.data.objects.new('o', me)
    bpy.context.scene.collection.objects.link(ob)
    best = None
    ratio = min(1.0, target / max(len(P), 1))
    for _ in range(7):
        mod = ob.modifiers.new('d', 'DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = max(ratio, 1e-5)
        mod.use_collapse_triangulate = True
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg)
        m2 = ev.to_mesh()
        nv = len(m2.vertices)
        V = np.empty(nv * 3)
        m2.vertices.foreach_get('co', V)
        m2.calc_loop_triangles()
        F = np.empty(len(m2.loop_triangles) * 3, np.int64)
        m2.loop_triangles.foreach_get('vertices', F)
        ev.to_mesh_clear()
        ob.modifiers.remove(mod)
        res = (V.reshape(-1, 3), F.reshape(-1, 3))
        if best is None or abs(nv - target) < abs(len(best[0]) - target):
            best = res
        if target * .9 <= nv <= target * 1.08:
            break
        ratio *= target / max(nv, 1)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return best


def main():
    a = sys.argv[sys.argv.index('--') + 1:]
    z = np.load(a[0])
    out = {}
    ids = sorted({k.split('_', 1)[1] for k in z.files if k.startswith('P_')})
    for i in ids:
        P, T, tv = z['P_' + i], z['T_' + i], int(z['target_' + i])
        V, F = run(P, T, tv) if len(P) > tv else (P, T)
        out['P_' + i], out['T_' + i] = V, F
    np.savez_compressed(a[1], **out)
    print('decimated', len(ids))


main()
