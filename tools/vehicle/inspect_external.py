"""Inventory an external car model (.kn5 for now): meshes, materials, textures, dimensions, wheel nodes -> JSON + text table.

py tools/vehicle/inspect_external.py <model.kn5> <out_dir>
"""
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ctrsdk.vehicle.kn5 import Kn5  # noqa: E402


def dds_info(raw):
    if raw[:4] != b'DDS ':
        return {'format': raw[1:4].decode('latin1', 'replace') if raw[:4] == b'\x89PNG' else 'other', 'bytes': len(raw)}
    h, w, mips = np.frombuffer(raw, '<u4', 3, 12)[0], np.frombuffer(raw, '<u4', 1, 16)[0], np.frombuffer(raw, '<u4', 1, 28)[0]
    fourcc = raw[84:88].decode('latin1', 'replace')
    return {'format': fourcc.strip('\0') or 'uncompressed', 'size': [int(w), int(h)], 'mips': int(mips), 'bytes': len(raw)}


def main(path, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    k = Kn5(path)
    tail = k.check()
    P = np.vstack([m['P'] for m in k.meshes])
    lo, hi = P.min(0), P.max(0)
    by_mat = defaultdict(lambda: {'meshes': 0, 'vertices': 0, 'triangles': 0})
    meshes = []
    for m in k.meshes:
        t = by_mat[m['material']]
        t['meshes'] += 1
        t['vertices'] += len(m['P'])
        t['triangles'] += len(m['T'])
        degenerate = int(np.sum((m['T'][:, 0] == m['T'][:, 1]) | (m['T'][:, 1] == m['T'][:, 2]) | (m['T'][:, 0] == m['T'][:, 2])))
        meshes.append({'name': m['name'], 'path': m['path'], 'material': m['material'], 'v': len(m['P']), 't': len(m['T']),
                       'degenerate': degenerate, 'visible': m['visible'], 'active': m['active'], 'transparent': m['transparent'],
                       'lod': [round(x, 1) for x in m['lod']], 'min': m['P'].min(0).round(4).tolist(), 'max': m['P'].max(0).round(4).tolist()})
    mats = []
    for m in k.materials:
        mats.append({'name': m['name'], 'shader': m['shader'], 'blend': m['blend'], 'alpha_tested': m['alpha_tested'],
                     'samplers': m['samplers'], 'props': {a: round(b, 4) for a, b in m['props'].items()}, **by_mat.get(m['name'], {})})
    wheels = {}
    for n in k.walk():
        if n['name'].startswith(('WHEEL_', 'SUSP_', 'STEER_HR')):
            wheels[n['name']] = n['world'][:3, 3].round(4).tolist()
    tex = {name: dds_info(raw) for name, raw in k.textures.items()}
    report = {'file': str(path), 'kn5_version': k.version, 'trailer_bytes': tail, 'meshes_count': len(k.meshes),
              'vertices': int(len(P)), 'triangles': int(sum(len(m['T']) for m in k.meshes)),
              'bbox_min': lo.round(4).tolist(), 'bbox_max': hi.round(4).tolist(), 'dims': (hi - lo).round(4).tolist(),
              'wheel_nodes_world': wheels, 'materials': mats, 'textures': tex, 'meshes': meshes}
    (out / 'source_inventory.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
    s = io.StringIO()
    print(f'meshes {len(k.meshes)} vertices {len(P)} triangles {report["triangles"]} dims {report["dims"]} (AC: x right, y up, z forward, metres)', file=s)
    for n, p in wheels.items():
        print(f'  {n:10s} {p}', file=s)
    for m in sorted(mats, key=lambda m: -m.get('triangles', 0)):
        print(f'  {m["name"][:28]:28s} {m["shader"][:26]:26s} b{m["blend"]} tris {m.get("triangles", 0):7d} {list(m["samplers"].values())[:3]}', file=s)
    (out / 'source_inventory.txt').write_text(s.getvalue(), encoding='utf-8')
    print(s.getvalue())


if __name__ == '__main__':
    main(*sys.argv[1:3])
