"""Is an external car model usable as a source? Read-only audit; never modifies or decodes protected data.

py tools/vehicle/source_audit.py <model.kn5> [--control other.kn5 ...] [--json out.json]

Per mesh: topology coherence (median triangle edge / median nearest-vertex spacing; ~1-2 for real meshes, >>3 when the
index buffer does not connect neighbouring vertices), winding vs stored normals (~1.0 or ~0.0 when consistent, ~0.5 random),
UV continuity along edges. File level: parse consumed exactly up to the end or a trailer (format alignment), trailer
records naming meshes (`ver.<mesh>.*`), placeholder textures. Controls (other files read by the same parser) separate a parser
bug from a property of the file.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

SDK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SDK))
from ctrsdk.vehicle.kn5 import Kn5  # noqa: E402


def mesh_metrics(m):
    from scipy.spatial import cKDTree
    P, N, UV, T = m['P'], m['N'], m['UV'], np.asarray(m['T'])
    if len(T) < 4 or len(P) < 8:
        return None
    e = np.linalg.norm(P[T[:, 1]] - P[T[:, 0]], axis=1)
    d, _ = cKDTree(P).query(P, k=2)
    spacing = np.median(d[:, 1][d[:, 1] > 0]) if (d[:, 1] > 0).any() else 0
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    ok = np.linalg.norm(f, axis=1) > 0
    agree = float(((f[ok] * N[T[ok]].mean(1)).sum(1) > 0).mean()) if ok.any() else 0.5
    duv = np.linalg.norm(UV[T[:, 1]] - UV[T[:, 0]], axis=1)
    return {'verts': len(P), 'tris': len(T), 'edge_over_spacing': round(float(np.median(e) / max(spacing, 1e-9)), 2),
            'winding_vs_normals': round(agree, 3), 'uv_edge_median': round(float(np.median(duv)), 4)}


def verdict(r):
    if r is None:
        return 'too small'
    coherent = r['edge_over_spacing'] < 4 and abs(r['winding_vs_normals'] - .5) > .3
    return 'coherent' if coherent else 'scrambled'


def audit(path):
    k = Kn5(path)
    out = {'file': str(path), 'bytes': len(k.b), 'version': k.version}
    try:
        out['parse_end'] = k.check()
    except AssertionError as exc:
        out['parse_end'] = 'MISALIGNED: %s' % exc
    i = k.b.find(b'met.user')
    tail = k.b[i:] if i >= 0 else b''
    rec = sorted(set(re.findall(rb'ver\.([^\x00-\x1f.]+)\.[a-z]\b', tail)))
    out['trailer'] = {'offset': i, 'bytes': len(tail), 'ver_records': len(re.findall(rb'ver\.', tail)),
                      'meshes_named': len(rec)}
    names = {m['name'] for m in k.meshes}
    protected = {r.decode('utf-8', 'replace') for r in rec} & names
    sizes = [len(v) for v in k.textures.values()]
    out['textures'] = {'count': len(sizes), 'placeholder_le_80B': sum(s <= 80 for s in sizes)}
    rows = []
    for m in k.meshes:
        r = mesh_metrics(m)
        rows.append({'name': m['name'], 'material': m['material'], 'has_ver_record': m['name'] in protected, 'metrics': r, 'verdict': verdict(r)})
    out['meshes'] = rows
    cnt = {}
    for r in rows:
        key = ('protected-record' if r['has_ver_record'] else 'no-record') + '/' + r['verdict']
        cnt[key] = cnt.get(key, 0) + 1
    out['summary'] = cnt
    return out


def main():
    a = sys.argv[1:]
    js = a[a.index('--json') + 1] if '--json' in a else None
    ctrl = a[a.index('--control') + 1:] if '--control' in a else []
    ctrl = [c for c in ctrl if not c.startswith('--') and c != js]
    rep = {'subject': audit(a[0]), 'controls': [audit(c) for c in ctrl]}
    for r in [rep['subject']] + rep['controls']:
        print(Path(r['file']).name, 'parse_end', r['parse_end'], 'trailer', r['trailer'], 'textures', r['textures'], 'meshes', r['summary'])
    if js:
        Path(js).write_text(json.dumps(rep, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
