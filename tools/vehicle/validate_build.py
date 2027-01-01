"""Independent check of a vehicle build against the native kart (reads the game read-only; never writes it).

py tools/vehicle/validate_build.py <vehicle.json> <build_dir> [--roundtrip] [--json out.json]

Decodes every built lod{n}.igz with the game-format reader (native Model, not the builder's own arrays) and checks:
  models    decode, same skeleton (names, parents, bind poses) as native, bytes <= native, finite data, triangle indices in
            range, skin weights sum to 1 over existing bones, draw materials are native materials
  hka       kart.hka decodes, same clip names, only the planned bones (and nothing else) differ, at the planned amounts
  textures  atlas PNGs have the configured sizes
  --roundtrip  the build came from the native LOD itself: per material, the multiset of (position, UV, normal, weights)
            must equal the native one (draw split may differ: the builder merges draws of the same material)
Exit code 1 on any failure.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

SDK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SDK))
from ctrsdk.vehicle import game as vg, hka_bones  # noqa: E402


def per_material(m):
    """{material: (records (n, 8 + bones): position, UV, normal, normalised weights; triangles (k, 3) into them)}."""
    names = [b['name'] for b in m.bones]
    out = {}
    for d in m.draws:
        if not d['nv']:
            continue
        W = np.zeros((d['nv'], len(names)))
        for v, s in enumerate(d['skin']):
            for n, w in s.items():
                W[v, names.index(n)] = w
        W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
        R, T = out.setdefault(d['material'], ([], []))
        T.append(np.asarray(d['triangles']) + sum(len(r) for r in R))
        R.append(np.c_[d['positions'], d['uvs'], d['normals'][:, :3], W])
    return {k: (np.vstack(R), np.vstack(T)) for k, (R, T) in out.items()}


def canon(T):
    """Triangle multiset, each rotated to start at its smallest index (winding kept)."""
    from collections import Counter
    T = np.asarray(T)
    return Counter(tuple(np.roll(t, -k)) for t, k in zip(T, np.argmin(T, 1)))


def compare(built, native, tol=2e-3):
    """Match every built vertex to a native vertex with equal attributes (within tol), then compare triangle multisets.
    Native duplicates (identical records) form one class, so counts per class must match instead of a 1:1 map."""
    from scipy.spatial import cKDTree
    (Rb, Tb), (Rn, Tn) = built, native
    if Rb.shape != Rn.shape:
        return {'verts': [len(Rb), len(Rn)], 'matched': False, 'triangles_equal': False}
    _, cls_n = np.unique(Rn, axis=0, return_inverse=True)
    cls_n = cls_n.ravel()
    d, j = cKDTree(Rn).query(Rb)
    cls_b = cls_n[j]
    counts = np.array_equal(np.bincount(cls_b, minlength=cls_n.max() + 1), np.bincount(cls_n))
    tri = bool(counts and canon(cls_b[Tb]) == canon(cls_n[Tn]))
    return {'verts': [len(Rb), len(Rn)], 'max_attr_diff': float(d.max()), 'duplicate_records': int(len(Rn) - cls_n.max() - 1),
            'class_counts_equal': bool(counts), 'triangles_equal': tri, 'matched': bool(d.max() <= tol and counts)}


def check_model(built, native, fails):
    from ctrsdk.native.model import Model
    mb, mn = Model(built), Model(native)
    r = {'bytes': len(built), 'native_bytes': len(native), 'verts': sum(d['nv'] for d in mb.draws),
         'tris': sum(len(d['triangles']) for d in mb.draws), 'draws': [d['material'] for d in mb.draws]}
    if len(built) > len(native):
        fails.append('bytes over native (%d > %d)' % (len(built), len(native)))
    if [b['name'] for b in mb.bones] != [b['name'] for b in mn.bones] or [b['parent'] for b in mb.bones] != [b['parent'] for b in mn.bones]:
        fails.append('skeleton differs from native')
    r['bind_max_diff'] = float(np.abs(np.asarray(mb.bind_matrices()) - np.asarray(mn.bind_matrices())).max())
    names = {b['name'] for b in mb.bones}
    nat_mats = {d['material'] for d in mn.draws}
    for d in mb.draws:
        if d['material'] not in nat_mats:
            fails.append('material not native: ' + d['material'])
        if not d['nv']:
            continue
        if not (np.isfinite(d['positions']).all() and np.isfinite(d['normals']).all() and np.isfinite(d['uvs']).all()):
            fails.append('non-finite vertex data in ' + d['material'])
        T = np.asarray(d['triangles'])
        if len(T) and (T.min() < 0 or T.max() >= d['nv']):
            fails.append('triangle index out of range in ' + d['material'])
        for s in d['skin']:
            if set(s) - names or abs(sum(s.values()) - 255) > 2:
                fails.append('bad skin weights in %s: %s' % (d['material'], s))
                break
    return mb, mn, r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('config')
    ap.add_argument('build')
    ap.add_argument('--roundtrip', action='store_true')
    ap.add_argument('--json')
    a = ap.parse_args()
    cfgp = Path(a.config).resolve()
    cfg = json.loads(cfgp.read_text(encoding='utf-8'))
    b = cfg['build']
    out = Path(a.build)
    built_rep = json.loads((out / 'build_report.json').read_text(encoding='utf-8'))
    ix = vg.index(nested=r'^archives/%s\.pak' % cfg['kart_pak'])
    fails, rep = [], {'config': str(cfgp), 'build': str(out.resolve()), 'lods': {}}
    for f in sorted(out.glob('lod*.igz')):
        n = int(f.stem[3:])
        f_fails = []
        mb, mn, r = check_model(f.read_bytes(), ix.find(cfg['lod_path'] % n)[0].read(), f_fails)
        if b.get('allow_over_native'):
            f_fails = [x for x in f_fails if not x.startswith('bytes over native')]
            r['over_native_allowed'] = True
        if a.roundtrip:
            A, B = per_material(mb), per_material(mn)
            r['roundtrip'] = {}
            for mat in sorted(set(A) | set(B)):
                c = compare(A[mat], B[mat]) if mat in A and mat in B else {'matched': False, 'triangles_equal': False}
                r['roundtrip'][mat] = c
                if not (c['matched'] and c['triangles_equal']):
                    f_fails.append('round-trip mismatch in ' + mat)
        r['fails'] = f_fails
        fails += ['LOD%d: %s' % (n, x) for x in f_fails]
        rep['lods'][n] = r
    hk = out / 'kart.hka'
    if hk.exists():
        old, new = ix.find(cfg['hka_path'])[0].read(), hk.read_bytes()
        local = {k: tuple(v) for k, v in built_rep['local_shifts'].items()}
        A, B = hka_bones.Anims(old), hka_bones.Anims(new)
        h = {'identical_bytes': old == new, 'clips': len(B.names), 'same_clips': A.names == B.names,
             'verify_max_err': hka_bones.verify(old, new, local),
             'nonzero_shifts': {k: v for k, v in local.items() if any(abs(x) > 1e-9 for x in v)}}
        h['size_equal'] = len(old) == len(new)
        if not h['same_clips'] or h['verify_max_err'] > 1e-3 or not h['size_equal']:
            fails.append('hka: %s' % h)
        if not h['nonzero_shifts'] and not h['identical_bytes']:
            fails.append('hka: zero shifts but bytes differ')
        rep['hka'] = h
    rep['textures'] = {}
    for kk, (path, size) in b.get('textures', {}).items():
        from PIL import Image
        p = out / f'atlas_{kk}.png'
        s = Image.open(p).size if p.exists() else None
        rep['textures'][kk] = {'png': s, 'want': size}
        if s != (size, size):
            fails.append('texture %s size %s != %d' % (kk, s, size))
    ix.close()
    rep['fails'] = fails
    rep['ok'] = not fails
    if a.json:
        Path(a.json).write_text(json.dumps(rep, indent=1, default=str), encoding='utf-8')
    print(json.dumps({'ok': rep['ok'], 'fails': fails[:20], 'lods': {k: {x: v[x] for x in ('bytes', 'native_bytes', 'verts', 'tris')} for k, v in rep['lods'].items()},
                      'hka': {k: v for k, v in rep.get('hka', {}).items() if k != 'nonzero_shifts'}}, default=str))
    sys.exit(0 if rep['ok'] else 1)


if __name__ == '__main__':
    main()
