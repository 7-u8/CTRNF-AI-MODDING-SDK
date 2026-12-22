"""Inspect a .glb / .gltf before any conversion (pure Python + numpy; FBX/blend: use tools/blender/bl_inspect.py).
Reports meshes, skins, skeleton (world joint positions from node TRS), materials (alpha mode, emission, textures),
images, animations, size, and the traps that broke earlier characters.

  py tools/glb_inspect.py model.glb [--json] [--joints]
"""
import argparse
import json
import struct
import sys
from pathlib import Path

import numpy as np

COMP = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def load(path):
    p = Path(path)
    raw = p.read_bytes()
    if raw[:4] == b'glTF':
        _, ver, length = struct.unpack_from('<4sII', raw)
        off, js, bin_ = 12, None, b''
        while off < length:
            n, kind = struct.unpack_from('<I4s', raw, off)
            chunk = raw[off + 8:off + 8 + n]
            if kind == b'JSON':
                js = json.loads(chunk)
            elif kind == b'BIN\0':
                bin_ = chunk
            off += 8 + n
        return js, [bin_]
    js = json.loads(raw)
    bufs = []
    for b in js.get('buffers', []):
        u = b.get('uri', '')
        if u.startswith('data:'):
            import base64
            bufs.append(base64.b64decode(u.split(',', 1)[1]))
        else:
            bufs.append((p.parent / u).read_bytes())
    return js, bufs


def accessor(js, bufs, i):
    a = js['accessors'][i]
    fmt, size = COMP[a['componentType']]
    n = NCOMP[a['type']]
    if 'bufferView' not in a:
        return np.zeros((a['count'], n))
    bv = js['bufferViews'][a['bufferView']]
    b = bufs[bv.get('buffer', 0)]
    start = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = bv.get('byteStride') or size * n
    out = np.empty((a['count'], n), dtype=np.float64)
    dt = np.dtype('<' + fmt)
    for k in range(a['count']):
        out[k] = np.frombuffer(b, dt, n, start + k * stride)
    if a.get('normalized') and fmt in 'BH':
        out /= 255 if fmt == 'B' else 65535
    return out


def trs(node):
    if 'matrix' in node:
        return np.array(node['matrix'], float).reshape(4, 4).T
    t = np.array(node.get('translation', [0, 0, 0]), float)
    x, y, z, w = node.get('rotation', [0, 0, 0, 1])
    s = np.array(node.get('scale', [1, 1, 1]), float)
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M = np.eye(4)
    M[:3, :3] = R * s
    M[:3, 3] = t
    return M


def world_matrices(js):
    nodes = js.get('nodes', [])
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get('children', []):
            parent[c] = i
    W = {}

    def get(i):
        if i not in W:
            W[i] = (get(parent[i]) if i in parent else np.eye(4)) @ trs(nodes[i])
        return W[i]
    for i in range(len(nodes)):
        get(i)
    return W, parent


def inspect(path, joints=False):
    js, bufs = load(path)
    W, parent = world_matrices(js)
    rep = dict(file=str(path), generator=js.get('asset', {}).get('generator'), meshes=[], skins=[], materials=[], images=[], animations=[], warnings=[])
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    mesh_nodes = {n['mesh']: i for i, n in enumerate(js.get('nodes', [])) if 'mesh' in n}
    skinned_nodes = {n['mesh']: n.get('skin') for n in js.get('nodes', []) if 'mesh' in n}
    for mi, m in enumerate(js.get('meshes', [])):
        verts = tris = 0
        attrs = set()
        w8 = False
        for pr in m.get('primitives', []):
            a = pr['attributes']
            attrs |= set(a)
            verts += js['accessors'][a['POSITION']]['count']
            tris += (js['accessors'][pr['indices']]['count'] if 'indices' in pr else js['accessors'][a['POSITION']]['count']) // 3
            w8 |= 'JOINTS_1' in a
            acc = js['accessors'][a['POSITION']]
            if 'min' in acc and mi in mesh_nodes:
                Wm = W[mesh_nodes[mi]] if skinned_nodes.get(mi) is None else np.eye(4)       # skinned meshes ignore their node transform (glTF rule)
                c = np.array([[x, y, z, 1] for x in (acc['min'][0], acc['max'][0]) for y in (acc['min'][1], acc['max'][1]) for z in (acc['min'][2], acc['max'][2])])
                pts = (Wm @ c.T).T[:, :3]
                lo, hi = np.minimum(lo, pts.min(0)), np.maximum(hi, pts.max(0))
        rep['meshes'].append(dict(name=m.get('name'), primitives=len(m.get('primitives', [])), vertices=verts, triangles=tris,
                                  skinned=skinned_nodes.get(mi) is not None, uv_sets=sum(x.startswith('TEXCOORD') for x in attrs),
                                  morph_targets=len(m.get('primitives', [{}])[0].get('targets', []))))
        if w8:
            rep['warnings'].append('mesh %s has more than 4 weights per vertex (JOINTS_1): CTR keeps 4' % m.get('name'))
    nodes = js.get('nodes', [])
    for si, s in enumerate(js.get('skins', [])):
        jn = [nodes[j].get('name', 'node%d' % j) for j in s['joints']]
        P = np.array([W[j][:3, 3] for j in s['joints']])
        sk = dict(index=si, joints=len(jn), has_inverse_bind='inverseBindMatrices' in s, joint_height_range=[float(P[:, 1].min()), float(P[:, 1].max())] if len(P) else None)
        scales = [float(np.cbrt(abs(np.linalg.det(W[j][:3, :3])))) for j in s['joints']]
        sk['joint_world_scale_min_max'] = [min(scales), max(scales)] if scales else None
        if scales and (max(scales) > 50 or min(scales) < 0.02):
            rep['warnings'].append('skin %d joints carry a world scale %.4g..%.4g (unit mismatch: Gin rip had mesh x1e-4 and point-mirrored against its skeleton; check visually)' % (si, min(scales), max(scales)))
        if joints:
            sk['joint_names'] = jn
            sk['joint_world'] = {n: [round(float(v), 4) for v in p] for n, p in zip(jn, P)}
        rep['skins'].append(sk)
    for m in js.get('materials', []):
        pbr = m.get('pbrMetallicRoughness', {})
        row = dict(name=m.get('name'), alpha=m.get('alphaMode', 'OPAQUE'), double_sided=m.get('doubleSided', False),
                   base_texture='baseColorTexture' in pbr, base_color=pbr.get('baseColorFactor'), metallic=pbr.get('metallicFactor', 1.0),
                   roughness=pbr.get('roughnessFactor', 1.0), normal='normalTexture' in m, emissive_texture='emissiveTexture' in m,
                   extensions=sorted(m.get('extensions', {})))
        if row['emissive_texture'] and not row['base_texture']:
            rep['warnings'].append('material %s: colour only in emission (Free Fire rips): convert to an opaque base colour or parts get dropped' % row['name'])
        if row['alpha'] == 'BLEND':
            rep['warnings'].append('material %s: alpha BLEND (hashed in Blender): make it OPAQUE or MASK; CTR driver materials are opaque/clip' % row['name'])
        rep['materials'].append(row)
    for im in js.get('images', []):
        size = None
        if 'bufferView' in im:
            bv = js['bufferViews'][im['bufferView']]
            b = bufs[bv.get('buffer', 0)][bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
            if b[:8] == b'\x89PNG\r\n\x1a\n':
                size = struct.unpack('>II', b[16:24])
            elif b[:2] == b'\xff\xd8':
                i = 2
                while i < len(b) - 9:
                    if b[i] == 0xFF and b[i + 1] in (0xC0, 0xC2):
                        size = struct.unpack('>HH', b[i + 5:i + 9])[::-1]
                        break
                    i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0] if b[i] == 0xFF else 1
        rep['images'].append(dict(name=im.get('name'), mime=im.get('mimeType'), uri=im.get('uri', '')[:60] if 'uri' in im else None, size=size))
        if size and max(size) < 512:
            rep['warnings'].append('image %s is only %dx%d: faces/eyes will look small and soft (Gin face was 256x256)' % (im.get('name'), size[0], size[1]))
    for an in js.get('animations', []):
        rep['animations'].append(dict(name=an.get('name'), channels=len(an.get('channels', []))))
    if np.isfinite(lo).all():
        rep['bounds_min'], rep['bounds_max'] = lo.round(4).tolist(), hi.round(4).tolist()
        rep['size_xyz'] = (hi - lo).round(4).tolist()
        rep['height_y_up'] = round(float(hi[1] - lo[1]), 4)
    rep['totals'] = dict(meshes=len(rep['meshes']), vertices=sum(m['vertices'] for m in rep['meshes']), triangles=sum(m['triangles'] for m in rep['meshes']),
                         skins=len(rep['skins']), materials=len(rep['materials']), images=len(rep['images']), animations=len(rep['animations']))
    if not rep['skins']:
        rep['warnings'].append('no skin: the model must be rigged (Blender auto weights / own heat weights) or donor weights transferred')
    if rep['totals']['triangles'] > 60000:
        rep['warnings'].append('%d triangles: native LOD0 budgets are far lower; decimate (the build refuses LODs bigger in bytes than the originals)' % rep['totals']['triangles'])
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('model')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--joints', action='store_true', help='include joint names and world positions')
    a = ap.parse_args()
    print(json.dumps(inspect(a.model, a.joints), indent=1))


if __name__ == '__main__':
    main()
