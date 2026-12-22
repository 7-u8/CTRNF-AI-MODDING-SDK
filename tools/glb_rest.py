"""Skinned glTF/GLB -> rest.npz + rest.json (same format as tools/blender/bl_export_rest.py) without Blender.
Joint positions come from the inverse bind matrices, so rips whose armature rest pose is not the bind pose (Sketchfab FBX
conversions, game rips) get correct joints. Vertices are in bind space (glTF skinned meshes ignore their node transform).
Coordinates: glTF y-up/+Z forward -> Blender convention z-up, character facing -Y: (x, y, z) -> (x, -z, y). Units unchanged (metres).
Also writes every material's textures to <out>/tex/<material>_<slot>.png and materials.json (factors, alpha mode, texture files).
  py tools/glb_rest.py model.glb <out_dir> [--drop regex]   (--drop: material names to leave out, e.g. 'beard|eshadow')"""
import argparse
import io
import json
import re
import struct
from pathlib import Path

import numpy as np
from PIL import Image

DT = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32, 5122: np.int16, 5120: np.int8}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


class Glb:
    def __init__(self, path):
        f = Path(path).read_bytes()
        assert f[:4] == b'glTF', 'not a GLB'
        n = struct.unpack('<I', f[12:16])[0]
        self.j = json.loads(f[20:20 + n])
        self.bin = f[20 + n + 8:]

    def view(self, i):
        bv = self.j['bufferViews'][i]
        return self.bin[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]

    def acc(self, i):
        a = self.j['accessors'][i]; bv = self.j['bufferViews'][a['bufferView']]
        n, dt = NC[a['type']], np.dtype(DT[a['componentType']])
        st = bv.get('byteStride') or n * dt.itemsize
        raw = np.frombuffer(self.bin, np.uint8, count=st * (a['count'] - 1) + n * dt.itemsize, offset=bv.get('byteOffset', 0) + a.get('byteOffset', 0))
        out = np.lib.stride_tricks.as_strided(raw, (a['count'], n * dt.itemsize), (st, 1)).copy().view(dt).reshape(a['count'], n)
        if a.get('normalized'):
            out = out.astype(np.float32) / np.iinfo(dt).max
        return out

    def image(self, tex_index):
        src = self.j['textures'][tex_index]['source']
        im = self.j['images'][src]
        return Image.open(io.BytesIO(self.view(im['bufferView']))) if 'bufferView' in im else None


def conv(v):
    v = np.asarray(v, np.float64)
    return np.c_[v[:, 0], -v[:, 2], v[:, 1]]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('out'); ap.add_argument('--drop', default='')
    a = ap.parse_args()
    g = Glb(a.glb); J = g.j; out = Path(a.out); (out / 'tex').mkdir(parents=True, exist_ok=True)
    skin = J['skins'][0] if J.get('skins') else None          # None: static model (Sketchfab), meshes baked by their node transforms
    jn = [J['nodes'][k].get('name', 'joint%d' % k) for k in skin['joints']] if skin else []
    ibm = g.acc(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1) if skin else np.zeros((0, 4, 4))
    bind = np.linalg.inv(ibm) if skin else ibm
    parent = {}
    for i, nd in enumerate(J['nodes']):
        for c in nd.get('children', []):
            parent[c] = i
    world = {}

    def wm(i):
        if i not in world:
            nd = J['nodes'][i]
            if 'matrix' in nd:
                M = np.array(nd['matrix'], float).reshape(4, 4).T
            else:
                x, y, z, w = nd.get('rotation', [0, 0, 0, 1]); S = np.diag(nd.get('scale', [1, 1, 1]))
                R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                              [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
                M = np.eye(4); M[:3, :3] = R @ S; M[:3, 3] = nd.get('translation', [0, 0, 0])
            world[i] = (wm(parent[i]) if i in parent else np.eye(4)) @ M
        return world[i]
    jset = {k: i for i, k in enumerate(skin['joints'])} if skin else {}
    used = np.zeros(len(jn), bool)
    mats = [m.get('name', 'mat%d' % i) for i, m in enumerate(J.get('materials', []))]
    drop = re.compile(a.drop) if a.drop else None
    P, N, UV, W, OBJ, MAT, objects = [], [], [], [], [], [], []
    for ni, nd in enumerate(J['nodes']):
        if 'mesh' not in nd:
            continue
        for pr in J['meshes'][nd['mesh']]['primitives']:
            mi = pr.get('material', 0)
            if drop and drop.search(mats[mi]):
                continue
            at = pr['attributes']
            if 'JOINTS_0' not in at and skin:
                continue
            p = g.acc(at['POSITION']).astype(np.float64)
            nr = g.acc(at['NORMAL']).astype(np.float64) if 'NORMAL' in at else np.zeros_like(p)
            uv = g.acc(at['TEXCOORD_0']).astype(np.float64) if 'TEXCOORD_0' in at else np.zeros((len(p), 2))
            if skin:
                jj = g.acc(at['JOINTS_0']).astype(int); ww = g.acc(at['WEIGHTS_0']).astype(np.float64)
            else:
                M = wm(ni); p = p @ M[:3, :3].T + M[:3, 3]
                nr = nr @ np.linalg.inv(M[:3, :3]); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-12)
                jj = np.zeros((len(p), 4), int); ww = np.zeros((len(p), 4))
            idx = g.acc(pr['indices']).ravel().astype(np.int64) if 'indices' in pr else np.arange(len(p))
            oi = len(objects); objects.append(nd.get('name', 'mesh%d' % ni))
            tri = idx.reshape(-1, 3)
            c = tri.ravel()
            P.append(conv(p[c])); N.append(conv(nr[c])); UV.append(np.c_[uv[c, 0], 1 - uv[c, 1]])   # Blender v (bottom-up), as bl_export_rest
            for v in c:
                d = {}
                for k in range(4):
                    if ww[v, k] > 1e-4:
                        nm = jn[jj[v, k]]; d[nm] = d.get(nm, 0) + float(ww[v, k]); used[jj[v, k]] = True
                W.append(d)
            OBJ.append(np.full(len(tri), oi)); MAT.append(np.full(len(tri), mi))
    P, N, UV = np.vstack(P), np.vstack(N), np.vstack(UV)
    nt = len(P) // 3
    np.savez_compressed(out / 'rest.npz', P=P.astype(np.float32), N=N.astype(np.float32), UV=UV.astype(np.float32),
                        T=np.arange(nt * 3).reshape(-1, 3), OBJ=np.concatenate(OBJ), MAT=np.concatenate(MAT))
    heads = conv(bind[:, :3, 3])
    bones = {}
    for i, n in enumerate(jn):
        nodei = skin['joints'][i]; pi = parent.get(nodei)
        bones[n] = dict(head=heads[i].round(6).tolist(), tail=(heads[i] + conv(bind[i:i + 1, :3, 1])[0] * .05).round(6).tolist(),
                        parent=jn[jset[pi]] if pi in jset else None, bind_valid=bool(abs(np.linalg.det(ibm[i][:3, :3]) - 1) > 1e-9 or np.abs(ibm[i] - np.eye(4)).max() > 1e-9),
                        weighted=bool(used[i]))
    minfo = {}
    for i, m in enumerate(J.get('materials', [])):
        pb = m.get('pbrMetallicRoughness', {}); e = {}
        for slot, ref in (('base', pb.get('baseColorTexture')), ('mr', pb.get('metallicRoughnessTexture')), ('normal', m.get('normalTexture')),
                          ('occlusion', m.get('occlusionTexture')), ('emissive', m.get('emissiveTexture')),
                          ('specular', m.get('extensions', {}).get('KHR_materials_specular', {}).get('specularColorTexture'))):
            if ref is None:
                continue
            im = g.image(ref['index'])
            if im is None:
                continue
            fn = '%s_%s.png' % (re.sub(r'[^A-Za-z0-9]+', '_', mats[i]), slot)
            im.save(out / 'tex' / fn); e[slot] = fn
        minfo[mats[i]] = dict(alpha=m.get('alphaMode', 'OPAQUE'), double_sided=m.get('doubleSided', False), base_factor=pb.get('baseColorFactor'),
                              metallic=pb.get('metallicFactor', 1.0), roughness=pb.get('roughnessFactor', 1.0), textures=e,
                              extensions=m.get('extensions', {}))
    (out / 'materials.json').write_text(json.dumps(minfo, indent=1), encoding='utf-8')
    (out / 'rest.json').write_text(json.dumps(dict(objects=objects, materials=mats, material_colors={}, bones=bones, weights=W,
                                                   note='flat triangle soup (3 vertices per triangle); v of UV is Blender (bottom-up); joints from inverse bind matrices'),
                                              separators=(',', ':')), encoding='utf-8')
    print(json.dumps(dict(out=str(out), triangles=nt, objects=len(objects), bones=len(jn), weighted_bones=int(used.sum()),
                          bounds=[P.min(0).round(3).tolist(), P.max(0).round(3).tolist()])))


if __name__ == '__main__':
    main()
