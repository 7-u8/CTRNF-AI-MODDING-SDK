"""Export every mesh in its REST pose (armature modifiers off, transforms applied) for the numpy side of the
pipeline: positions, normals, UVs, triangles, per-vertex top-4 weights by bone name, object/material index per
triangle, armature bone heads. Writes <out>.npz + <out>.json (PIL is not available inside Blender's Python).
  blender -b --factory-startup -P tools/blender/bl_export_rest.py -- <model> <out_prefix> [--decimate <ratio>]
--decimate 0.3 keeps ~30% of the triangles (collapse; vertex groups are kept): one export per CTR LOD tier.
The json also has material_colors {material: [r,g,b] 0-255}: mean of the base-colour image, or the base colour value."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bl_common as C  # noqa: E402


def main():
    a = C.args()
    C.load(a[0])
    out = Path(a[1])
    ratio = float(a[a.index('--decimate') + 1]) if '--decimate' in a else None
    if ratio:
        for o in bpy.data.objects:
            if o.type == 'MESH':
                d = o.modifiers.new('sdk_decimate', 'DECIMATE')
                d.ratio = ratio
    P, N, UV, T, OBJ, MAT, W = [], [], [], [], [], [], []
    names, mats, base = [], [], 0
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        for m in o.modifiers:
            if m.type == 'ARMATURE':
                m.show_viewport = False
        dg = bpy.context.evaluated_depsgraph_get()
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        me.calc_loop_triangles()
        M = o.matrix_world
        R = M.to_3x3().inverted().transposed()
        groups = {g.index: g.name for g in o.vertex_groups}
        uvl = me.uv_layers.active.data if me.uv_layers.active else None
        names.append(o.name)
        for t in me.loop_triangles:
            T.append([base, base + 1, base + 2])
            OBJ.append(len(names) - 1)
            mn = o.material_slots[t.material_index].material.name if o.material_slots and o.material_slots[t.material_index].material else ''
            if mn not in mats:
                mats.append(mn)
            MAT.append(mats.index(mn))
            for li, vi in zip(t.loops, t.vertices):
                v = me.vertices[vi]
                P.append(list(M @ v.co))
                n = R @ me.loops[li].normal
                N.append(list(n.normalized()))
                UV.append(list(uvl[li].uv) if uvl else [0, 0])
                gs = sorted(((groups.get(g.group, '?'), g.weight) for g in me.vertices[vi].groups if g.weight > 1e-4), key=lambda x: -x[1])[:4]
                s = sum(w for _, w in gs) or 1
                W.append({k: w / s for k, w in gs})
            base += 3
        e.to_mesh_clear()
    bones = {}
    for o in bpy.data.objects:
        if o.type == 'ARMATURE':
            for b in o.data.bones:
                bones[b.name] = dict(head=list(o.matrix_world @ b.head_local), tail=list(o.matrix_world @ b.tail_local), parent=b.parent.name if b.parent else None)
    colors = {}
    for mat in bpy.data.materials:
        if mat.name not in mats:
            continue
        c, srgb = None, False             # image.pixels of 8-bit images are the stored sRGB values; default_value is linear
        if mat.use_nodes:
            for nd in mat.node_tree.nodes:
                if nd.type == 'BSDF_PRINCIPLED':
                    inp = nd.inputs.get('Base Color')
                    if inp.is_linked and inp.links[0].from_node.type == 'TEX_IMAGE' and inp.links[0].from_node.image:
                        im = inp.links[0].from_node.image
                        px = np.array(im.pixels[:], np.float32).reshape(-1, 4)
                        c = px[:, :3].mean(0) if len(px) else None
                        srgb = im.colorspace_settings.name.lower().startswith('srgb') and not im.is_float
                    else:
                        c = np.array(inp.default_value[:3])
                    break
        if c is None:
            c = np.array(mat.diffuse_color[:3])
        colors[mat.name] = [int(round((float(x) if srgb else float(x) ** (1 / 2.2)) * 255)) for x in np.clip(c, 0, 1)]
    np.savez_compressed(str(out) + '.npz', P=np.array(P, np.float32), N=np.array(N, np.float32), UV=np.array(UV, np.float32),
                        T=np.array(T, np.int32), OBJ=np.array(OBJ, np.int16), MAT=np.array(MAT, np.int16))
    Path(str(out) + '.json').write_text(json.dumps(dict(objects=names, materials=mats, material_colors=colors, bones=bones, weights=W,
                                                        note='flat triangle soup (3 vertices per triangle); weld before decimating; v of UV is Blender (bottom-up)')))
    C.dump(dict(npz=str(out) + '.npz', json=str(out) + '.json', decimate=ratio, triangles=len(T), objects=len(names), bones=len(bones),
                unweighted=sum(1 for w in W if not w)))


main()
