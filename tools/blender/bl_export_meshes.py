"""Import any Blender-readable model and dump its meshes in world space (source frame = Blender's frame after import).
blender -b --factory-startup -P tools/blender/bl_export_meshes.py -- <model> <out_dir>
out: meshes.npz ({i}_P, {i}_N, {i}_UV, {i}_T per mesh x material), meshes.json (names, materials, object hierarchy paths,
nodes = every object's world matrix, materials = base colour + base image path). Read-only on the model.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np


def imp(path):
    s = path.suffix.lower()
    if s in ('.glb', '.gltf'):
        bpy.ops.import_scene.gltf(filepath=str(path))
    elif s == '.fbx':
        bpy.ops.import_scene.fbx(filepath=str(path))
    elif s == '.obj':
        bpy.ops.wm.obj_import(filepath=str(path))
    elif s == '.dae':
        bpy.ops.wm.collada_import(filepath=str(path))
    elif s == '.ply':
        bpy.ops.wm.ply_import(filepath=str(path))
    elif s == '.stl':
        bpy.ops.wm.stl_import(filepath=str(path))
    elif s == '.blend':
        with bpy.data.libraries.load(str(path)) as (src, dst):
            dst.objects = src.objects
        for o in dst.objects:
            if o is not None:
                bpy.context.scene.collection.objects.link(o)
    else:
        raise SystemExit('unsupported ' + s)


def srgb8(c):
    """Blender colours are linear; the atlas and colour() report sRGB 0..255."""
    return [round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055), 1) for v in c[:3]]


def mat_info(m):
    out = {'colour': None, 'image': None}
    if m is None:
        return out
    out['colour'] = srgb8(m.diffuse_color)
    if m.use_nodes:
        bs = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bs:
            inp = bs.inputs['Base Color']
            out['colour'] = srgb8(inp.default_value)
            for l in inp.links:
                n = l.from_node
                if n.type == 'TEX_IMAGE' and n.image:
                    out['image'] = bpy.path.abspath(n.image.filepath_raw) if n.image.filepath_raw else None
                    if n.image.packed_file or not out['image']:
                        f = OUT / ('tex_%s.png' % len(list(OUT.glob('tex_*.png'))))
                        n.image.save_render(str(f))
                        out['image'] = str(f)
    return out


def path_of(o):
    p = []
    while o:
        p.append(o.name)
        o = o.parent
    return '/' + '/'.join(reversed(p))


def main():
    global OUT
    a = sys.argv[sys.argv.index('--') + 1:]
    src, OUT = Path(a[0]), Path(a[1])
    OUT.mkdir(parents=True, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    imp(src)
    dg = bpy.context.evaluated_depsgraph_get()
    arrays, meshes, mats = {}, [], {}
    for o in bpy.context.scene.objects:
        if o.type != 'MESH':
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        nv = len(me.vertices)
        if not nv or not len(me.loop_triangles):
            ev.to_mesh_clear()
            continue
        M = np.array(o.matrix_world)
        P = np.empty(nv * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        tri = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('loops', tri); tri = tri.reshape(-1, 3)
        lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', lv)
        ln = np.empty(len(me.loops) * 3)
        if hasattr(me, 'corner_normals'):                 # Blender 4.1+
            me.corner_normals.foreach_get('vector', ln)
        else:
            me.calc_normals_split()
            me.loops.foreach_get('normal', ln)
        ln = ln.reshape(-1, 3) @ np.linalg.inv(M[:3, :3]).T
        ln /= np.maximum(np.linalg.norm(ln, axis=1, keepdims=True), 1e-12)
        uv = np.zeros((len(me.loops), 2))
        if me.uv_layers.active:
            u = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', u); uv = u.reshape(-1, 2); uv[:, 1] = 1 - uv[:, 1]
        mi = np.empty(len(me.loop_triangles), np.int64); me.loop_triangles.foreach_get('material_index', mi)
        for k in np.unique(mi):
            sel = tri[mi == k]
            loops = np.unique(sel)                            # per-loop vertices keep UV seams and split normals
            remap = {l: i for i, l in enumerate(loops)}
            T = np.vectorize(remap.get)(sel)
            slot = o.material_slots[k].material if k < len(o.material_slots) else None
            name = slot.name if slot else 'none'
            mats.setdefault(name, mat_info(slot))
            i = len(meshes)
            arrays[f'{i}_P'], arrays[f'{i}_N'], arrays[f'{i}_UV'], arrays[f'{i}_T'] = P[lv[loops]], ln[loops], uv[loops], T
            meshes.append({'name': o.name, 'path': path_of(o), 'material': name})
        ev.to_mesh_clear()
    nodes = {o.name: [list(r) for r in o.matrix_world] for o in bpy.context.scene.objects}
    np.savez_compressed(OUT / 'meshes.npz', **arrays)
    (OUT / 'meshes.json').write_text(json.dumps({'source': str(src), 'meshes': meshes, 'nodes': nodes, 'materials': mats}, indent=1), encoding='utf-8')
    print('exported', len(meshes))


main()
